"""Build the aggregate evidence manifest for one stage from existing EVID run records.

    PYTHONPATH=tools .venv/bin/python -m validate.build_manifest --stage bootstrap \
        --check schema-fixtures --check consistency --na mermaid="No diagrams yet" \
        --artifact specs/data/schemas --description "Bootstrap process artifacts"

For each --check, the latest run for the stage is used, and it must have been made on
the current tree (tree digest excludes specs/evidence/). Agent 7 consolidates; the
reviewer block records that same-session review is not independent.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from validate.consistency import expected_aggregate, tree_digest
from validate.run_check import dump_yaml, now
from validate.strict_yaml import load_path


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build a stage evidence manifest")
    p.add_argument("--stage", required=True)
    p.add_argument("--check", action="append", default=[])
    p.add_argument("--na", action="append", default=[], help="check=reason")
    p.add_argument("--blocking", action="append", default=[], help="blocked check that blocks the stage")
    p.add_argument("--artifact", action="append", default=[])
    p.add_argument("--description", required=True)
    p.add_argument("--reviewer-note", default="Assembled in the authoring session by the Agent 7 role. Not an independent review.")
    a = p.parse_args(argv)

    current = tree_digest(Path("."))
    runs = [load_path(f) for f in sorted(Path("specs/evidence/runs").glob("EVID-*.yaml"))]
    checks, refs, gaps, problems = [], [], [], []
    for name in a.check:
        mine = [r for r in runs if r["stage"] == a.stage and r["check"] == name]
        if not mine:
            problems.append(f"no run for {name} in {a.stage}")
            continue
        last = max(mine, key=lambda r: int(r["id"].split("-")[1]))
        if last["inputs"]["tree_digest"] != current:
            problems.append(f"latest run {last['id']} for {name} is stale; rerun it")
            continue
        checks.append({"check": name, "status": last["result"], "evid_refs": [last["id"]]})
        refs.append(last["id"])
        if last["result"] == "blocked":
            gaps.append({"check": name, "status": "blocked", "reason": last.get("blocked_reason", "blocked"),
                         "blocking": name in a.blocking})
    for item in a.na:
        name, _, reason = item.partition("=")
        checks.append({"check": name, "status": "not-applicable", "evid_refs": [], "reason": reason})
        gaps.append({"check": name, "status": "not-applicable", "reason": reason, "blocking": False})
    if problems:
        print("\n".join(problems))
        return 1
    manifest = {
        "id": f"MANIFEST-{a.stage.upper()}",
        "schema_version": 1,
        "record_type": "evidence-manifest",
        "stage": a.stage,
        "candidate_commit": None,
        "inputs_tree_digest": current,
        "consolidated_by": "agent-7",
        "created_at": now(),
        "coverage": {"description": a.description, "artifacts": a.artifact or ["."]},
        "required_checks": checks,
        "evid_refs": refs,
        "aggregate_result": expected_aggregate(checks, gaps),
        "gaps": gaps,
        "reviewer": {"role": "agent-7", "independent": False, "note": a.reviewer_note},
    }
    out = Path("specs/evidence/manifests") / f"{a.stage}.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(dump_yaml(manifest), encoding="utf-8")
    load_path(out)
    print(f"{manifest['id']} {manifest['aggregate_result']} -> {out}")
    return 0 if manifest["aggregate_result"] in {"pass", "pass-with-gaps"} else 1


if __name__ == "__main__":
    sys.exit(main())
