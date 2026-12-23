#!/usr/bin/env python3
"""Compare precomputed source and target reconciliation metrics.

Input CSV columns (all required):
  test_id, dataset, metric, source_value, target_value, tolerance_type,
  tolerance_value, criticality

tolerance_type:
  exact     Numeric values compare by numeric equality; other values by exact
            string equality. tolerance_value must be blank or zero.
  absolute  Pass when abs(target-source) <= tolerance_value.
  relative  Pass when abs(target-source) <= abs(source)*tolerance_value.
            Enter 0.01 for 1%.
  percent   Pass when abs(target-source) <= abs(source)*tolerance_value/100.
            Enter 1 for 1%.

Numeric inputs use plain decimal notation without thousands separators.
criticality is critical, high, medium, or low. test_id must be unique.
Both values missing or an invalid source baseline produce ERROR; a missing
target value produces FAIL. Outputs reconciliation_results.csv and summary.json.
Exit status is 0 when all tests pass, 1 for any FAIL/ERROR, and 2 for a fatal
input or file error.
"""

import argparse
import csv
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED_COLUMNS = [
    "test_id", "dataset", "metric", "source_value", "target_value",
    "tolerance_type", "tolerance_value", "criticality",
]
OUTPUT_COLUMNS = REQUIRED_COLUMNS + [
    "status", "absolute_difference", "difference_percent", "message",
]


class InputError(ValueError):
    pass


def decimal_value(value):
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError):
        return None
    return result if result.is_finite() else None


def decimal_text(value):
    if value is None:
        return ""
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def base_result(row):
    return {column: (row.get(column) or "").strip() for column in REQUIRED_COLUMNS}


def compare(row):
    result = base_result(row)
    result.update({"status": "ERROR", "absolute_difference": "", "difference_percent": "", "message": ""})
    source_text = result["source_value"]
    target_text = result["target_value"]
    tolerance_type = result["tolerance_type"].lower()
    result["tolerance_type"] = tolerance_type
    criticality = result["criticality"].lower()
    result["criticality"] = criticality
    if not result["test_id"] or not result["dataset"] or not result["metric"]:
        result["message"] = "test_id, dataset, and metric are required"
        return result
    if criticality not in {"critical", "high", "medium", "low"}:
        result["message"] = "criticality must be critical, high, medium, or low"
        return result
    if tolerance_type not in {"exact", "absolute", "relative", "percent"}:
        result["message"] = "Unknown tolerance_type"
        return result
    if not source_text and not target_text:
        result["message"] = "Both source and target values are missing"
        return result
    if not source_text:
        result["message"] = "Source baseline value is missing"
        return result
    if not target_text:
        result["status"] = "FAIL"
        result["message"] = "Target value is missing"
        return result

    source = decimal_value(source_text)
    target = decimal_value(target_text)
    if tolerance_type == "exact":
        tolerance_text = result["tolerance_value"]
        if tolerance_text:
            tolerance = decimal_value(tolerance_text)
            if tolerance is None or tolerance != 0:
                result["message"] = "exact tolerance_value must be blank or zero"
                return result
        if source is not None and target is not None:
            passed = source == target
        else:
            passed = source_text == target_text
        result["status"] = "PASS" if passed else "FAIL"
        result["message"] = "Exact comparison" if passed else "Values differ"
        if source is not None and target is not None:
            difference = target - source
            result["absolute_difference"] = decimal_text(abs(difference))
            if source != 0:
                result["difference_percent"] = decimal_text(difference / abs(source) * 100)
        return result

    if source is None or target is None:
        result["message"] = "Source and target must be finite numbers for numeric tolerances"
        return result
    tolerance = decimal_value(result["tolerance_value"])
    if tolerance is None or tolerance < 0:
        result["message"] = "A non-negative numeric tolerance_value is required"
        return result
    difference = target - source
    allowed = tolerance * abs(source)
    if tolerance_type == "absolute":
        allowed = tolerance
    elif tolerance_type == "percent":
        allowed = tolerance * abs(source) / Decimal(100)
    passed = abs(difference) <= allowed
    result["status"] = "PASS" if passed else "FAIL"
    result["absolute_difference"] = decimal_text(abs(difference))
    if source != 0:
        result["difference_percent"] = decimal_text(difference / abs(source) * 100)
    result["message"] = f"Allowed absolute difference: {decimal_text(allowed)}"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("reconciliation", type=Path, help="Input reconciliation CSV")
    parser.add_argument("--output-dir", type=Path, default=Path("assurance_output"))
    args = parser.parse_args()

    try:
        with args.reconciliation.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            missing = [column for column in REQUIRED_COLUMNS if column not in (reader.fieldnames or [])]
            if missing:
                raise InputError("Missing required columns: " + ", ".join(missing))
            rows = list(reader)
        if not rows or not any(any((value or "").strip() for value in row.values()) for row in rows):
            raise InputError("Input contains no reconciliation tests")
        results = []
        seen = set()
        for row in rows:
            if not any((value or "").strip() for value in row.values()):
                continue
            result = compare(row)
            test_id = result["test_id"]
            if test_id and test_id in seen:
                result["status"] = "ERROR"
                result["message"] = f"Duplicate test_id: {test_id}"
            seen.add(test_id)
            results.append(result)

        args.output_dir.mkdir(parents=True, exist_ok=True)
        with (args.output_dir / "reconciliation_results.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS)
            writer.writeheader()
            writer.writerows(results)
        failed = sum(row["status"] == "FAIL" for row in results)
        errors = sum(row["status"] == "ERROR" for row in results)
        summary = {
            "overall_status": "PASS" if failed == 0 and errors == 0 else "FAIL",
            "test_count": len(results),
            "passed": sum(row["status"] == "PASS" for row in results),
            "failed": failed,
            "errors": errors,
            "critical_failures_or_errors": sum(
                row["criticality"] == "critical" and row["status"] != "PASS" for row in results
            ),
            "note": "Metric reconciliation is one evidence layer; review semantic, BI, security, performance, and operational tests separately.",
        }
        with (args.output_dir / "summary.json").open("w", encoding="utf-8") as handle:
            json.dump(summary, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print(
            f"{summary['overall_status']}: {summary['passed']} passed, {failed} failed, {errors} errors. "
            f"Outputs: {args.output_dir}"
        )
        return 0 if summary["overall_status"] == "PASS" else 1
    except (OSError, InputError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
