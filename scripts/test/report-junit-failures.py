#!/usr/bin/env python3
"""Report Gradle JUnit results and optionally require executed PostgreSQL suites."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import os
import pathlib
import re
import xml.etree.ElementTree as ET


SECRET_VALUE = re.compile(
    r"(?i)(secret|token|password|authorization|cookie)(\s*[=:]\s*)(?:Bearer\s+)?([^\s,;]+)"
)


def sanitize(value: str) -> str:
    compact = " ".join(value.split())
    return SECRET_VALUE.sub(r"\1\2[REDACTED]", compact)[:1500]


def failure_detail(failure: ET.Element) -> str:
    summary = failure.get("message") or "JUnit test failed"
    causes = [
        line.strip()
        for line in (failure.text or "").splitlines()
        if line.lstrip().startswith("Caused by:")
    ]
    if causes:
        return f"{summary} | {' | '.join(causes[-3:])}"
    return summary


def annotation(level: str, title: str, message: str) -> None:
    def escape(value: str) -> str:
        return sanitize(value).replace("%", "%25").replace(":", "%3A").replace(",", "%2C")

    print(f"::{level} title={escape(title)}::{escape(message)}")


def counts_text(counts: Counter) -> str:
    return "|".join(f"{key}={counts[key]}" for key in ("tests", "passed", "failures", "errors", "skipped"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=pathlib.Path, default=pathlib.Path("backend"))
    parser.add_argument("--require-postgresql", action="store_true")
    args = parser.parse_args(argv)
    reports = sorted(set(args.root.glob("*/build/test-results/test/TEST-*.xml"))
                     | set(args.root.glob("build/test-results/test/TEST-*.xml")))
    total: Counter = Counter()
    modules: dict[str, Counter] = defaultdict(Counter)
    postgres_reports = 0
    problems: list[str] = []
    if not reports:
        problems.append("No JUnit XML reports found; tests are not verified.")
    for report in reports:
        try:
            suite = ET.parse(report).getroot()
        except (ET.ParseError, OSError) as error:
            problems.append(f"Cannot read {report.name}: {error}")
            continue
        counts: Counter = Counter()
        cases = list(suite.iter("testcase"))
        is_postgres = "postgresql" in suite.get("name", "").lower() or any(
            "postgresql" in case.get("classname", "").lower() for case in cases
        )
        for case in cases:
            counts["tests"] += 1
            failure = case.find("failure")
            error = case.find("error")
            if case.find("skipped") is not None:
                counts["skipped"] += 1
                continue
            if failure is not None:
                counts["failures"] += 1
            elif error is not None:
                counts["errors"] += 1
            else:
                counts["passed"] += 1
                continue
            if failure is None:
                failure = error
            test_name = f"{case.get('classname', '')}.{case.get('name', '')}".strip(".")
            detail = failure_detail(failure)
            annotation("error", f"Backend test failed: {test_name}", detail)
        # A truncated report must not become a successful zero-test run.
        try:
            declared = int(suite.get("tests", str(counts["tests"])))
            if declared != counts["tests"]:
                problems.append(f"{report.name}: declared {declared} tests but found {counts['tests']} cases.")
        except ValueError:
            problems.append(f"{report.name}: invalid test count.")
        total.update(counts)
        modules[report.parents[3].name].update(counts)
        if counts["skipped"]:
            annotation("warning", "Backend tests skipped", f"{report.name}: {counts['skipped']} skipped; not passed.")
        if is_postgres:
            postgres_reports += 1
            if args.require_postgresql and (not counts["tests"] or counts["skipped"]):
                problems.append(f"{report.name}: PostgreSQL suite was empty or skipped.")
    if reports and not total["tests"]:
        problems.append("No test cases were reported; tests are not verified.")
    if args.require_postgresql and not postgres_reports:
        problems.append("No PostgreSQL suites were reported; Docker/database tests are not verified.")
    for problem in problems:
        annotation("error", "Incomplete backend verification", problem)
    failed = bool(problems or total["failures"] or total["errors"])
    status = "failed" if failed else "partial" if total["skipped"] else "passed"
    for module, counts in sorted(modules.items()):
        print(f"backend_test_module|{module}|{counts_text(counts)}")
    print(f"backend_test_report|status={status}|{counts_text(total)}|postgresql_suites={postgres_reports}")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with pathlib.Path(summary_path).open("a", encoding="utf-8") as summary:
            summary.write("## Backend JUnit results\n\n")
            summary.write(f"Status: **{status}**. Skipped tests are not passes.\n\n")
            summary.write("| Module | Tests | Passed | Failures | Errors | Skipped |\n|---|---:|---:|---:|---:|---:|\n")
            for module, counts in sorted(modules.items()):
                values = " | ".join(str(counts[key]) for key in ("tests", "passed", "failures", "errors", "skipped"))
                summary.write(f"| {module} | {values} |\n")
            summary.write(f"\nPostgreSQL suites found: {postgres_reports}.\n")
            if problems:
                summary.write("\nReport missing/incomplete or required PostgreSQL tests not executed; see step annotations.\n")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
