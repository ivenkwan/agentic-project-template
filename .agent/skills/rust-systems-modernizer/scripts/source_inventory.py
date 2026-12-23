#!/usr/bin/env python3
"""Create a read-only Java/C/Python/Rust source inventory as JSON."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SOURCE_EXTENSIONS = {
    ".java": "Java",
    ".c": "C",
    ".h": "C headers",
    ".py": "Python",
    ".rs": "Rust",
}

BUILD_FILE_NAMES = {
    "Cargo.toml",
    "Cargo.lock",
    "build.rs",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "settings.gradle",
    "settings.gradle.kts",
    "gradlew",
    "gradlew.bat",
    "Makefile",
    "CMakeLists.txt",
    "meson.build",
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "Pipfile",
    "poetry.lock",
    "uv.lock",
}

SKIPPED_DIRECTORIES = {
    ".git",
    ".hg",
    ".svn",
    ".gradle",
    ".idea",
    ".mypy_cache",
    ".pytest_cache",
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "out",
    "target",
    "venv",
}

NATIVE_PATTERNS = {
    "Java": re.compile(
        rb"System\.load(?:Library)?\s*\(|\bnative\s+[A-Za-z_$]|\bJNI\b|Java_[A-Za-z0-9_]+"
    ),
    "Python": re.compile(rb"\b(?:ctypes|cffi)\b|\.(?:so|dll|dylib)\b"),
    "Rust": re.compile(rb"\bunsafe\b|extern\s*\"C\"|#\[no_mangle\]"),
    "C": re.compile(rb"#\s*include\s*[<\"]jni\.h[>\"]|\bJNIEXPORT\b"),
    "C headers": re.compile(rb"#\s*include\s*[<\"]jni\.h[>\"]|\bJNIEXPORT\b"),
}

MAX_PATTERN_SCAN_BYTES = 2 * 1024 * 1024


def is_test_file(path: Path) -> bool:
    """Use path and naming conventions only; do not infer test quality."""
    lowered_parts = {part.lower() for part in path.parts[:-1]}
    if lowered_parts.intersection({"test", "tests", "testing", "integration-tests"}):
        return True

    name = path.name
    lower_name = name.lower()
    return (
        lower_name.startswith("test_")
        or lower_name.endswith(("_test.py", "_test.c", "_tests.rs"))
        or name.endswith(("Test.java", "Tests.java", "IT.java"))
    )


def is_build_file(name: str) -> bool:
    return name in BUILD_FILE_NAMES or (
        name.startswith("requirements") and name.endswith(".txt")
    )


def count_lines(path: Path) -> int:
    with path.open("rb") as handle:
        return sum(1 for _ in handle)


def has_native_indicator(path: Path, language: str) -> bool:
    pattern = NATIVE_PATTERNS.get(language)
    if pattern is None:
        return False
    with path.open("rb") as handle:
        sample = handle.read(MAX_PATTERN_SCAN_BYTES)
    return pattern.search(sample) is not None


def empty_language_summary() -> dict[str, int]:
    return {"files": 0, "lines": 0, "test_files": 0}


def inventory(root: Path) -> dict:
    languages = {name: empty_language_summary() for name in SOURCE_EXTENSIONS.values()}
    build_files: list[str] = []
    native_candidates: list[str] = []
    largest_files: list[dict] = []
    warnings: list[str] = []

    for directory_name, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(name for name in dirnames if name not in SKIPPED_DIRECTORIES)
        filenames.sort()
        directory = Path(directory_name)

        for filename in filenames:
            path = directory / filename
            if path.is_symlink():
                continue
            relative = path.relative_to(root).as_posix()

            if is_build_file(filename):
                build_files.append(relative)

            language = SOURCE_EXTENSIONS.get(path.suffix.lower())
            if language is None:
                continue

            record = {
                "path": relative,
                "language": language,
                "lines": 0,
                "bytes": 0,
                "test": is_test_file(Path(relative)),
            }
            try:
                record["bytes"] = path.stat().st_size
                record["lines"] = count_lines(path)
                if has_native_indicator(path, language):
                    native_candidates.append(relative)
            except OSError as exc:
                warnings.append(f"Could not fully inspect {relative}: {exc}")

            summary = languages[language]
            summary["files"] += 1
            summary["lines"] += record["lines"]
            summary["test_files"] += int(record["test"])
            largest_files.append(record)

    largest_files.sort(key=lambda item: (-item["lines"], -item["bytes"], item["path"]))
    total_files = sum(item["files"] for item in languages.values())
    total_lines = sum(item["lines"] for item in languages.values())
    total_tests = sum(item["test_files"] for item in languages.values())

    return {
        "root": str(root),
        "summary": {
            "source_files": total_files,
            "source_lines": total_lines,
            "test_files_by_convention": total_tests,
            "build_files": len(build_files),
            "native_interface_candidates": len(native_candidates),
        },
        "languages": languages,
        "build_files": sorted(build_files),
        "native_interface_candidates": sorted(native_candidates),
        "largest_source_files": largest_files[:20],
        "skipped_directory_names": sorted(SKIPPED_DIRECTORIES),
        "warnings": warnings,
        "notes": [
            "Test files are identified by naming and path conventions only.",
            "Native-interface candidates use textual indicators and require manual review.",
            f"Native indicators scan at most {MAX_PATTERN_SCAN_BYTES} bytes per source file.",
            "Line counts count physical lines and do not distinguish code, comments, or blanks.",
        ],
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Inventory Java, C, C headers, Python, and Rust source files without modifying them. "
            "Common dependency, cache, VCS, and build-output directories are skipped."
        )
    )
    parser.add_argument("repository", type=Path, help="Repository directory to inspect")
    parser.add_argument("--output", type=Path, help="Write JSON here instead of stdout")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = args.repository.expanduser().resolve()
    if not root.is_dir():
        print(f"error: repository is not a readable directory: {root}", file=sys.stderr)
        return 2

    try:
        result = inventory(root)
        rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            output = args.output.expanduser().resolve()
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered, encoding="utf-8")
            print(
                f"Inventoried {result['summary']['source_files']} source files; "
                f"wrote {output}",
                file=sys.stderr,
            )
        else:
            sys.stdout.write(rendered)
    except OSError as exc:
        print(f"error: inventory failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
