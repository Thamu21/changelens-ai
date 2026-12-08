"""Recompute fixed-label metrics from completed pipeline run JSON files."""
import argparse
import hashlib
import json
from pathlib import Path

from .metrics import classification, latency, mean, ratio


ROOT=Path(__file__).resolve().parents[2]


def summarize(path: Path) -> dict:
    raw=json.loads(path.read_text(encoding="utf-8"))
    rows=[row for row in raw["cases"] if row.get("stage")=="pipeline"]
    labels=[row["gold"] for row in rows]
    predictions=["ERROR" if row.get("error") else row["predicted"] for row in rows]
    m=classification(labels,predictions)
    cited=[row for row in rows if row.get("metrics",{}).get("citation_count",0)>0]
    valid=[row["metrics"]["citation_valid"] for row in rows
           if row.get("metrics",{}).get("citation_valid") is not None]
    relevant=[row["metrics"]["citation_relevance_proxy"] for row in rows
              if row.get("metrics",{}).get("citation_relevance_proxy") is not None]
    repeated={}
    for row in rows:
        repeated.setdefault(row["id"],[]).append(row["predicted"])
    resources=[row["resources"] for row in rows if row.get("resources")]
    return {
        "source":str(path.relative_to(ROOT)).replace("\\","/"),
        "source_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
        "config":raw["metadata"]["arguments"],
        "classification":m,
        "runtime_errors":sum(bool(row.get("error")) for row in rows),
        "latency_seconds":latency([row["seconds"] for row in rows]),
        "repeat_classification_agreement":mean([float(len(set(values))==1) for values in repeated.values()]),
        "citation_coverage":ratio(len(cited),len(rows)),
        "citation_validity":mean([float(value) for value in valid]),
        "citation_validity_n":len(valid),
        "citation_relevance_proxy":mean([float(value) for value in relevant]),
        "citation_relevance_n":len(relevant),
        "min_available_ram_gib":min((r["available_ram_gib"] for r in resources),default=None),
        "max_process_peak_rss_mib":max((r["process_lifetime_peak_rss_mib"] for r in resources),default=None),
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs",nargs="+",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    inputs=[(ROOT/path if not path.is_absolute() else path).resolve() for path in args.runs]
    output=(ROOT/args.output if not args.output.is_absolute() else args.output).resolve()
    data={"method":"fixed four-class macro-F1; zero-support classes score zero",
          "runs":[summarize(path) for path in inputs]}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")
    print(output)


if __name__=="__main__":
    main()
