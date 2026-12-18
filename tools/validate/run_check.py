"""Run one named validation check and record exactly one EVID run record.

Usage (from the workspace root):

    PYTHONPATH=tools .venv/bin/python -m validate.run_check <check> --stage <stage>

Writes:
    specs/evidence/runs/EVID-NNN.yaml      (schema: evidence-record)
    specs/evidence/outputs/EVID-NNN.txt    (captured stdout and stderr)

Exit status mirrors the check (0 pass, 1 fail, 2 blocked). The check commands and
their tool-version probes are the single source of truth for specs/toolchain.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from ruamel.yaml import YAML

from validate.consistency import STAGES, list_files, tree_digest
from validate.strict_yaml import load_path

ROOT = Path.cwd()
PY = ".venv/bin/python"
BLOCKED_EXIT = 77  # a check exits 77 when a required tool is unavailable

CHECKS: dict[str, dict] = {
    "validator-unit-tests": {
        "tool": "pytest",
        "version": [".venv/bin/pytest", "--version"],
        "command": [".venv/bin/pytest", "-q", "-p", "no:randomly"],
        "paths": ["tools/validate"],
    },
    "schema-metaschema": {
        "tool": "check-jsonschema",
        "version": [".venv/bin/check-jsonschema", "--version"],
        "command": [".venv/bin/check-jsonschema", "--check-metaschema", "{schemas}"],
        "paths": ["specs/data/schemas"],
    },
    "schema-fixtures": {
        "tool": "tools/validate/schema_fixtures.py (jsonschema, ruamel.yaml)",
        "version": [PY, "-c", "import jsonschema, ruamel.yaml as r; print('jsonschema', jsonschema.__version__, 'ruamel.yaml', r.__version__)"],
        "command": [PY, "-m", "validate.schema_fixtures", "specs/data/schemas"],
        "paths": ["specs/data/schemas"],
    },
    "internal-links": {
        "tool": "lychee",
        "version": [".venv/bin/lychee", "--version"],
        "command": [".venv/bin/lychee", "--offline", "--include-fragments", "--no-progress", "{markdown}"],
        "paths": ["**/*.md"],
    },
    "mermaid": {
        "tool": "tools/validate/mermaid_check.py (@mermaid-js/mermaid-cli)",
        "version": ["tools/mermaid/node_modules/.bin/mmdc", "--version"],
        "command": [PY, "-m", "validate.mermaid_check"],
        "paths": ["**/*.md"],
    },
    "consistency": {
        "tool": "tools/validate/consistency.py",
        "version": [PY, "-c", "import jsonschema, ruamel.yaml as r; print('consistency v1; jsonschema', jsonschema.__version__, 'ruamel.yaml', r.__version__)"],
        "command": [PY, "-m", "validate.consistency", "."],
        "paths": ["."],
    },
}


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def expand(cmd: list[str]) -> list[str]:
    files = list_files(ROOT)
    out: list[str] = []
    for part in cmd:
        if part == "{schemas}":
            out += sorted(str(p) for p in Path("specs/data/schemas").glob("*.schema.json"))
        elif part == "{markdown}":
            out += [f for f in files if f.endswith(".md")]
        else:
            out.append(part)
    return out


def probe_version(cmd: list[str]) -> str:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unavailable ({exc.__class__.__name__})"
    text = (proc.stdout or proc.stderr).strip().splitlines()
    return text[0] if text and proc.returncode == 0 else "unavailable"


def next_evid() -> str:
    runs = Path("specs/evidence/runs")
    nums = [int(m.group(1)) for p in runs.glob("EVID-*.yaml") if (m := re.match(r"EVID-(\d+)$", p.stem))]
    return f"EVID-{(max(nums) + 1 if nums else 1):03d}"


def dump_yaml(data: dict) -> str:
    """Block-style YAML with insertion order kept and no anchors or aliases."""
    yaml = YAML(typ="safe", pure=True)
    yaml.default_flow_style = False
    yaml.sort_base_mapping_type_on_output = False
    yaml.width = 4096
    yaml.representer.ignore_aliases = lambda *_: True
    buf = io.StringIO()
    yaml.dump(data, buf)
    text = buf.getvalue()
    if "&id" in text or "*id" in text:
        raise ValueError("refusing to emit YAML anchors or aliases")
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a check and record one EVID run record")
    parser.add_argument("check", choices=sorted(CHECKS))
    parser.add_argument("--stage", required=True, choices=STAGES)
    parser.add_argument("--notes", default=None)
    args = parser.parse_args(argv)
    spec = CHECKS[args.check]

    env = dict(os.environ, PYTHONPATH="tools", PUPPETEER_CACHE_DIR=str(ROOT / ".venv/opt/puppeteer"))
    digest = tree_digest(ROOT)
    started = now()
    cmd = expand(spec["command"])
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=3600)
        code, output = proc.returncode, proc.stdout + proc.stderr
    except FileNotFoundError as exc:
        code, output = BLOCKED_EXIT, f"tool not found: {exc}\n"
    finished = now()
    result = "pass" if code == 0 else "blocked" if code == BLOCKED_EXIT else "fail"

    evid = next_evid()
    out_rel = f"specs/evidence/outputs/{evid}.txt"
    Path(out_rel).parent.mkdir(parents=True, exist_ok=True)
    Path(out_rel).write_text(output, encoding="utf-8")
    record = {
        "id": evid,
        "schema_version": 1,
        "record_type": "evidence-record",
        "stage": args.stage,
        "check": args.check,
        "tool": {"name": spec["tool"], "version": probe_version(spec["version"])},
        "command": " ".join(spec["command"]),
        "inputs": {"tree_digest": digest, "paths": list(spec["paths"])},
        "artifact_refs": list(spec["paths"]),
        "requirement_refs": [],
        "started_at": started,
        "finished_at": finished,
        "result": result,
        "exit_code": code,
        "output_digest": "sha256:" + hashlib.sha256(Path(out_rel).read_bytes()).hexdigest(),
        "output_location": out_rel,
    }
    if result == "blocked":
        lines = [l for l in output.strip().splitlines() if l.strip()]
        record["blocked_reason"] = lines[-1] if lines else "required tool unavailable"
    if args.notes:
        record["notes"] = args.notes
    run_rel = Path("specs/evidence/runs") / f"{evid}.yaml"
    run_rel.parent.mkdir(parents=True, exist_ok=True)
    run_rel.write_text(dump_yaml(record), encoding="utf-8")
    load_path(run_rel)  # self-check: the record must pass the strict loader
    print(f"{evid} {args.check} {result} (exit {code}) -> {run_rel}")
    return {"pass": 0, "fail": 1, "blocked": 2}[result]


if __name__ == "__main__":
    sys.exit(main())
