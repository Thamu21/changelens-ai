"""Export a blind review sheet from development-only synthetic cases."""
import csv
from pathlib import Path

from .common import ROOT, load_dataset


FIELDS=(
    "case_id", "domain", "phenomenon", "old_text", "new_text", "candidate_text",
    "independent_reviewer", "reviewed_events_json", "reviewed_relevance_json",
    "reviewed_impact", "reviewed_severity", "reviewed_evidence_json", "rationale",
)


def export(path: Path | None=None) -> Path:
    # Intentionally hard-coded to development: this utility must never load held-out.
    data=load_dataset("dev")
    destination=path or ROOT/"evaluation/review/phase7_dev_blind_review.csv"
    if destination.exists():
        raise FileExistsError(f"Refusing to overwrite reviewer annotations: {destination}")
    destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open("x",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS)
        writer.writeheader()
        for case in data["cases"]:
            writer.writerow({
                "case_id":case["id"], "domain":case["domain"],
                "phenomenon":case["phenomenon"],
                "old_text":"\n".join(case["old"]),
                "new_text":"\n".join(case["new"]),
                "candidate_text":case["candidate"],
            })
    return destination


if __name__=="__main__":
    print(export())
