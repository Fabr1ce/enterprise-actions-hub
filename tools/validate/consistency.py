"""Deterministic cross-specification consistency checker for the EAH specification workspace.

Owned by Agent 7 (see specs/toolchain.md). Run from the workspace root:

    PYTHONPATH=tools .venv/bin/python -m validate.consistency .

Checks (each reports PASS, FAIL, or N/A):

- records: every YAML file loads strictly; known records validate against their schemas.
- registry: every file is covered by specs/artifact-registry.yaml; registered artifacts exist;
  planned artifacts do not; stage order, placeholders, self-review, and stage completion hold.
- ids: identifier format and padding, defined exactly once, references resolve, allocation
  ranges exist, do not overlap, and match the defining owner.
- claims: epistemic state and decision status stay separate, sources fit the state, related
  open questions and assumptions exist, and unresolved blocking claims are listed as blockers.
- evidence: one EVID run record per run, output digests match, manifests reference existing
  runs, aggregate results match check results, and the gate-relevant manifest is fresh.
- gates: specs/program-status.yaml never permits an action that skips a checkpoint or gate.
- agents-md: AGENTS.md contains every required section.
- workflows: the registry holds exactly the fourteen workflow documents and thirteen names.
- secrets: no tracked file contains a credential-shaped string.
- permission-mapping: N/A before Phase 2; must be implemented before the Phase 2 checkpoint.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from validate.schema_fixtures import json_pointer
from validate.strict_yaml import StrictYamlError, load_path

STAGES = [
    "bootstrap", "phase-0", "phase-1", "phase-2", "phase-3", "phase-4",
    "phase-5", "phase-6", "phase-7", "phase-8", "phase-9",
]
DEFAULT_PREFIXES = [
    "FR", "NFR", "EPIC", "FEAT", "STORY", "TASK", "AC", "TEST", "EVID", "THREAT",
    "CTRL", "POL", "RULE", "OQ", "ASM", "ADR", "RISK", "FIND", "CLM",
]
EXPECTED_WORKFLOWS = {
    "specs/workflows/request-lifecycle.md": "Shared request lifecycle",
    "specs/workflows/new-action-request.md": "New action request",
    "specs/workflows/external-action-request.md": "External action request",
    "specs/workflows/action-improvement-request.md": "Action improvement request",
    "specs/workflows/validation-workflow.md": "Metadata validation",
    "specs/workflows/security-assessment.md": "Security assessment",
    "specs/workflows/risk-classification.md": "Risk classification",
    "specs/workflows/approval-workflow.md": "Delegated approval",
    "specs/workflows/publishing-workflow.md": "Controlled publishing",
    "specs/workflows/catalog-synchronization.md": "Catalog synchronization",
    "specs/workflows/reconciliation-workflow.md": "Organization reconciliation",
    "specs/workflows/upstream-monitoring.md": "Upstream update monitoring",
    "specs/workflows/deprecation-workflow.md": "Deprecation and retirement",
    "specs/workflows/exception-management.md": "Exception management",
}
AGENTS_MD_HEADINGS = [
    "1. Purpose and authority",
    "2. Established architecture decisions",
    "3. Agents, ownership, and review duties",
    "4. Lifecycle and stage registry",
    "5. Identifiers and claims",
    "6. Checkpoints and final readiness",
    "7. Change control",
    "8. Evidence",
    "9. Identity isolation and GitHub Apps",
    "10. Governance",
    "11. Engineering standards",
    "12. Collaboration rules",
    "13. Execution restrictions",
    "14. Artifact registry",
]
RECORD_SCHEMAS = {
    "specs/program-status.yaml": "program-status",
    "specs/artifact-registry.yaml": "artifact-registry",
    "specs/id-registry.yaml": "id-registry",
    "specs/claim-register.yaml": "claim-register",
}
RECORD_GLOBS = {
    "specs/evidence/runs/*.yaml": "evidence-record",
    "specs/evidence/manifests/*.yaml": "evidence-manifest",
    "specs/approvals/*.yaml": "checkpoint-record",
}
ID_SCAN_EXCLUDE = ("specs/data/schemas/fixtures/", "tools/")
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".json", ".txt", ".py", ".toml", ".ini", ".cfg"}
SKIP_DIRS = {".git", ".scratch", ".venv", "node_modules", "__pycache__"}
EVIDENCE_PREFIX = "specs/evidence/"
SECRET_PATTERNS = [
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
]
CHECKS = [
    "records", "registry", "ids", "claims", "evidence", "gates",
    "agents-md", "workflows", "secrets", "permission-mapping",
]
APPROVING = {"APPROVED", "APPROVED_WITH_CONDITIONS"}
UNRESOLVED_STATES = {"ASSUMED", "PROPOSED", "OPEN"}


def idx(stage: str) -> int:
    return STAGES.index(stage) if stage in STAGES else -1


# --------------------------------------------------------------------------- files
def list_files(root: Path) -> list[str]:
    root = Path(root)
    if (root / ".git").exists():
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
            check=True, capture_output=True,
        ).stdout.decode()
        files = [f for f in out.split("\0") if f]
        return sorted(f for f in files if (root / f).is_file())
    files = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.is_file():
            files.append(rel.as_posix())
    return sorted(files)


def sha256_file(path: Path) -> str:
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tree_digest(root: Path) -> str:
    """Digest of every listed file except specs/evidence/ (so adding evidence keeps runs valid)."""
    h = hashlib.sha256()
    for rel in list_files(root):
        if rel.startswith(EVIDENCE_PREFIX):
            continue
        h.update(rel.encode() + b"\0" + sha256_file(Path(root) / rel).encode() + b"\n")
    return "sha256:" + h.hexdigest()


# --------------------------------------------------------------------------- context
@dataclass
class Ctx:
    root: Path
    files: list[str]
    load_errors: dict[str, str] = field(default_factory=dict)
    data: dict[str, Any] = field(default_factory=dict)

    def get(self, rel: str):
        return self.data.get(rel)

    def glob(self, pattern: str) -> dict[str, Any]:
        return {f: d for f, d in self.data.items() if fnmatch.fnmatch(f, pattern)}

    @property
    def status(self) -> dict | None:
        return self.get("specs/program-status.yaml")

    @property
    def entries(self) -> list[dict]:
        reg = self.get("specs/artifact-registry.yaml") or {}
        return reg.get("entries", []) if isinstance(reg, dict) else []

    @property
    def claims(self) -> list[dict]:
        reg = self.get("specs/claim-register.yaml") or {}
        return reg.get("claims", []) if isinstance(reg, dict) else []


def load_ctx(root: Path) -> Ctx:
    root = Path(root)
    ctx = Ctx(root=root, files=list_files(root))
    for rel in ctx.files:
        if rel.endswith((".yaml", ".yml")):
            try:
                ctx.data[rel] = load_path(root / rel)
            except StrictYamlError as exc:
                ctx.load_errors[rel] = str(exc)
    return ctx


def result(check: str, details: list[str], na: str | None = None) -> dict:
    if na is not None:
        return {"check": check, "status": "N/A", "details": [na]}
    return {"check": check, "status": "FAIL" if details else "PASS", "details": details}


# --------------------------------------------------------------------------- records
def _schema(root: Path, name: str) -> dict:
    return json.loads((root / "specs" / "data" / "schemas" / f"{name}.schema.json").read_text())


def check_records(ctx: Ctx) -> dict:
    errors = [f"{rel}: {msg}" for rel, msg in sorted(ctx.load_errors.items())]
    targets: dict[str, str] = {}
    for rel, name in RECORD_SCHEMAS.items():
        if rel in ctx.files:
            targets[rel] = name
        else:
            errors.append(f"{rel}: required record is missing")
    for pattern, name in RECORD_GLOBS.items():
        for rel in ctx.files:
            if fnmatch.fnmatch(rel, pattern):
                targets[rel] = name
    for rel, name in sorted(targets.items()):
        if rel in ctx.load_errors:
            continue
        try:
            validator = Draft202012Validator(_schema(ctx.root, name))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{rel}: cannot load schema {name}: {exc}")
            continue
        for err in sorted(validator.iter_errors(ctx.get(rel)), key=lambda e: list(e.absolute_path)):
            errors.append(f"{rel}: '{json_pointer(err.absolute_path)}' {err.validator}: {err.message}")
    return result("records", errors)


# --------------------------------------------------------------------------- registry
def best_entry(entries: list[dict], rel: str) -> dict | None:
    exact = [e for e in entries if e.get("kind") == "file" and e.get("path") == rel]
    if exact:
        return exact[0]
    patterns = [e for e in entries if e.get("kind") == "pattern" and fnmatch.fnmatch(rel, e.get("path", ""))]
    if patterns:
        return max(patterns, key=lambda e: len(e["path"]))
    dirs = [e for e in entries if e.get("kind") == "directory" and rel.startswith(e.get("path", "").rstrip("/") + "/")]
    if dirs:
        return max(dirs, key=lambda e: len(e["path"]))
    return None


def completed_index(status: dict | None) -> int:
    """Index of the latest stage whose outputs must all exist."""
    if not status:
        return -1
    cur = idx(status.get("current_stage", ""))
    state = status.get("stage_state")
    nxt = status.get("next_permitted_action") or {}
    if state in {"awaiting-checkpoint", "approved", "approved-with-conditions"}:
        return cur
    if nxt.get("action") == "execute-stage" and idx(nxt.get("stage", "")) > cur:
        return cur
    return cur - 1


def check_registry(ctx: Ctx) -> dict:
    errors: list[str] = []
    entries = ctx.entries
    if not entries:
        return result("registry", ["specs/artifact-registry.yaml has no readable entries"])
    seen: set[str] = set()
    for e in entries:
        path = e.get("path", "")
        if path in seen:
            errors.append(f"{path}: duplicate registry entry")
        seen.add(path)
        if idx(e.get("created_in", "")) > idx(e.get("finalized_in", "")):
            errors.append(f"{path}: finalized_in precedes created_in")
        ph = e.get("placeholder")
        if ph and idx(ph.get("final_phase", "")) < idx(e.get("created_in", "")):
            errors.append(f"{path}: placeholder final_phase precedes created_in")
        if e.get("owner") in (e.get("reviewers") or []):
            errors.append(f"{path}: owner {e.get('owner')} cannot be its own reviewer")

    owned: dict[int, list[str]] = {}
    for rel in ctx.files:
        e = best_entry(entries, rel)
        if e is None:
            errors.append(f"{rel}: not covered by any artifact registry entry")
            continue
        owned.setdefault(id(e), []).append(rel)
        if e.get("status") == "planned":
            errors.append(f"{rel}: exists but its registry entry {e['path']} is still 'planned'")

    for e in entries:
        path, kind, status = e.get("path", ""), e.get("kind"), e.get("status")
        if status == "planned":
            continue
        if kind == "file" and path not in ctx.files:
            errors.append(f"{path}: registered as {status} but missing")
        elif kind == "directory" and not (ctx.root / path).is_dir():
            errors.append(f"{path}/: registered as {status} but missing")
        elif kind == "pattern" and not any(fnmatch.fnmatch(f, path) for f in ctx.files):
            errors.append(f"{path}: registered as {status} but matches no file")

    done = completed_index(ctx.status)
    for e in entries:
        if e.get("status") == "planned" and idx(e.get("created_in", "")) <= done:
            errors.append(f"{e['path']}: created_in {e['created_in']} is complete but the artifact is still planned")
    if ctx.status and ctx.status.get("stage_state") == "awaiting-checkpoint":
        for e in entries:
            if e.get("status") == "draft":
                errors.append(f"{e['path']}: still 'draft' while the stage awaits its checkpoint")
    return result("registry", errors)


# --------------------------------------------------------------------------- ids
@dataclass
class IdIndex:
    definitions: dict[str, list[tuple[str, str | None]]]  # id -> [(file, declared owner)]
    references: dict[str, set[str]]  # id -> files
    underpadded: list[tuple[str, str]]


def _prefixes(ctx: Ctx) -> list[str]:
    reg = ctx.get("specs/id-registry.yaml") or {}
    found = [p.get("prefix") for p in reg.get("prefixes", [])] if isinstance(reg, dict) else []
    return [p for p in found if p] or DEFAULT_PREFIXES


def scan_ids(ctx: Ctx) -> IdIndex:
    prefixes = "|".join(sorted(_prefixes(ctx), key=len, reverse=True))
    id_re = re.compile(rf"(?<![A-Za-z0-9_-])((?:{prefixes})-[0-9]{{3,}})(?![0-9A-Za-z])")
    short_re = re.compile(rf"(?<![A-Za-z0-9_-])((?:{prefixes})-[0-9]{{1,2}})(?![0-9A-Za-z-])")
    heading_re = re.compile(rf"^#{{1,6}}\s+((?:{prefixes})-[0-9]{{3,}})(?=[:\s]|$)")
    owner_re = re.compile(r"Owner:?\**\s*`?(agent-[1-9])`?")
    defs: dict[str, list[tuple[str, str | None]]] = {}
    refs: dict[str, set[str]] = {}
    short: list[tuple[str, str]] = []

    for rel in ctx.files:
        if rel.startswith(ID_SCAN_EXCLUDE) or Path(rel).suffix not in TEXT_SUFFIXES:
            continue
        try:
            text = (ctx.root / rel).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        lines = text.splitlines()
        for n, line in enumerate(lines):
            m = heading_re.match(line) if rel.endswith(".md") else None
            if m:
                owner = None
                for nxt in lines[n + 1 : n + 16]:
                    if heading_re.match(nxt) or nxt.startswith("#"):
                        break
                    om = owner_re.search(nxt)
                    if om:
                        owner = om.group(1)
                        break
                defs.setdefault(m.group(1), []).append((rel, owner))
            for sm in short_re.finditer(line):
                short.append((rel, sm.group(1)))
            for im in id_re.finditer(line):
                refs.setdefault(im.group(1), set()).add(rel)

    for rel, data in ctx.glob("specs/evidence/runs/*.yaml").items():
        if isinstance(data, dict) and isinstance(data.get("id"), str):
            defs.setdefault(data["id"], []).append((rel, None))
    for claim in ctx.claims:
        if isinstance(claim, dict) and isinstance(claim.get("id"), str):
            defs.setdefault(claim["id"], []).append(("specs/claim-register.yaml", claim.get("owner")))
    return IdIndex(defs, refs, short)


def _num(ident: str) -> tuple[str, int]:
    prefix, _, digits = ident.rpartition("-")
    return prefix, int(digits)


def check_ids(ctx: Ctx) -> dict:
    errors: list[str] = []
    reg = ctx.get("specs/id-registry.yaml")
    if not isinstance(reg, dict):
        return result("ids", ["specs/id-registry.yaml is missing or unreadable"])
    prefixes = {p["prefix"] for p in reg.get("prefixes", [])}
    ranges = reg.get("ranges", [])
    reserved = {r["id"] for r in reg.get("reserved", [])}

    by_prefix: dict[str, list[dict]] = {}
    for r in ranges:
        if r["prefix"] not in prefixes:
            errors.append(f"range for unknown prefix {r['prefix']}")
        if r["start"] > r["end"]:
            errors.append(f"range {r['prefix']} {r['start']}-{r['end']} is inverted")
        by_prefix.setdefault(r["prefix"], []).append(r)
    for prefix, rs in by_prefix.items():
        rs = sorted(rs, key=lambda r: r["start"])
        for a, b in zip(rs, rs[1:]):
            if b["start"] <= a["end"]:
                errors.append(f"ranges overlap for {prefix}: {a['start']}-{a['end']} and {b['start']}-{b['end']}")
    for rid in reserved:
        if rid.split("-")[0] not in prefixes:
            errors.append(f"reserved {rid} uses an unknown prefix")

    index = scan_ids(ctx)
    for rel, ident in index.underpadded:
        errors.append(f"{rel}: {ident} is not zero-padded to at least three digits")

    for ident, places in sorted(index.definitions.items()):
        if len(places) != 1:
            errors.append(f"{ident} defined {len(places)} times: {sorted(p for p, _ in places)}")
        if ident in reserved:
            errors.append(f"{ident} is reserved but also defined; remove the reservation when defining it")
        prefix, num = _num(ident)
        matching = [r for r in by_prefix.get(prefix, []) if r["start"] <= num <= r["end"]]
        if not matching:
            errors.append(f"{ident} is not inside any allocated range")
            continue
        range_owner = matching[0]["owner"]
        for rel, declared in places:
            owner = declared
            if owner is None:
                e = best_entry(ctx.entries, rel)
                owner = e.get("owner") if e else None
            if owner != range_owner:
                errors.append(f"{ident} in {rel}: owner {owner} does not match range owner {range_owner}")

    for ident, places in sorted(index.references.items()):
        if ident not in index.definitions and ident not in reserved:
            errors.append(f"{ident} referenced in {sorted(places)} but never defined or reserved")
    return result("ids", errors)


# --------------------------------------------------------------------------- claims
def check_claims(ctx: Ctx) -> dict:
    errors: list[str] = []
    status = ctx.status or {}
    blockers = set(status.get("blockers", []))
    runs = {d.get("id") for d in ctx.glob("specs/evidence/runs/*.yaml").values() if isinstance(d, dict)}
    for claim in ctx.claims:
        cid = claim.get("id", "?")
        state = claim.get("epistemic_state")
        related = claim.get("related_ids", [])
        sources = claim.get("sources", [])
        if state == "OPEN" and not any(r.startswith("OQ-") for r in related):
            errors.append(f"{cid}: OPEN claim must relate to an OQ- open question")
        if state == "ASSUMED" and not any(r.startswith("ASM-") for r in related):
            errors.append(f"{cid}: ASSUMED claim must relate to an ASM- assumption")
        if state == "GIVEN" and (not sources or any(s.get("kind") != "human-instruction" for s in sources)):
            errors.append(f"{cid}: GIVEN claim must cite only human-instruction sources")
        if state == "VERIFIED":
            for s in sources:
                if s.get("kind") in {"official-documentation", "repository"}:
                    missing = [k for k in ("retrieved_at", "version", "digest") if not s.get(k)]
                    if s.get("kind") == "official-documentation" and not s.get("product"):
                        missing.append("product")
                    if missing:
                        errors.append(f"{cid}: VERIFIED source {s.get('ref')} lacks {missing}")
        for s in sources:
            if s.get("kind") == "evidence-record" and s.get("ref") not in runs:
                errors.append(f"{cid}: evidence source {s.get('ref')} does not exist")
        for art in claim.get("affected_artifacts", []):
            known = best_entry(ctx.entries, art) or any(e.get("path") == art for e in ctx.entries)
            if not known:
                errors.append(f"{cid}: affected artifact {art} is not in the artifact registry")
        b = claim.get("blocking", {})
        unresolved = state in UNRESOLVED_STATES and claim.get("decision_status") != "APPROVED"
        blocking = b.get("human_decision") == "blocking" or (b.get("proposed") and b.get("human_decision") is None)
        if unresolved and blocking and not ({cid, *related} & blockers):
            errors.append(f"{cid}: unresolved blocking claim is not listed in program-status blockers")
    return result("claims", errors)


# --------------------------------------------------------------------------- evidence
def manifest_for(ctx: Ctx, stage: str) -> tuple[str, dict] | None:
    for rel, data in ctx.glob("specs/evidence/manifests/*.yaml").items():
        if isinstance(data, dict) and data.get("stage") == stage:
            return rel, data
    return None


def expected_aggregate(checks: list[dict], gaps: list[dict]) -> str:
    statuses = [c.get("status") for c in checks]
    if "fail" in statuses:
        return "fail"
    if any(g.get("blocking") for g in gaps):
        return "blocked"
    if any(s in {"blocked", "not-applicable"} for s in statuses):
        return "pass-with-gaps"
    return "pass"


def gate_manifest_stage(status: dict | None) -> str | None:
    if not status:
        return None
    if status.get("stage_state") == "awaiting-checkpoint":
        return status.get("current_stage")
    nxt = status.get("next_permitted_action") or {}
    if status.get("current_stage") == "bootstrap" and nxt.get("action") == "execute-stage":
        return "bootstrap"
    return None


def check_evidence(ctx: Ctx) -> dict:
    errors: list[str] = []
    runs: dict[str, dict] = {}
    for rel, data in ctx.glob("specs/evidence/runs/*.yaml").items():
        if not isinstance(data, dict):
            continue
        rid = data.get("id")
        if Path(rel).stem != rid:
            errors.append(f"{rel}: file name does not match id {rid}")
        if rid in runs:
            errors.append(f"{rid}: duplicate run record")
        runs[rid] = data
        out = data.get("output_location", "")
        if out not in ctx.files:
            errors.append(f"{rid}: output {out} is missing")
        elif sha256_file(ctx.root / out) != data.get("output_digest"):
            errors.append(f"{rid}: output digest does not match {out}")

    for rel, m in ctx.glob("specs/evidence/manifests/*.yaml").items():
        if not isinstance(m, dict):
            continue
        mid = m.get("id")
        refs = m.get("evid_refs", [])
        for r in refs:
            if r not in runs:
                errors.append(f"{mid}: references missing run {r}")
        gaps = m.get("gaps", [])
        gap_map = {(g.get("check"), g.get("status")) for g in gaps}
        for chk in m.get("required_checks", []):
            name, st, crefs = chk.get("check"), chk.get("status"), chk.get("evid_refs", [])
            for r in crefs:
                if r not in refs:
                    errors.append(f"{mid}: check {name} cites {r} outside evid_refs")
            if st != "not-applicable" and not crefs:
                errors.append(f"{mid}: check {name} has status {st} but no run")
            known = [runs[r] for r in crefs if r in runs]
            if known:
                last = sorted(known, key=lambda d: _num(d["id"])[1])[-1]
                if last.get("result") != st:
                    errors.append(f"{mid}: check {name} is {st} but latest run {last['id']} is {last.get('result')}")
                if any(k.get("check") != name for k in known):
                    errors.append(f"{mid}: check {name} cites a run for a different check")
            if st in {"blocked", "not-applicable"} and (name, st) not in gap_map:
                errors.append(f"{mid}: {st} check {name} is not listed in gaps")
        for r in refs:
            run = runs.get(r)
            if run is None:
                continue
            if run.get("stage") != m.get("stage"):
                errors.append(f"{mid}: run {r} belongs to stage {run.get('stage')}")
            if run.get("inputs", {}).get("tree_digest") != m.get("inputs_tree_digest"):
                errors.append(f"{mid}: run {r} was made on a different tree than the manifest")
        want = expected_aggregate(m.get("required_checks", []), gaps)
        if m.get("aggregate_result") != want:
            errors.append(f"{mid}: aggregate_result {m.get('aggregate_result')} should be {want}")

    stage = gate_manifest_stage(ctx.status)
    if stage:
        found = manifest_for(ctx, stage)
        if not found:
            errors.append(f"no evidence manifest for gate-relevant stage {stage}")
        else:
            rel, m = found
            current = tree_digest(ctx.root)
            if m.get("inputs_tree_digest") != current:
                errors.append(f"{m.get('id')}: stale; manifest tree {m.get('inputs_tree_digest')} != current {current}")
    return result("evidence", errors)


# --------------------------------------------------------------------------- gates
def approvals(ctx: Ctx) -> list[dict]:
    return [d for d in ctx.glob("specs/approvals/*.yaml").values() if isinstance(d, dict)]


def approved(ctx: Ctx, stage: str) -> bool:
    gate = {"phase-6": "review-entry-gate", "phase-7": "readiness-gate"}.get(stage, "checkpoint")
    return any(a.get("stage") == stage and a.get("gate") == gate and a.get("decision") in APPROVING
               for a in approvals(ctx))


def _commit_exists(root: Path, sha: str) -> bool:
    if not (root / ".git").exists():
        return True
    proc = subprocess.run(["git", "-C", str(root), "cat-file", "-e", f"{sha}^{{commit}}"], capture_output=True)
    return proc.returncode == 0


def check_gates(ctx: Ctx) -> dict:
    errors: list[str] = []
    st = ctx.status
    if not isinstance(st, dict):
        return result("gates", ["specs/program-status.yaml is missing or unreadable"])
    cur, state = st.get("current_stage", ""), st.get("stage_state")
    nxt = st.get("next_permitted_action") or {}
    action, target = nxt.get("action"), nxt.get("stage", "")

    if state == "awaiting-checkpoint" and not (action == "human-checkpoint-decision" and target == cur):
        errors.append(f"stage {cur} awaits its checkpoint; next action must be human-checkpoint-decision for {cur}")
    if state == "rejected" and not (action == "remediate-and-resubmit" and target == cur):
        errors.append(f"stage {cur} was rejected; next action must be remediate-and-resubmit for {cur}")
    if state == "blocked" and action != "human-decision-required":
        errors.append(f"stage {cur} is blocked; next action must be human-decision-required")

    if action == "execute-stage":
        if idx(target) not in (idx(cur), idx(cur) + 1):
            errors.append(f"cannot execute {target} from current stage {cur}")
        if target == "phase-0":
            bm = manifest_for(ctx, "bootstrap")
            ok = bm and bm[1].get("aggregate_result") in {"pass", "pass-with-gaps"} and not any(
                g.get("blocking") for g in bm[1].get("gaps", []))
            if not ok:
                errors.append("phase-0 requires a passing bootstrap evidence manifest with no blocking gaps")
        elif target == "phase-8":
            if not (st.get("implementation_authorization") or {}).get("authorized"):
                errors.append("phase-8 requires explicit implementation authorization")
        elif idx(target) >= idx("phase-1"):
            prev = STAGES[idx(target) - 1]
            if not approved(ctx, prev):
                errors.append(f"{target} requires a human approval record (APPROVED or APPROVED_WITH_CONDITIONS) for {prev}")

    if st.get("final_readiness") == "SPEC-GO":
        if not approved(ctx, "phase-7"):
            errors.append("SPEC-GO requires an approving phase-7 readiness-gate record")
        if st.get("blockers"):
            errors.append("SPEC-GO is not allowed while blockers remain")
        for claim in ctx.claims:
            if claim.get("epistemic_state") in UNRESOLVED_STATES and claim.get("decision_status") != "APPROVED" \
                    and claim.get("blocking", {}).get("human_decision") != "non-blocking":
                errors.append(f"SPEC-GO forbidden: {claim.get('id')} is an unresolved blocking claim")

    auth = st.get("implementation_authorization") or {}
    if auth.get("authorized"):
        if st.get("final_readiness") != "SPEC-GO":
            errors.append("implementation authorization requires SPEC-GO")
        rec = auth.get("record")
        if not rec or rec not in ctx.files:
            errors.append(f"implementation authorization record {rec} does not exist")
        p7 = [a for a in approvals(ctx) if a.get("stage") == "phase-7" and a.get("decision") in APPROVING]
        if not p7 or p7[-1].get("candidate_commit") != auth.get("authorized_sha"):
            errors.append("authorized_sha must equal the approved final phase-7 commit")

    lineage = st.get("approval_lineage", [])
    for item in lineage:
        if item.get("record") not in ctx.files:
            errors.append(f"approval lineage record {item.get('record')} does not exist")
    approving = [i for i in lineage if i.get("decision") in APPROVING]
    if approving and st.get("latest_approved_commit") != approving[-1].get("commit"):
        errors.append("latest_approved_commit does not match the last approving lineage entry")
    if not approving and st.get("latest_approved_commit"):
        errors.append("latest_approved_commit is set but no approving lineage exists")
    records = {rel: d for rel, d in ctx.glob("specs/approvals/*.yaml").items() if isinstance(d, dict)}
    superseded = set()
    for rel, a in records.items():
        target = a.get("supersedes")
        if target:
            if target not in records:
                errors.append(f"{rel} supersedes {target}, which is not a checkpoint record")
            superseded.add(target)
    for rel, a in records.items():
        sha = a.get("candidate_commit", "")
        # A superseded record keeps its original SHA (append-only), which may be absent after an
        # authorized history rewrite; the superseding record must name a commit that exists.
        if sha and rel not in superseded and not _commit_exists(ctx.root, sha):
            errors.append(f"approval for {a.get('stage')} names unknown commit {sha}")
    return result("gates", errors)


# --------------------------------------------------------------------------- misc
def check_agents_md(ctx: Ctx) -> dict:
    path = ctx.root / "AGENTS.md"
    if not path.is_file():
        return result("agents-md", ["AGENTS.md is missing"])
    headings = {line[3:].strip() for line in path.read_text().splitlines() if line.startswith("## ")}
    return result("agents-md", [f"AGENTS.md lacks section '## {h}'" for h in AGENTS_MD_HEADINGS if h not in headings])


def check_workflows(ctx: Ctx) -> dict:
    errors: list[str] = []
    wf = {e["path"]: e.get("workflow") for e in ctx.entries if e.get("workflow")}
    if set(wf) != set(EXPECTED_WORKFLOWS):
        missing = sorted(set(EXPECTED_WORKFLOWS) - set(wf))
        extra = sorted(set(wf) - set(EXPECTED_WORKFLOWS))
        errors.append(f"workflow documents differ from the required fourteen; missing={missing} extra={extra}")
    for path, w in wf.items():
        want = EXPECTED_WORKFLOWS.get(path)
        if want and w.get("name") != want:
            errors.append(f"{path}: workflow name '{w.get('name')}' should be '{want}'")
    roles = [w.get("role") for w in wf.values()]
    if roles.count("shared-lifecycle") != 1 or roles.count("required-workflow") != 13:
        errors.append("need exactly one shared-lifecycle document and thirteen required workflows")
    return result("workflows", errors)


def check_secrets(ctx: Ctx) -> dict:
    errors: list[str] = []
    for rel in ctx.files:
        try:
            text = (ctx.root / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"{rel}: matches credential pattern {pat.pattern[:24]}...")
    return result("secrets", errors)


def check_permission_mapping(ctx: Ctx) -> dict:
    cur = idx((ctx.status or {}).get("current_stage", "bootstrap"))
    if cur < idx("phase-2"):
        return result("permission-mapping", [], na="App permission matrix is created in Phase 2")
    return result("permission-mapping", [
        "permission-to-endpoint mapping check is not implemented yet; Agent 7 must add it before the Phase 2 checkpoint"
    ])


def run_all(root: Path) -> list[dict]:
    ctx = load_ctx(Path(root))
    return [
        check_records(ctx),
        check_registry(ctx),
        check_ids(ctx),
        check_claims(ctx),
        check_evidence(ctx),
        check_gates(ctx),
        check_agents_md(ctx),
        check_workflows(ctx),
        check_secrets(ctx),
        check_permission_mapping(ctx),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="EAH specification consistency checker")
    parser.add_argument("root", type=Path, nargs="?", default=Path("."))
    args = parser.parse_args(argv)
    results = run_all(args.root)
    for r in results:
        print(f"{r['status']:<4} {r['check']}")
        for d in r["details"]:
            print(f"     - {d}")
    failed = [r for r in results if r["status"] == "FAIL"]
    print(f"summary: {len(results) - len(failed)} not failing, {len(failed)} failing")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
