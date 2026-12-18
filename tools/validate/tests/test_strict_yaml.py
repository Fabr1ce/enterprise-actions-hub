"""Tests for the strict YAML 1.2 loader used before JSON Schema validation."""

import pytest

from validate.strict_yaml import StrictYamlError, loads


def test_loads_plain_mapping():
    assert loads("a: 1\nb: [x, y]\n") == {"a": 1, "b": ["x", "y"]}


def test_yaml_1_2_booleans_are_strict():
    # YAML 1.1 would turn these into booleans; YAML 1.2 core schema keeps strings.
    assert loads("a: yes\nb: on\nc: true\n") == {"a": "yes", "b": "on", "c": True}


def test_rejects_duplicate_keys():
    with pytest.raises(StrictYamlError, match="duplicate key"):
        loads("a: 1\na: 2\n")


def test_rejects_anchor():
    with pytest.raises(StrictYamlError, match="anchor"):
        loads("a: &x 1\n")


def test_rejects_alias():
    with pytest.raises(StrictYamlError, match="anchor|alias"):
        loads("a: &x 1\nb: *x\n")


def test_rejects_merge_key():
    with pytest.raises(StrictYamlError, match="merge key"):
        loads("base: {a: 1}\nchild:\n  <<: {a: 2}\n")


def test_rejects_explicit_custom_tag():
    with pytest.raises(StrictYamlError, match="tag"):
        loads("a: !python/object:os.system 'ls'\n")


def test_rejects_explicit_standard_tag():
    # Even standard explicit tags are rejected so typing stays implicit and reviewable.
    with pytest.raises(StrictYamlError, match="tag"):
        loads("a: !!str 1\n")


def test_rejects_multiple_documents():
    with pytest.raises(StrictYamlError, match="exactly one document"):
        loads("a: 1\n---\nb: 2\n")


def test_rejects_empty_document():
    with pytest.raises(StrictYamlError, match="exactly one document"):
        loads("")


def test_timestamps_stay_strings():
    # Timestamps must stay strings so JSON Schema "format" checks see the raw value.
    assert loads("t: 2026-12-14T00:00:00Z\n") == {"t": "2026-12-14T00:00:00Z"}
