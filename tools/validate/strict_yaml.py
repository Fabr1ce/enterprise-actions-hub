"""Strict YAML 1.2 loader for EAH specification records.

Every YAML file is checked here before JSON Schema validation (see specs/toolchain.md).

Rules:
- YAML 1.2 core schema via ruamel.yaml (pinned in tools/requirements.txt).
- Exactly one document per file.
- Duplicate mapping keys are rejected.
- Anchors, aliases, and merge keys (`<<`) are rejected.
- Explicit tags of any kind (`!foo`, `!!str`) are rejected.
- Timestamps stay strings so JSON Schema `format` checks see the raw text.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

from ruamel.yaml import YAML
from ruamel.yaml.constructor import DuplicateKeyError, SafeConstructor
from ruamel.yaml.error import YAMLError
from ruamel.yaml.events import (
    AliasEvent,
    MappingStartEvent,
    ScalarEvent,
    SequenceStartEvent,
)


class StrictYamlError(ValueError):
    """Raised when a YAML stream breaks the strict loading rules."""


class _StringTimestampConstructor(SafeConstructor):
    """Safe constructor that keeps timestamps as their source strings."""


_StringTimestampConstructor.add_constructor(
    "tag:yaml.org,2002:timestamp",
    lambda constructor, node: constructor.construct_scalar(node),
)


def _new_yaml() -> YAML:
    yaml = YAML(typ="safe", pure=True)
    yaml.version = (1, 2)
    yaml.Constructor = _StringTimestampConstructor
    yaml.allow_duplicate_keys = False
    return yaml


def _check_events(text: str) -> None:
    yaml = _new_yaml()
    try:
        for event in yaml.parse(io.StringIO(text)):
            if isinstance(event, AliasEvent):
                raise StrictYamlError(f"alias '*{event.anchor}' is not allowed")
            if isinstance(event, (ScalarEvent, MappingStartEvent, SequenceStartEvent)):
                if event.anchor is not None:
                    raise StrictYamlError(f"anchor '&{event.anchor}' is not allowed")
                if event.tag is not None:
                    raise StrictYamlError(f"explicit tag '{event.tag}' is not allowed")
            if isinstance(event, ScalarEvent) and event.value == "<<" and event.style is None:
                raise StrictYamlError("merge key '<<' is not allowed")
    except YAMLError as exc:  # syntax errors
        raise StrictYamlError(f"YAML syntax error: {exc}") from exc


def loads(text: str) -> Any:
    """Parse one strict YAML 1.2 document and return plain Python data."""
    _check_events(text)
    yaml = _new_yaml()
    try:
        documents = list(yaml.load_all(io.StringIO(text)))
    except DuplicateKeyError as exc:
        raise StrictYamlError(f"duplicate key: {exc.problem}") from exc
    except YAMLError as exc:
        raise StrictYamlError(f"YAML error: {exc}") from exc
    if len(documents) != 1:
        raise StrictYamlError(f"expected exactly one document, found {len(documents)}")
    return documents[0]


def load_path(path: Path) -> Any:
    try:
        return loads(Path(path).read_text(encoding="utf-8"))
    except StrictYamlError as exc:
        raise StrictYamlError(f"{path}: {exc}") from exc
