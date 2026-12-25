#!/usr/bin/env python3
"""Score a legacy analytical asset inventory for manual modernization review.

Input CSV columns (all required):
  asset_id, asset_type, domain, business_criticality, usage_intensity,
  consumer_count, code_complexity, dependency_count, data_volume_gb,
  sla_criticality, sensitivity, quality_risk, technical_debt,
  evidence_confidence

Ordinal fields business_criticality, usage_intensity, code_complexity,
sla_criticality, sensitivity, quality_risk, and technical_debt accept 0–5.
consumer_count and dependency_count are non-negative integers; data_volume_gb
is a non-negative number. evidence_confidence is high, medium, or low.

Outputs scored_inventory.csv and summary.json. Scores are transparent relative
screening measures, not estimates of effort, business value, or disposition.
"""

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REQUIRED_COLUMNS = [
    "asset_id", "asset_type", "domain", "business_criticality",
    "usage_intensity", "consumer_count", "code_complexity",
    "dependency_count", "data_volume_gb", "sla_criticality", "sensitivity",
    "quality_risk", "technical_debt", "evidence_confidence",
]
ORDINAL_FIELDS = [
    "business_criticality", "usage_intensity", "code_complexity",
    "sla_criticality", "sensitivity", "quality_risk", "technical_debt",
]
OUTPUT_COLUMNS = REQUIRED_COLUMNS + [
    "criticality_score", "criticality_band", "complexity_score",
    "complexity_band", "risk_score", "risk_band", "review_segment",
    "retirement_review", "confidence_flag",
]


class InputError(ValueError):
    pass


def number(value, field, row_number, minimum=0.0, maximum=None):
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise InputError(f"Row {row_number}: {field} must be numeric")
    if not math.isfinite(result) or result < minimum or (maximum is not None and result > maximum):
        bound = f"{minimum}–{maximum}" if maximum is not None else f">= {minimum}"
        raise InputError(f"Row {row_number}: {field} must be {bound}")
    return result


def integer(value, field, row_number):
    try:
        result = int(value)
    except (TypeError, ValueError):
        raise InputError(f"Row {row_number}: {field} must be an integer")
    if result < 0 or str(value).strip() != str(result):
        raise InputError(f"Row {row_number}: {field} must be a non-negative integer")
    return result


def band(score):
    if score >= 70:
        return "high"
    if score >= 40:
        return "moderate"
    return "low"


def capped_log(value, base):
    return min(5.0, math.log(1.0 + value, base))


def score_row(row, row_number):
    asset_id = row["asset_id"].strip()
    if not asset_id:
        raise InputError(f"Row {row_number}: asset_id is required")
    values = {field: number(row[field], field, row_number, 0, 5) for field in ORDINAL_FIELDS}
    consumers = integer(row["consumer_count"], "consumer_count", row_number)
    dependencies = integer(row["dependency_count"], "dependency_count", row_number)
    volume = number(row["data_volume_gb"], "data_volume_gb", row_number)
    confidence = row["evidence_confidence"].strip().lower()
    if confidence not in {"high", "medium", "low"}:
        raise InputError(f"Row {row_number}: evidence_confidence must be high, medium, or low")

    consumer_score = capped_log(consumers, 2)
    dependency_score = capped_log(dependencies, 2)
    volume_score = capped_log(volume, 10)
    criticality = 20 * (
        0.45 * values["business_criticality"]
        + 0.25 * values["usage_intensity"]
        + 0.20 * values["sla_criticality"]
        + 0.10 * consumer_score
    )
    complexity = 20 * (
        0.40 * values["code_complexity"]
        + 0.25 * values["technical_debt"]
        + 0.20 * dependency_score
        + 0.15 * volume_score
    )
    risk = 20 * (
        0.30 * values["sensitivity"]
        + 0.25 * values["quality_risk"]
        + 0.25 * values["sla_criticality"]
        + 0.20 * dependency_score
    )
    retirement_review = values["usage_intensity"] == 0 and consumers == 0
    if retirement_review:
        segment = "retirement_review"
    elif criticality >= 70 and complexity >= 70:
        segment = "high_criticality_high_complexity"
    elif criticality >= 70:
        segment = "high_criticality"
    else:
        segment = "standard_review"

    result = {key: (row.get(key) or "").strip() for key in REQUIRED_COLUMNS}
    result.update({
        "asset_id": asset_id,
        "asset_type": result["asset_type"] or "unspecified",
        "domain": result["domain"] or "unassigned",
        "evidence_confidence": confidence,
        "criticality_score": round(criticality, 2),
        "criticality_band": band(criticality),
        "complexity_score": round(complexity, 2),
        "complexity_band": band(complexity),
        "risk_score": round(risk, 2),
        "risk_band": band(risk),
        "review_segment": segment,
        "retirement_review": "verify_peak_use_consumers_and_retention" if retirement_review else "",
        "confidence_flag": "validate_inputs_before_prioritization" if confidence == "low" else "",
    })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inventory", type=Path, help="Input inventory CSV")
    parser.add_argument("--output-dir", type=Path, default=Path("assessment_output"))
    args = parser.parse_args()

    try:
        with args.inventory.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            missing = [column for column in REQUIRED_COLUMNS if column not in (reader.fieldnames or [])]
            if missing:
                raise InputError("Missing required columns: " + ", ".join(missing))
            scored = []
            seen = set()
            for row_number, row in enumerate(reader, start=2):
                if not any((value or "").strip() for value in row.values()):
                    continue
                result = score_row(row, row_number)
                if result["asset_id"] in seen:
                    raise InputError(f"Row {row_number}: duplicate asset_id {result['asset_id']}")
                seen.add(result["asset_id"])
                scored.append(result)
        if not scored:
            raise InputError("Inventory contains no asset rows")

        args.output_dir.mkdir(parents=True, exist_ok=True)
        scored_path = args.output_dir / "scored_inventory.csv"
        with scored_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS)
            writer.writeheader()
            writer.writerows(scored)

        domains = defaultdict(list)
        for row in scored:
            domains[row["domain"]].append(row)
        domain_summary = {}
        for domain in sorted(domains):
            rows = domains[domain]
            domain_summary[domain] = {
                "asset_count": len(rows),
                "average_criticality": round(sum(r["criticality_score"] for r in rows) / len(rows), 2),
                "average_complexity": round(sum(r["complexity_score"] for r in rows) / len(rows), 2),
                "average_risk": round(sum(r["risk_score"] for r in rows) / len(rows), 2),
                "retirement_review_count": sum(bool(r["retirement_review"]) for r in rows),
                "low_confidence_count": sum(r["evidence_confidence"] == "low" for r in rows),
            }
        summary = {
            "status": "completed",
            "asset_count": len(scored),
            "retirement_review_count": sum(bool(r["retirement_review"]) for r in scored),
            "low_confidence_count": sum(r["evidence_confidence"] == "low" for r in scored),
            "review_segments": {
                segment: sum(r["review_segment"] == segment for r in scored)
                for segment in sorted({r["review_segment"] for r in scored})
            },
            "domains": domain_summary,
            "interpretation": "Relative screening only; verify evidence and ownership before disposition or estimation.",
            "formula_version": "1.0",
        }
        with (args.output_dir / "summary.json").open("w", encoding="utf-8") as handle:
            json.dump(summary, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print(f"Scored {len(scored)} assets. Outputs: {scored_path} and {args.output_dir / 'summary.json'}")
        return 0
    except (OSError, InputError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
