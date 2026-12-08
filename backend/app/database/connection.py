"""SQLite engine lifecycle and a minimal persisted foundation record."""

from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import DateTime, Integer, URL, create_engine, event, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

SCHEMA_REVISION = 5


class Base(DeclarativeBase):
    pass


class SchemaState(Base):
    """Foundation marker, not a replacement for future schema migrations."""

    __tablename__ = "schema_state"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc),
    )


def create_database_engine(path: Path) -> Engine:
    engine = create_engine(
        URL.create("sqlite+pysqlite", database=str(path)),
        connect_args={"check_same_thread": False, "timeout": 5},
    )

    @event.listens_for(engine, "connect")
    def configure_connection(connection, _record) -> None:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return engine


def initialize_database(engine: Engine) -> None:
    from app.models import documents  # Register additive Phase 2 tables.
    from app.models import retrieval  # Register additive Phase 3 tables.
    from app.models import comparison  # Register additive Phase 4 tables.
    from app.models import impact  # Register additive Phase 5 tables.

    SchemaState.__table__.create(engine, checkfirst=True)
    with Session(engine) as session:
        state = session.get(SchemaState, 1)
        if state is not None and state.revision not in {1, 2, 3, 4, SCHEMA_REVISION}:
            raise RuntimeError("Unsupported database schema revision")
    # Revisions 1 -> 2 -> 3 -> 4 are additive. Retry interrupted DDL safely.
    # Advance the marker only after every table was successfully created.
    Base.metadata.create_all(engine)
    with Session(engine) as session, session.begin():
        state = session.get(SchemaState, 1)
        if state is None:
            session.add(SchemaState(id=1, revision=SCHEMA_REVISION))
        else:
            state.revision = SCHEMA_REVISION


def database_is_ready(engine: Engine) -> bool:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        return connection.execute(
            select(SchemaState.revision).where(SchemaState.id == 1)
        ).scalar_one_or_none() == SCHEMA_REVISION


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)
