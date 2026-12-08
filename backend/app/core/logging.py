"""Application logs intentionally exclude request bodies and configuration values."""

import logging
import sys


def configure_logging(level: str) -> None:
    logger = logging.getLogger("changelens")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
