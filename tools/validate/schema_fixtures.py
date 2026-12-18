"""JSON Schema fixture runner with sidecar expectations.

Layout (see specs/data/versioning-strategy.md and specs/toolchain.md):

    <schemas_dir>/<name>.schema.json
    <schemas_dir>/fixtures/<name>/valid/*.yaml|*.json
    <schemas_dir>/fixtures/<name>/invalid/*.yaml|*.json
    <schemas_dir>/fixtures/<name>/invalid/<fixture-stem>.expect.yaml   (sidecar)

Rules:
- Each schema declares draft 2020-12 in `$schema`, has an `$id`, and passes the metaschema.
- Each schema has at least one valid and one invalid fixture.
- Every valid fixture validates with zero errors.
- Every invalid fixture produces exactly one error. That error's JSON Pointer
  (instance location) and keyword must equal the sidecar's `json_pointer` and `keyword`.
- Sidecars hold `schema_id` (equal to the schema `$id`), `json_pointer`, `keyword`, `rationale`.
- YAML is loaded with the strict loader before validation.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from validate.strict_yaml import StrictYamlError, load_path

DRAFT = "https://json-schema.org/draft/2020-12/schema"
SIDECAR_KEYS = {"schema_id", "json_pointer", "keyword", "rationale"}


def json_pointer(parts) -> str:
    return "".join("/" + str(p).replace("~", "~0").replace("/", "~1") for p in parts)


def load_data(path: Path) -> Any:
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    return load_path(path)


def fixture_files(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    return sorted(
        p
        for p in directory.iterdir()
        if p.is_file() and p.suffix in {".yaml", ".json"} and not p.name.endswith(".expect.yaml")
    )


def _result(schema: Path, item: str, ok: bool, detail: str = "") -> dict:
    return {"schema": schema.name, "item": item, "ok": ok, "detail": detail}


def check_schema_file(path: Path) -> tuple[dict | None, list[dict]]:
    results: list[dict] = []
    try:
        schema = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return None, [_result(path, "schema", False, f"invalid JSON: {exc}")]
    if schema.get("$schema") != DRAFT:
        results.append(_result(path, "schema", False, f"$schema must be {DRAFT} (draft 2020-12)"))
    if not schema.get("$id"):
        results.append(_result(path, "schema", False, "schema has no $id"))
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        results.append(_result(path, "schema", False, f"metaschema violation: {exc.message}"))
    if results:
        return None, results
    return schema, [_result(path, "schema", True, "draft 2020-12, $id present, metaschema ok")]


def check_fixtures(path: Path, schema: dict) -> list[dict]:
    name = path.name[: -len(".schema.json")]
    fdir = path.parent / "fixtures" / name
    validator = Draft202012Validator(schema)
    results: list[dict] = []
    valid = fixture_files(fdir / "valid")
    invalid = fixture_files(fdir / "invalid")
    if not valid:
        results.append(_result(path, "fixtures", False, "needs at least one valid fixture"))
    if not invalid:
        results.append(_result(path, "fixtures", False, "needs at least one invalid fixture"))

    for fixture in valid:
        item = f"valid/{fixture.name}"
        try:
            data = load_data(fixture)
        except (StrictYamlError, json.JSONDecodeError) as exc:
            results.append(_result(path, item, False, str(exc)))
            continue
        errs = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
        if errs:
            first = errs[0]
            results.append(
                _result(path, item, False,
                        f"valid fixture failed at '{json_pointer(first.absolute_path)}' "
                        f"({first.validator}): {first.message}")
            )
        else:
            results.append(_result(path, item, True))

    stems = {f.stem for f in invalid}
    for sidecar in sorted((fdir / "invalid").glob("*.expect.yaml")) if (fdir / "invalid").is_dir() else []:
        if sidecar.name[: -len(".expect.yaml")] not in stems:
            results.append(_result(path, f"invalid/{sidecar.name}", False, "orphan sidecar has no fixture"))

    for fixture in invalid:
        item = f"invalid/{fixture.name}"
        sidecar = fixture.with_name(fixture.stem + ".expect.yaml")
        if not sidecar.is_file():
            results.append(_result(path, item, False, f"missing sidecar {sidecar.name}"))
            continue
        try:
            expect = load_path(sidecar)
            data = load_data(fixture)
        except (StrictYamlError, json.JSONDecodeError) as exc:
            results.append(_result(path, item, False, str(exc)))
            continue
        if not isinstance(expect, dict) or set(expect) != SIDECAR_KEYS:
            results.append(_result(path, item, False, f"sidecar keys must be exactly {sorted(SIDECAR_KEYS)}"))
            continue
        if expect["schema_id"] != schema["$id"]:
            results.append(_result(path, item, False, "sidecar schema_id does not match schema $id"))
            continue
        errs = list(validator.iter_errors(data))
        if not errs:
            results.append(_result(path, item, False, "invalid fixture passed validation"))
            continue
        observed = [(json_pointer(e.absolute_path), e.validator) for e in errs]
        if len(errs) != 1:
            results.append(_result(path, item, False, f"expected exactly one error, observed {observed}"))
            continue
        wanted = (expect["json_pointer"], expect["keyword"])
        if observed[0] != wanted:
            results.append(_result(path, item, False, f"expected {wanted}, observed {observed[0]}"))
        else:
            results.append(_result(path, item, True, f"failed as expected at {wanted}"))
    return results


def run(schemas_dir: Path) -> list[dict]:
    results: list[dict] = []
    schemas = sorted(Path(schemas_dir).glob("*.schema.json"))
    if not schemas:
        return [{"schema": "-", "item": "-", "ok": False, "detail": "no schemas found"}]
    for path in schemas:
        schema, header = check_schema_file(path)
        results.extend(header)
        if schema is not None:
            results.extend(check_fixtures(path, schema))
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("schemas_dir", type=Path)
    args = parser.parse_args(argv)
    results = run(args.schemas_dir)
    failed = [r for r in results if not r["ok"]]
    for r in results:
        status = "PASS" if r["ok"] else "FAIL"
        print(f"{status} {r['schema']} {r['item']} {r['detail']}".rstrip())
    print(f"summary: {len(results) - len(failed)} passed, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
