#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 StigReady
# SPDX-License-Identifier: MIT
"""Score an OpenSCAP results.xml from your own host with this role's exception list.

The score counts pass and fail rule results, leaving out the rules listed in
compliance/exempt-rules.txt, and checks it against min_score in compliance/verify.json.
No OpenSCAP results ship with this repository, so there is no published score to compare to.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _load_exempt(path: Path | None) -> set[str]:
    if not path or not path.is_file():
        return set()
    out: set[str] = set()
    for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            out.add(ln)
    return out


def _parse_results(
    results_xml: Path, exempt: set[str], benchmark_id: str, profile_id: str,
) -> tuple[int, int, int, list[str]]:
    try:
        from defusedxml.ElementTree import parse as parse_xml
    except ImportError:
        import xml.etree.ElementTree as ET  # noqa: S405

        parse_xml = ET.parse  # type: ignore[assignment]

    tree = parse_xml(str(results_xml))
    root = tree.getroot()
    xccdf = "http://checklists.nist.gov/xccdf/1.2"
    arf = "http://scap.nist.gov/schema/asset-reporting-format/1.1"
    ns = {"xccdf": xccdf, "arf": arf}
    document_benchmark = None
    if root.tag == f"{{{xccdf}}}Benchmark":
        document_benchmark = root.get("id")
        if not document_benchmark:
            raise ValueError("missing XCCDF Benchmark ID")
        results = root.findall("xccdf:TestResult", ns)
    elif root.tag == f"{{{xccdf}}}TestResult":
        results = [root]
    elif root.tag == f"{{{arf}}}asset-report-collection":
        results = root.findall("arf:reports/arf:report/arf:content/xccdf:TestResult", ns)
    else:
        raise ValueError("expected an XCCDF Benchmark, TestResult or SCAP asset report")
    matches = []
    for result in results:
        profiles = result.findall("xccdf:profile", ns)
        references = result.findall("xccdf:benchmark", ns)
        if len(references) > 1:
            raise ValueError("ambiguous XCCDF TestResult benchmark reference")
        reference_id = references[0].get("id") if references else None
        if references and not reference_id:
            raise ValueError("missing XCCDF TestResult benchmark reference ID")
        benchmarks = {document_benchmark, reference_id} - {None}
        if benchmarks == {benchmark_id} and len(profiles) == 1 and profiles[0].get("idref") == profile_id:
            matches.append(result)
    if len(matches) != 1:
        raise ValueError(f"expected one XCCDF TestResult for benchmark {benchmark_id} and profile {profile_id}, "
                         f"found {len(matches)}")

    pass_n = fail_n = other = 0
    fails: list[str] = []
    for rr in matches[0].findall("xccdf:rule-result", ns):
        rule_id = rr.get("idref", "")
        short = rule_id.split("content_rule_")[-1] if "content_rule_" in rule_id else rule_id
        if short in exempt or rule_id in exempt:
            continue
        result_el = rr.find("xccdf:result", ns)
        result = (result_el.text or "").strip() if result_el is not None else ""
        if result == "pass":
            pass_n += 1
        elif result == "fail":
            fail_n += 1
            fails.append(short)
        elif result in ("notapplicable", "notselected"):
            continue
        else:
            other += 1
    return pass_n, fail_n, other, fails


def score_results(
    results_xml: Path,
    *,
    min_score: float,
    exempt: set[str],
    benchmark_id: str,
    profile_id: str,
) -> dict:
    pass_n, fail_n, other, fails = _parse_results(results_xml, exempt, benchmark_id, profile_id)
    total = pass_n + fail_n
    score = round((100.0 * pass_n / total) if total else 0.0, 2)
    gate = score >= min_score
    line = f"OpenSCAP: pass={pass_n} fail={fail_n} score={score:.1f}% (target {min_score:.0f}%)"
    return {
        "pass": pass_n,
        "fail": fail_n,
        "other": other,
        "total_scored": total,
        "score": score,
        "min_score": min_score,
        "meets_floor": gate,
        "gate_pass": gate,
        "failures": sorted(fails),
        "openscap_line": line,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Score an OpenSCAP results.xml from your own host with this role's exception list "
        "(compliance/exempt-rules.txt) and the min_score in compliance/verify.json."
    )
    ap.add_argument("--results", type=Path, required=True, help="Path to the OpenSCAP results.xml from your host")
    ap.add_argument("--verify-json", type=Path, default=Path("compliance/verify.json"))
    ap.add_argument("--profile", required=True)
    ap.add_argument("--repo-root", type=Path, default=Path("."))
    args = ap.parse_args()
    root = args.repo_root.resolve()
    verify_path = args.verify_json if args.verify_json.is_absolute() else root / args.verify_json
    verify = json.loads(verify_path.read_text())
    config = (verify.get("profiles") or {}).get(args.profile) or {}
    profile_id = config.get("xccdf_profile_id")
    benchmark_id = config.get("xccdf_benchmark_id")
    if any(not isinstance(value, str) or not value.strip() for value in (benchmark_id, profile_id)):
        print(f"ERROR: profile {args.profile!r} has no XCCDF benchmark or profile ID in {verify_path}", file=sys.stderr)
        return 1
    min_score = float(verify.get("min_score", 90))
    exempt_file = verify.get("exempt_rules_file", "compliance/exempt-rules.txt")
    exempt = _load_exempt(root / exempt_file)

    if not args.results.is_file():
        print(f"ERROR: results not found: {args.results}", file=sys.stderr)
        return 1

    try:
        report = score_results(
            args.results, min_score=min_score, exempt=exempt, benchmark_id=benchmark_id, profile_id=profile_id,
        )
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    print(report["openscap_line"])
    return 0 if report["gate_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
