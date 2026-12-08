"""Real offline MiniLM + persistent Chroma integration/evaluation; never uses mocks."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

from check_resources import require_resources

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


def stage(workspace: Path, reopen: bool):
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    # Runtime is local-only and configured telemetry is disabled; this is not
    # a packet-capture proof of absence of every third-party network call.
    import torch
    from fastapi.testclient import TestClient
    from app.core.config import Settings
    from app.main import create_app
    assert torch.version.cuda is None
    settings = Settings(_env_file=None, data_dir=workspace / "data")
    app = create_app(settings)
    dataset = json.loads((ROOT / "evaluation/datasets/retrieval_dev.json").read_text(encoding="utf-8"))
    manifest_path = workspace / "documents.json"
    started = time.perf_counter()
    with TestClient(app) as client:
        # Surface model/index setup exceptions directly before API-level error masking.
        app.state.retrieval.embedder.load()
        _ = app.state.retrieval.vectors
        def request(method, path, **kwargs):
            response = client.request(method, path, **kwargs)
            assert response.is_success, (path, response.status_code, response.text)
            return response.json() if response.content else None

        if not reopen:
            mapping = {}
            for document in dataset["documents"]:
                version = request("POST", "/documents/upload", files={"file": (document["key"] + ".txt", document["text"].encode())}, data={"title": document["title"]})
                indexed = request("POST", f"/versions/{version['id']}/index")
                assert indexed["status"] == "ready"
                mapping[document["key"]] = {"document_id": version["document_id"], "version_id": version["id"]}
            assert app.state.retrieval.embedder.load().get_embedding_dimension() == 384
            leave = mapping["leave"]
            reused = request("POST", f"/versions/{leave['version_id']}/index")
            assert reused["reused"] is True
            updated = dataset["documents"][0]["text"].replace("15 days", "30 days")
            new = request("POST", f"/documents/{leave['document_id']}/versions", files={"file": ("leave.txt", updated.encode())})
            assert request("POST", "/search", json={"query": "vacation", "document_id": leave["document_id"]})["results"] == []
            request("POST", f"/versions/{new['id']}/index")
            mapping["leave"]["version_id"] = new["id"]
            long_text = "General operational information. " * 350 + "Expense claims require receipts within ten working days."
            long_version = request("POST", "/documents/upload", files={"file": ("long.txt", long_text.encode())})
            assert request("POST", f"/versions/{long_version['id']}/index")["chunk_count"] > 1
            request("DELETE", f"/documents/{long_version['document_id']}")
            assert app.state.retrieval.vectors.ids_for_version(long_version["id"]) == set()
            manifest_path.write_text(json.dumps(mapping, indent=2), encoding="utf-8")
            print("Real upload/index/version replacement/idempotence/long-text/deletion checks passed.")
        else:
            mapping = json.loads(manifest_path.read_text(encoding="utf-8"))
            metrics = []
            durations = []
            for case in dataset["queries"]:
                tick = time.perf_counter()
                hits = request("POST", "/search", json={"query": case["query"], "top_k": 5})["results"]
                durations.append(time.perf_counter() - tick)
                relevant = {mapping[key]["document_id"] for key in case["relevant"]}
                ranked = list(dict.fromkeys(hit["document_id"] for hit in hits))
                found = len(relevant.intersection(ranked))
                rr = next((1 / (i + 1) for i, key in enumerate(ranked) if key in relevant), 0.0)
                metrics.append({"query": case["query"], "recall_at_5": found / len(relevant), "precision_at_5": found / 5, "reciprocal_rank": rr, "ranked_document_ids": ranked})
                for hit in hits:
                    source = request("GET", f"/versions/{hit['version_id']}")
                    passage = next(p for p in source["passages"] if p["identifier"] == hit["passage_id"])
                    assert passage["original_text"][hit["start"]:hit["end"]] == hit["text"]
                    assert passage["page_number"] == hit["page_number"]
            leave = mapping["leave"]
            hits = request("POST", "/search", json={"query": "How early should I ask for vacation?", "document_id": leave["document_id"]})["results"]
            assert hits and all(h["version_id"] == leave["version_id"] and "30 days" in h["text"] for h in hits)
            delete_id = mapping["travel"]["document_id"]
            request("DELETE", f"/documents/{delete_id}")
            assert request("POST", "/search", json={"query": "travel expenses", "document_id": delete_id})["results"] == []
            assert app.state.retrieval.vectors.ids_for_version(mapping["travel"]["version_id"]) == set()
            result = {"split": "development", "mock_embeddings": False, "model_revision": __import__("app.embeddings.model_spec", fromlist=["MODEL_REVISION"]).MODEL_REVISION,
                "device": "cpu", "torch": torch.__version__, "queries": len(metrics),
                "recall_at_5": sum(m["recall_at_5"] for m in metrics) / len(metrics),
                "precision_at_5": sum(m["precision_at_5"] for m in metrics) / len(metrics),
                "mrr_at_5": sum(m["reciprocal_rank"] for m in metrics) / len(metrics),
                "query_seconds": durations, "process_seconds": time.perf_counter() - started,
                "cases": metrics, "limitations": "Small hand-authored development set, not held-out. Document-level metrics over top five chunk hits. Model loaded before query timing; query latency includes embedding, search and API handling. Process time includes model loading and verification; no calibrated confidence."}
            output = ROOT / "evaluation/results" / f"retrieval-{workspace.name}.json"
            output.write_text(json.dumps(result, indent=2), encoding="utf-8")
            print("Real persistent retrieval checks passed. Measured evaluation:", output)
            print(json.dumps({key: result[key] for key in ["recall_at_5", "precision_at_5", "mrr_at_5"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=["build", "reopen"])
    parser.add_argument("--workspace", type=Path)
    args = parser.parse_args()
    require_resources()
    if args.stage:
        if args.workspace is None:
            raise SystemExit("Internal stage requires a workspace")
        stage(args.workspace, args.stage == "reopen")
        return
    python = ROOT / ".venv/Scripts/python.exe"
    subprocess.run([str(python), "scripts/setup_retrieval.py", "check"], cwd=ROOT, check=True)
    subprocess.run([str(python), "scripts/verify_backend.py"], cwd=ROOT, check=True)
    workspace = ROOT / ".cache/retrieval-verification" / uuid4().hex
    workspace.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CHANGELENS_")}
    for step in ["build", "reopen"]:
        subprocess.run([str(python), str(Path(__file__).resolve()), "--stage", step, "--workspace", str(workspace)],
                       cwd=ROOT, env=env, check=True)
    print("Phase 3 real CPU embedding verification completed; review the measured development metrics.")


if __name__ == "__main__":
    main()
