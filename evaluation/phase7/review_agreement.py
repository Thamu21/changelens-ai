"""Compare a completed blind human review with development labels only.

This script intentionally reads no held-out data and no model prediction files.
The resulting concordance is against agent-authored development labels, not an
independent estimate of real-world accuracy or inter-rater reliability.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEV_DATASET = ROOT / "evaluation/datasets/phase7_dev.json"
DEFAULT_REVIEW = ROOT / "evaluation/review/phase7_dev_blind_review_R1_progress.csv"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalized(text: str | None) -> str | None:
    if text is None:
        return None
    return re.sub(r"\s+", " ", text).strip()


def load_array(value: str, field: str) -> list:
    result = json.loads(value)
    if not isinstance(result, list):
        raise ValueError(f"{field} must contain a JSON array")
    return result


def event_key(event: dict, *, human: bool) -> tuple[str | None, str | None]:
    if human:
        old = event.get("old_text", event.get("old"))
        new = event.get("new_text", event.get("new"))
    else:
        old, new = event.get("old"), event.get("new")
    return normalized(old), normalized(new)


def compare(review_path: Path, output_dir: Path) -> dict:
    dataset_bytes = DEV_DATASET.read_bytes()
    dataset = json.loads(dataset_bytes)
    if dataset.get("split") != "dev":
        raise ValueError("Review comparison only accepts the development split")

    with review_path.open(encoding="utf-8-sig", newline="") as stream:
        review_rows = list(csv.DictReader(stream))
    gold_cases = dataset.get("cases", [])
    if len(gold_cases) != 30 or len(review_rows) != 30:
        raise ValueError("Expected exactly 30 development cases and 30 review rows")

    gold_by_id = {case["id"]: case for case in gold_cases}
    review_by_id = {row["case_id"]: row for row in review_rows}
    if len(review_by_id) != 30 or set(gold_by_id) != set(review_by_id):
        raise ValueError("Review IDs must match the development IDs exactly once")
    if any(not row.get("reviewed_impact") for row in review_rows):
        raise ValueError("Every scenario must have a submitted impact label")
    reviewers = {row.get("independent_reviewer", "") for row in review_rows}
    if len(reviewers) != 1 or not next(iter(reviewers)):
        raise ValueError("Expected one non-empty reviewer code across this sheet")

    per_case: list[dict] = []
    impact_confusion: Counter[tuple[str, str]] = Counter()
    total = Counter()

    for case_id in sorted(gold_by_id):
        gold = gold_by_id[case_id]
        human = review_by_id[case_id]
        gold_events = gold.get("events", [])
        human_events = load_array(human["reviewed_events_json"], "reviewed_events_json")
        gold_pairs = Counter(event_key(event, human=False) for event in gold_events)
        human_pairs = Counter(event_key(event, human=True) for event in human_events)
        event_set_exact = gold_pairs == human_pairs
        matched_pairs = gold_pairs & human_pairs

        category_exact = 0
        meaningful_exact = 0
        for pair, count in matched_pairs.items():
            available_gold = [event for event in gold_events if event_key(event, human=False) == pair]
            available_human = [event for event in human_events if event_key(event, human=True) == pair]
            for gold_event, human_event in zip(available_gold[:count], available_human[:count]):
                total["matched_event_pairs"] += 1
                if gold_event.get("category") == human_event.get("category"):
                    category_exact += 1
                    total["category_exact"] += 1
                if bool(gold_event.get("meaningful")) == bool(human_event.get("meaningful")):
                    meaningful_exact += 1
                    total["meaningful_exact"] += 1

        gold_relevant = set(gold.get("relevant", []))
        human_relevant = set(load_array(human["reviewed_relevance_json"], "reviewed_relevance_json"))
        relevance_exact = gold_relevant == human_relevant
        impact_exact = human["reviewed_impact"] == gold.get("impact")
        severity_exact = human["reviewed_severity"] == gold.get("severity")
        impact_confusion[(gold.get("impact", ""), human["reviewed_impact"])] += 1

        candidate = normalized(gold.get("candidate", "")) or ""
        quotes = load_array(human["reviewed_evidence_json"], "reviewed_evidence_json")
        valid_quotes = sum(
            1 for quote in quotes
            if normalized(quote) and normalized(quote) in candidate
        )
        total["evidence_quotes"] += len(quotes)
        total["source_present_quotes"] += valid_quotes

        total["gold_events"] += sum(gold_pairs.values())
        total["human_events"] += sum(human_pairs.values())
        total["matched_event_pairs_for_case"] += sum(matched_pairs.values())
        per_case.append({
            "case_id": case_id,
            "event_set_exact": event_set_exact,
            "gold_event_count": sum(gold_pairs.values()),
            "human_event_count": sum(human_pairs.values()),
            "matched_event_pairs": sum(matched_pairs.values()),
            "category_exact_on_matched_events": category_exact,
            "meaningfulness_exact_on_matched_events": meaningful_exact,
            "relevance_exact": relevance_exact,
            "impact_exact": impact_exact,
            "severity_exact": severity_exact,
            "evidence_quote_count": len(quotes),
            "evidence_quotes_found_in_candidate": valid_quotes,
            "gold_relevant_candidates": sorted(gold_relevant),
            "reviewer_relevant_candidates": sorted(human_relevant),
            "gold_impact": gold.get("impact"),
            "reviewer_impact": human["reviewed_impact"],
            "gold_severity": gold.get("severity"),
            "reviewer_severity": human["reviewed_severity"],
            "gold_event_categories": [event.get("category") for event in gold_events],
            "reviewer_event_categories": [event.get("category") for event in human_events],
            "gold_events": gold_events,
            "reviewer_events": human_events,
            "reviewer_rationale": human.get("rationale", ""),
        })

    summary = {
        "split": "dev",
        "comparison": "single blind reviewer versus agent-authored development labels",
        "reviewer": next(iter(reviewers)),
        "case_count": len(per_case),
        "inputs": {
            "development_dataset": str(DEV_DATASET.relative_to(ROOT)),
            "development_dataset_sha256": hashlib.sha256(dataset_bytes).hexdigest(),
            "review_csv": str(review_path.relative_to(ROOT)),
            "review_csv_sha256": sha256(review_path),
        },
        "agreement": {
            "event_set_exact_cases": sum(row["event_set_exact"] for row in per_case),
            "gold_event_count": total["gold_events"],
            "human_event_count": total["human_events"],
            "matched_event_pairs": total["matched_event_pairs"],
            "raw_category_exact_on_matched_events": total["category_exact"],
            "meaningfulness_exact_on_matched_events": total["meaningful_exact"],
            "relevance_exact_cases": sum(row["relevance_exact"] for row in per_case),
            "impact_exact_cases": sum(row["impact_exact"] for row in per_case),
            "severity_exact_cases": sum(row["severity_exact"] for row in per_case),
            "evidence_quote_count": total["evidence_quotes"],
            "evidence_quotes_present_in_candidate": total["source_present_quotes"],
            "impact_confusion_gold_rows_human_columns": {
                gold: {
                    human: impact_confusion[(gold, human)]
                    for human in sorted({h for _, h in impact_confusion})
                }
                for gold in sorted({g for g, _ in impact_confusion})
            },
        },
        "limitations": [
            "These are concordance counts against agent-authored synthetic development labels, not ground-truth accuracy.",
            "One reviewer does not establish inter-rater reliability.",
            "Category names are compared literally; the reviewer used some synonyms not in the dataset vocabulary.",
            "Whitespace is collapsed for passage-pair and quotation matching; case and wording remain significant.",
            "Finding a quotation in a candidate verifies traceability only, not semantic support.",
            "No model predictions, held-out data, or model-output quality ratings are read by this script.",
        ],
        "per_case": per_case,
    }
    output_dir.mkdir(parents=True, exist_ok=False)
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    with (output_dir / "case_agreement.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(per_case[0]))
        writer.writeheader()
        writer.writerows([
            {
                **row,
                "gold_relevant_candidates": json.dumps(row["gold_relevant_candidates"], ensure_ascii=False),
                "reviewer_relevant_candidates": json.dumps(row["reviewer_relevant_candidates"], ensure_ascii=False),
                "gold_event_categories": json.dumps(row["gold_event_categories"], ensure_ascii=False),
                "reviewer_event_categories": json.dumps(row["reviewer_event_categories"], ensure_ascii=False),
                "gold_events": json.dumps(row["gold_events"], ensure_ascii=False),
                "reviewer_events": json.dumps(row["reviewer_events"], ensure_ascii=False),
            }
            for row in per_case
        ])
    adjudication_rows = [
        row for row in per_case
        if not row["event_set_exact"] or not row["relevance_exact"]
        or not row["impact_exact"] or not row["severity_exact"]
        or row["category_exact_on_matched_events"] < row["matched_event_pairs"]
    ]
    with (output_dir / "adjudication_candidates.csv").open("w", encoding="utf-8", newline="") as stream:
        columns = [
            "case_id", "event_set_exact", "gold_event_count", "human_event_count",
            "gold_relevant_candidates", "reviewer_relevant_candidates",
            "gold_impact", "reviewer_impact", "gold_severity", "reviewer_severity",
            "gold_event_categories", "reviewer_event_categories",
            "gold_events", "reviewer_events",
            "reviewer_rationale",
        ]
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows({key: row[key] for key in columns} for row in adjudication_rows)
    lines = [
        "# Blind development review concordance",
        "",
        f"Reviewer: {summary['reviewer']}. Cases: {summary['case_count']}. Split: development only.",
        "",
        "This report compares a single blind reviewer with agent-authored labels after annotation was complete. It is not a model score, real-world accuracy estimate, or inter-rater reliability measure.",
        "",
        "| Check | Agreement / count | Denominator |",
        "|---|---:|---:|",
        f"| Exact old/new event sets (whitespace-normalized) | {summary['agreement']['event_set_exact_cases']} | 30 cases |",
        f"| Meaningful flag, on matched event pairs | {summary['agreement']['meaningfulness_exact_on_matched_events']} | {summary['agreement']['matched_event_pairs']} pairs |",
        f"| Raw category string, on matched event pairs | {summary['agreement']['raw_category_exact_on_matched_events']} | {summary['agreement']['matched_event_pairs']} pairs |",
        f"| Relevant-candidate set | {summary['agreement']['relevance_exact_cases']} | 30 cases |",
        f"| Impact class | {summary['agreement']['impact_exact_cases']} | 30 cases |",
        f"| Severity | {summary['agreement']['severity_exact_cases']} | 30 cases |",
        f"| Evidence quotations found in candidate after whitespace normalization | {summary['agreement']['evidence_quotes_present_in_candidate']} | {summary['agreement']['evidence_quote_count']} quotations |",
        "",
        "## Limitations",
        "",
        *[f"- {item}" for item in summary["limitations"]],
        "",
        "The full case-level table and development-only adjudication candidates are in `case_agreement.csv` and `adjudication_candidates.csv`; no model outputs are included.",
    ]
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, default=DEFAULT_REVIEW)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    review_path = args.review.resolve()
    review_hash = sha256(review_path)
    output_dir = args.output or ROOT / f"evaluation/results/phase7-dev-human-review-R1-{review_hash[:12]}"
    summary = compare(review_path, output_dir.resolve())
    print(json.dumps({"output_dir": str(output_dir.resolve()), "agreement": summary["agreement"]}, indent=2))


if __name__ == "__main__":
    main()
