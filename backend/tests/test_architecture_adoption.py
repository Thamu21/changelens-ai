"""One selectable portfolio route; historical data stays readable across mode changes."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import Settings
from app.intelligence.comparison import ALGORITHM, PRIORITY4_ALGORITHM
from app.main import create_app
from app.models.impact import Analysis, Report
from app.schemas.impact import ImpactReport


@pytest.mark.parametrize("mode,enabled", [("baseline", False), ("portfolio_candidate", True)])
def test_single_selector_wires_entire_measured_route_and_keeps_rejected_options_off(tmp_path, mode, enabled):
    settings = Settings(_env_file=None, data_dir=tmp_path / mode, architecture=mode)
    with TestClient(create_app(settings)) as client:
        app = client.app
        assert client.get("/health").json()["status"] == "ok"
        assert bool(app.state.comparisons.experimental_priority4) is enabled
        for name in ("experimental_hybrid_classification", "experimental_staged_impact", "experimental_entailment_gate"):
            assert bool(getattr(app.state.analyses, name)) is enabled
        for name in ("experimental_injection_recovery", "experimental_span_ids", "experimental_schema_retry", "experimental_severity_separation"):
            assert not getattr(app.state.analyses, name, False)
        assert settings.ollama_model == "llama3.2:3b"
        assert (settings.chunk_tokens, settings.chunk_overlap, settings.impact_top_k, settings.impact_max_changes) == (400, 40, 3, 8)


def test_selector_defaults_to_portfolio_and_rejects_partial_or_unknown_modes(monkeypatch):
    monkeypatch.delenv("CHANGELENS_ARCHITECTURE", raising=False)
    assert Settings(_env_file=None).architecture == "portfolio_candidate"
    for value in ("priority2", "portfolio", "portfolio_candidate,baseline", "injection_recovery", ""):
        with pytest.raises(ValidationError):
            Settings(_env_file=None, architecture=value)
    monkeypatch.setenv("CHANGELENS_ARCHITECTURE", "portfolio_candidate")
    assert Settings(_env_file=None).architecture == "portfolio_candidate"
    monkeypatch.setenv("CHANGELENS_ARCHITECTURE", "baseline")
    assert Settings(_env_file=None).architecture == "baseline"


def test_old_comparison_and_report_survive_restart_with_selected_route(tmp_path):
    data_dir = tmp_path / "persistent-synthetic-data"
    baseline = Settings(_env_file=None, data_dir=data_dir, architecture="baseline")
    with TestClient(create_app(baseline)) as client:
        old = client.post("/documents/upload", files={"file": ("policy.txt", b"Staff must report within 10 days.")}, data={"title": "Synthetic policy"}).json()
        new_response = client.post(f"/documents/{old['document_id']}/versions", files={"file": ("policy-v2.txt", b"Staff must report within 20 days.")})
        assert new_response.status_code == 201
        new = new_response.json()
        compared_response = client.post(f"/documents/{old['document_id']}/compare", json={"old_version_id": old["id"], "new_version_id": new["id"], "semantic": False})
        assert compared_response.status_code == 200, compared_response.text
        compared = compared_response.json()
        assert compared["algorithm"] == ALGORITHM
        report_id = str(uuid4())
        historical = ImpactReport(analysis_id=report_id, comparison_id=compared["id"], executive_summary="Historical synthetic report",
            old_version_id=old["id"], new_version_id=new["id"], total_changes=compared["total_changes"],
            meaningful_changes=compared["meaningful_changes"], cosmetic_changes=compared["cosmetic_changes"],
            affected_documents=[], severity_distribution={"HIGH": 0, "MEDIUM": 0, "LOW": 0, "NOT_APPLICABLE": 0},
            findings=[], limitations=["Synthetic compatibility record"], model_information={"name": "historical-test-model"}, processing_seconds=0)
        with client.app.state.session_factory.begin() as session:
            session.add(Analysis(id=report_id, comparison_id=compared["id"], status="completed", progress=100))
            session.add(Report(analysis_id=report_id, record=historical.model_dump()))
        assert client.get(f"/reports/{report_id}").json()["executive_summary"] == "Historical synthetic report"

    selected = Settings(_env_file=None, data_dir=data_dir, architecture="portfolio_candidate")
    with TestClient(create_app(selected)) as client:
        assert client.get(f"/comparisons/{compared['id']}").json()["algorithm"] == ALGORITHM
        assert client.get(f"/reports/{report_id}").json()["model_information"] == {"name": "historical-test-model"}
        assert client.get(f"/reports/{report_id}/export?format=json").status_code == 200
        assert client.get(f"/versions/{old['id']}").json()["original_text"] == "Staff must report within 10 days."
        class StaticEmbedding:
            fingerprint = "synthetic-compatible"
            suspended = False
            def encode(self, texts):
                return [[1.0, 0.0] for _ in texts]
        client.app.state.comparisons.embedder = StaticEmbedding()
        selected_comparison = client.app.state.comparisons.run(old["document_id"], old["id"], new["id"])
        assert selected_comparison.algorithm == PRIORITY4_ALGORITHM
        assert selected_comparison.id != compared["id"]
        assert client.get(f"/comparisons/{compared['id']}").json()["algorithm"] == ALGORITHM

    with TestClient(create_app(baseline)) as client:
        assert client.get(f"/reports/{report_id}").json()["executive_summary"] == "Historical synthetic report"
        assert client.get(f"/comparisons/{compared['id']}").json()["algorithm"] == ALGORITHM
