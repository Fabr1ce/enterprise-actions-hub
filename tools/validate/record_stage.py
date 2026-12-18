"""Run the evidence sequence for one stage (specs/toolchain.md, "Evidence sequence for a stage").

    PYTHONPATH=tools .venv/bin/python -m validate.record_stage --stage bootstrap \
        --check validator-unit-tests --check schema-fixtures \
        --na "mermaid=No Mermaid diagrams exist" \
        --description "Bootstrap process artifacts" --artifact specs

Steps:
1. Run each --check through run_check (one EVID record each).
2. Build the manifest.
3. Run consistency (EVID record), which validates the manifest.
4. Rebuild the manifest so it cites that consistency run.
5. Run consistency again as the final verification (EVID record).

Exit status is non-zero if any step fails. Failed and blocked runs are kept as evidence.
"""

from __future__ import annotations

import argparse
import sys

from validate import build_manifest, run_check


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Record the evidence sequence for a stage")
    p.add_argument("--stage", required=True)
    p.add_argument("--check", action="append", default=[])
    p.add_argument("--na", action="append", default=[])
    p.add_argument("--blocking", action="append", default=[])
    p.add_argument("--artifact", action="append", default=[])
    p.add_argument("--description", required=True)
    a = p.parse_args(argv)

    status = 0
    for check in a.check:
        if check == "consistency":
            continue
        code = run_check.main([check, "--stage", a.stage])
        if code == 1 or (code == 2 and check in a.blocking):
            status = 1

    manifest_args = ["--stage", a.stage, "--description", a.description]
    for check in a.check:
        if check != "consistency":
            manifest_args += ["--check", check]
    for item in a.na:
        manifest_args += ["--na", item]
    for item in a.blocking:
        manifest_args += ["--blocking", item]
    for item in a.artifact:
        manifest_args += ["--artifact", item]

    if build_manifest.main(manifest_args) != 0:
        status = 1
    if run_check.main(["consistency", "--stage", a.stage]) != 0:
        status = 1
    if build_manifest.main(manifest_args + ["--check", "consistency"]) != 0:
        status = 1
    if run_check.main(["consistency", "--stage", a.stage,
                       "--notes", "Final verification of the manifest that cites the previous consistency run."]) != 0:
        status = 1
    print(f"record_stage {a.stage}: {'ok' if status == 0 else 'FAILED'}")
    return status


if __name__ == "__main__":
    sys.exit(main())
