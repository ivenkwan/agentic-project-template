#!/usr/bin/env python3
"""Build a draft dependency-safe, effort-capped migration wave plan.

Input CSV columns (all required):
  component_id, domain, effort_days, priority, ready, dependencies

effort_days is positive; priority is an integer from 1 (lowest) to 5 (highest);
ready is true/false, yes/no, or 1/0. dependencies contains zero or more
component IDs separated by semicolons. Every dependency must be defined.

The scheduler considers only ready components, places every dependency in an
earlier wave, and greedily packs each wave by priority, then smaller effort,
then component ID. Components over wave capacity and dependency cycles are
errors. Not-ready or blocked components are reported as unscheduled.

Outputs migration_waves.csv and summary.json. Review the draft against business
boundaries, consumer windows, environments, coexistence, risk, and team capacity.
"""

import argparse
import csv
import json
import math
import sys
from pathlib import Path

REQUIRED_COLUMNS = ["component_id", "domain", "effort_days", "priority", "ready", "dependencies"]


class InputError(ValueError):
    pass


def parse_ready(value, row_number):
    normalized = (value or "").strip().lower()
    if normalized in {"true", "yes", "1"}:
        return True
    if normalized in {"false", "no", "0"}:
        return False
    raise InputError(f"Row {row_number}: ready must be true/false, yes/no, or 1/0")


def read_components(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [column for column in REQUIRED_COLUMNS if column not in (reader.fieldnames or [])]
        if missing:
            raise InputError("Missing required columns: " + ", ".join(missing))
        components = {}
        for row_number, row in enumerate(reader, start=2):
            if not any((value or "").strip() for value in row.values()):
                continue
            component_id = (row["component_id"] or "").strip()
            if not component_id:
                raise InputError(f"Row {row_number}: component_id is required")
            if component_id in components:
                raise InputError(f"Row {row_number}: duplicate component_id {component_id}")
            try:
                effort = float(row["effort_days"])
                priority = int(row["priority"])
            except (TypeError, ValueError):
                raise InputError(f"Row {row_number}: effort_days must be numeric and priority an integer")
            if not math.isfinite(effort) or effort <= 0:
                raise InputError(f"Row {row_number}: effort_days must be positive")
            if priority < 1 or priority > 5 or str(row["priority"]).strip() != str(priority):
                raise InputError(f"Row {row_number}: priority must be an integer from 1 to 5")
            dependencies = [item.strip() for item in (row["dependencies"] or "").split(";") if item.strip()]
            if len(dependencies) != len(set(dependencies)):
                raise InputError(f"Row {row_number}: duplicate dependencies for {component_id}")
            if component_id in dependencies:
                raise InputError(f"Row {row_number}: {component_id} cannot depend on itself")
            components[component_id] = {
                "component_id": component_id,
                "domain": (row["domain"] or "").strip() or "unassigned",
                "effort_days": effort,
                "priority": priority,
                "ready": parse_ready(row["ready"], row_number),
                "dependencies": dependencies,
            }
    if not components:
        raise InputError("Input contains no component rows")
    for component in components.values():
        unknown = sorted(set(component["dependencies"]) - set(components))
        if unknown:
            raise InputError(f"{component['component_id']} has undefined dependencies: {', '.join(unknown)}")
    return components


def detect_cycle(components):
    state = {}
    stack = []

    def visit(component_id):
        if state.get(component_id) == 1:
            start = stack.index(component_id)
            return stack[start:] + [component_id]
        if state.get(component_id) == 2:
            return None
        state[component_id] = 1
        stack.append(component_id)
        for dependency in components[component_id]["dependencies"]:
            cycle = visit(dependency)
            if cycle:
                return cycle
        stack.pop()
        state[component_id] = 2
        return None

    for component_id in components:
        cycle = visit(component_id)
        if cycle:
            return cycle
    return None


def schedule(components, capacity):
    for component in components.values():
        if component["ready"] and component["effort_days"] > capacity:
            raise InputError(
                f"{component['component_id']} effort {component['effort_days']} exceeds wave capacity {capacity}"
            )

    assigned = {}
    rows = []
    wave = 1
    ready_ids = {key for key, value in components.items() if value["ready"]}
    while any(component_id not in assigned for component_id in ready_ids):
        eligible = [
            component for component_id, component in components.items()
            if component["ready"] and component_id not in assigned
            and all(assigned.get(dep, wave) < wave for dep in component["dependencies"])
        ]
        eligible.sort(key=lambda item: (-item["priority"], item["effort_days"], item["component_id"]))
        remaining = capacity
        selected = []
        for component in eligible:
            if component["effort_days"] <= remaining + 1e-9:
                selected.append(component)
                remaining -= component["effort_days"]
        if not selected:
            break
        used = capacity - remaining
        for component in selected:
            assigned[component["component_id"]] = wave
            rows.append({
                "wave": wave,
                "component_id": component["component_id"],
                "domain": component["domain"],
                "effort_days": round(component["effort_days"], 2),
                "priority": component["priority"],
                "ready": "true",
                "dependencies": ";".join(component["dependencies"]),
                "wave_effort_days": round(used, 2),
                "wave_capacity_days": round(capacity, 2),
                "wave_utilization_pct": round(100 * used / capacity, 2),
            })
        wave += 1

    unscheduled = []
    for component_id, component in components.items():
        if component_id in assigned:
            continue
        if not component["ready"]:
            reason = "not_ready"
        else:
            reason = "blocked_by_unscheduled_dependencies"
        unscheduled.append({
            "component_id": component_id,
            "reason": reason,
            "direct_unscheduled_dependencies": sorted(
                dep for dep in component["dependencies"] if dep not in assigned
            ),
        })
    return rows, unscheduled


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("components", type=Path, help="Input component CSV")
    parser.add_argument("--max-wave-effort", type=float, required=True, help="Effort-day capacity per wave")
    parser.add_argument("--output-dir", type=Path, default=Path("wave_output"))
    args = parser.parse_args()

    try:
        if not math.isfinite(args.max_wave_effort) or args.max_wave_effort <= 0:
            raise InputError("--max-wave-effort must be positive")
        components = read_components(args.components)
        cycle = detect_cycle(components)
        if cycle:
            raise InputError("Dependency cycle detected: " + " -> ".join(cycle))
        rows, unscheduled = schedule(components, args.max_wave_effort)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        fieldnames = [
            "wave", "component_id", "domain", "effort_days", "priority", "ready",
            "dependencies", "wave_effort_days", "wave_capacity_days", "wave_utilization_pct",
        ]
        with (args.output_dir / "migration_waves.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        summary = {
            "status": "completed_with_unscheduled" if unscheduled else "completed",
            "component_count": len(components),
            "scheduled_component_count": len(rows),
            "unscheduled_component_count": len(unscheduled),
            "unscheduled": unscheduled,
            "wave_count": max((row["wave"] for row in rows), default=0),
            "max_wave_effort_days": args.max_wave_effort,
            "total_effort_days": round(sum(c["effort_days"] for c in components.values()), 2),
            "scheduled_effort_days": round(sum(row["effort_days"] for row in rows), 2),
            "note": "Draft only; validate business grouping, consumers, coexistence, risk, and actual team capacity.",
        }
        with (args.output_dir / "summary.json").open("w", encoding="utf-8") as handle:
            json.dump(summary, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print(
            f"Scheduled {len(rows)} of {len(components)} components across {summary['wave_count']} waves; "
            f"{len(unscheduled)} unscheduled. Outputs: {args.output_dir}"
        )
        return 0
    except (OSError, InputError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
