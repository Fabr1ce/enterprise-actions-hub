"""Tests for the JSON Schema fixture runner and its sidecar expectations."""

import json
from pathlib import Path

import pytest

from validate.schema_fixtures import run

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://eah.invalid/schemas/thing.schema.json",
    "type": "object",
    "required": ["name"],
    "additionalProperties": False,
    "properties": {"name": {"type": "string", "minLength": 1}},
}


def build(tmp_path: Path, schema=SCHEMA, valid=("name: ok\n",), invalid=None):
    sdir = tmp_path / "schemas"
    sdir.mkdir()
    (sdir / "thing.schema.json").write_text(json.dumps(schema))
    fdir = sdir / "fixtures" / "thing"
    (fdir / "valid").mkdir(parents=True)
    (fdir / "invalid").mkdir(parents=True)
    for i, text in enumerate(valid):
        (fdir / "valid" / f"v{i}.yaml").write_text(text)
    if invalid is None:
        invalid = [("name: ''\n", {"json_pointer": "/name", "keyword": "minLength"})]
    for i, (text, expect) in enumerate(invalid):
        (fdir / "invalid" / f"i{i}.yaml").write_text(text)
        if expect is not None:
            sidecar = {"schema_id": schema.get("$id"), "rationale": "test", **expect}
            (fdir / "invalid" / f"i{i}.expect.yaml").write_text(
                "\n".join(f"{k}: {json.dumps(v)}" for k, v in sidecar.items()) + "\n"
            )
    return sdir


def errors(sdir):
    return [r for r in run(sdir) if not r["ok"]]


def test_green_suite_passes(tmp_path):
    assert errors(build(tmp_path)) == []


def test_wrong_pointer_in_sidecar_fails(tmp_path):
    sdir = build(tmp_path, invalid=[("name: ''\n", {"json_pointer": "/other", "keyword": "minLength"})])
    assert any("expected" in r["detail"] for r in errors(sdir))


def test_wrong_keyword_in_sidecar_fails(tmp_path):
    sdir = build(tmp_path, invalid=[("name: ''\n", {"json_pointer": "/name", "keyword": "type"})])
    assert errors(sdir)


def test_invalid_fixture_that_passes_fails_run(tmp_path):
    sdir = build(tmp_path, invalid=[("name: fine\n", {"json_pointer": "/name", "keyword": "minLength"})])
    assert any("passed validation" in r["detail"] for r in errors(sdir))


def test_invalid_fixture_with_multiple_errors_fails(tmp_path):
    text = "name: ''\nextra: 1\n"
    sdir = build(tmp_path, invalid=[(text, {"json_pointer": "/name", "keyword": "minLength"})])
    assert any("exactly one" in r["detail"] for r in errors(sdir))


def test_missing_sidecar_fails(tmp_path):
    sdir = build(tmp_path, invalid=[("name: ''\n", None)])
    assert any("sidecar" in r["detail"] for r in errors(sdir))


def test_valid_fixture_that_fails_fails_run(tmp_path):
    sdir = build(tmp_path, valid=("name: ''\n",))
    assert errors(sdir)


def test_requires_at_least_one_valid_and_invalid(tmp_path):
    sdir = build(tmp_path, valid=(), invalid=[])
    details = " ".join(r["detail"] for r in errors(sdir))
    assert "valid fixture" in details and "invalid fixture" in details


def test_rejects_wrong_draft(tmp_path):
    schema = dict(SCHEMA, **{"$schema": "http://json-schema.org/draft-07/schema#"})
    assert any("2020-12" in r["detail"] for r in errors(build(tmp_path, schema=schema)))


def test_rejects_missing_id(tmp_path):
    schema = {k: v for k, v in SCHEMA.items() if k != "$id"}
    assert any("$id" in r["detail"] for r in errors(build(tmp_path, schema=schema)))


def test_rejects_metaschema_violation(tmp_path):
    schema = dict(SCHEMA, type="not-a-type")
    assert any("metaschema" in r["detail"] for r in errors(build(tmp_path, schema=schema)))


def test_sidecar_schema_id_must_match(tmp_path):
    sdir = build(tmp_path)
    sidecar = next((sdir / "fixtures" / "thing" / "invalid").glob("*.expect.yaml"))
    sidecar.write_text(sidecar.read_text().replace("thing.schema.json", "other.schema.json"))
    assert any("schema_id" in r["detail"] for r in errors(sdir))


def test_strict_yaml_applies_to_fixtures(tmp_path):
    sdir = build(tmp_path, valid=("name: ok\nname: dup\n",))
    assert any("duplicate key" in r["detail"] for r in errors(sdir))


@pytest.mark.parametrize("pointer_text", ["/a~1b"])
def test_json_pointer_escaping(tmp_path, pointer_text):
    schema = dict(
        SCHEMA,
        required=[],
        properties={"a/b": {"type": "integer"}},
    )
    sdir = build(
        tmp_path,
        schema=schema,
        valid=("{}\n",),
        invalid=[('"a/b": x\n', {"json_pointer": pointer_text, "keyword": "type"})],
    )
    assert errors(sdir) == []
