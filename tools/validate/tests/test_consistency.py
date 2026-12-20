"""Tests for the deterministic cross-specification consistency checker.

Each test builds a small, self-consistent specification tree, confirms it passes,
then breaks one rule and confirms the matching check fails.
"""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from validate import consistency as c

SCHEMAS = Path(__file__).resolve().parents[3] / "specs" / "data" / "schemas"
D64 = "sha256:" + "0" * 64
TS = "2026-12-14T00:00:00Z"
SHA = "0123456789abcdef0123456789abcdef01234567"


def dump(data) -> str:
    # JSON is valid YAML 1.2 and keeps the builder free of a YAML emitter.
    return json.dumps(data, indent=2) + "\n"


def entry(path, owner="agent-2", kind="file", created="bootstrap", final="phase-0", status="draft", **extra):
    e = {
        "path": path,
        "kind": kind,
        "owner": owner,
        "created_in": created,
        "finalized_in": final,
        "criticality": ["process-critical"],
        "reviewers": ["agent-9"] if owner != "agent-9" else ["agent-2"],
        "status": status,
        "controlling_approval": None,
        "proposed_addition": False,
        "description": f"test entry for {path}",
    }
    e.update(extra)
    return e


WORKFLOWS = [(p, n) for p, n in c.EXPECTED_WORKFLOWS.items()]


class Tree:
    """Builds a minimal valid tree; tests mutate fields then call write()."""

    def __init__(self, root: Path):
        self.root = root
        self.status = {
            "schema_version": 1,
            "record_type": "program-status",
            "program": "enterprise-actions-hub-specification",
            "updated_at": TS,
            "current_stage": "bootstrap",
            "stage_state": "in-progress",
            "latest_candidate_commit": None,
            "latest_approved_commit": None,
            "approval_lineage": [],
            "blockers": ["OQ-001"],
            "active_changes": [],
            "next_permitted_action": {
                "action": "execute-stage",
                "stage": "phase-0",
                "description": "Begin Phase 0 discovery.",
            },
            "final_readiness": "NO-GO",
            "implementation_authorization": {
                "authorized": False,
                "authorized_sha": None,
                "repositories": [],
                "record": None,
            },
            "human_decisions": ["CLM-001"],
        }
        self.entries = [
            entry("AGENTS.md"),
            entry("specs/program-status.yaml"),
            entry("specs/artifact-registry.yaml"),
            entry("specs/id-registry.yaml"),
            entry("specs/claim-register.yaml", proposed_addition=True),
            entry("specs/open-questions-and-assumptions.md"),
            entry("specs/data/schemas", kind="directory", owner="agent-5"),
            entry("specs/evidence/runs/*.yaml", kind="pattern", owner="agent-7"),
            entry("specs/evidence/outputs/*.txt", kind="pattern", owner="agent-7"),
            entry("specs/evidence/manifests/*.yaml", kind="pattern", owner="agent-7"),
            entry("README.md", owner="agent-8", status="placeholder", final="phase-5",
                  placeholder={"final_owner": "agent-8", "final_phase": "phase-5"}),
            entry("specs/approvals", kind="directory", created="phase-1", final="phase-7", status="planned"),
        ] + [
            entry(p, owner="agent-6", created="phase-3" if n == "Shared request lifecycle" else "phase-5",
                  final="phase-5", status="planned",
                  workflow={"role": "shared-lifecycle" if n == "Shared request lifecycle" else "required-workflow",
                            "name": n})
            for p, n in WORKFLOWS
        ]
        self.ids = {
            "schema_version": 1,
            "record_type": "id-registry",
            "minimum_digits": 3,
            "prefixes": [
                {"prefix": p, "meaning": p, "proposed_addition": p == "CLM"} for p in c.DEFAULT_PREFIXES
            ],
            "ranges": [
                {"prefix": "OQ", "start": 1, "end": 99, "owner": "agent-2", "purpose": "a2"},
                {"prefix": "OQ", "start": 100, "end": 199, "owner": "agent-3", "purpose": "a3"},
                {"prefix": "CLM", "start": 1, "end": 99, "owner": "agent-2", "purpose": "a2"},
                {"prefix": "EVID", "start": 1, "end": 999, "owner": "agent-7", "purpose": "runs"},
            ],
            "reserved": [{"id": "EPIC-001", "reason": "required", "define_in": "phase-6"}],
        }
        self.claims = [
            {
                "id": "CLM-001",
                "statement": "Workspace path is set by the human.",
                "owner": "agent-2",
                "affected_artifacts": ["specs/program-status.yaml"],
                "epistemic_state": "GIVEN",
                "decision_status": "UNDECIDED",
                "blocking": {"proposed": False, "rationale": "decision", "human_decision": None},
                "sources": [{"kind": "human-instruction", "ref": "chat/1"}],
                "related_ids": [],
            },
            {
                "id": "CLM-002",
                "statement": "Product and version are unknown.",
                "owner": "agent-2",
                "affected_artifacts": ["specs/open-questions-and-assumptions.md"],
                "epistemic_state": "OPEN",
                "decision_status": "UNDECIDED",
                "blocking": {"proposed": True, "rationale": "platform-dependent", "human_decision": None},
                "sources": [],
                "related_ids": ["OQ-001"],
            },
        ]
        self.agents_md = "\n".join(f"## {h}\n\ntext\n" for h in c.AGENTS_MD_HEADINGS) + "\nSee EPIC-001.\n"
        self.oq_md = "# Open questions\n\n### OQ-001: Product and version\n\n- Owner: agent-2\n\nRefs CLM-002.\n\n" \
                     "### OQ-100: Org structure\n\n- Owner: agent-3\n"
        self.runs: list[dict] = []
        self.manifest: dict | None = None
        self.extra_files: dict[str, str] = {}

    # -- writing ---------------------------------------------------------
    def write_static(self):
        r = self.root
        (r / "specs" / "data").mkdir(parents=True, exist_ok=True)
        dst = r / "specs" / "data" / "schemas"
        if not dst.exists():
            dst.mkdir()
            for f in SCHEMAS.glob("*.schema.json"):
                (dst / f.name).write_text(f.read_text())
        (r / "AGENTS.md").write_text(self.agents_md)
        (r / "README.md").write_text("# Placeholder\n")
        (r / "specs" / "open-questions-and-assumptions.md").write_text(self.oq_md)
        (r / "specs" / "program-status.yaml").write_text(dump(self.status))
        (r / "specs" / "artifact-registry.yaml").write_text(
            dump({"schema_version": 1, "record_type": "artifact-registry", "entries": self.entries}))
        (r / "specs" / "id-registry.yaml").write_text(dump(self.ids))
        (r / "specs" / "claim-register.yaml").write_text(
            dump({"schema_version": 1, "record_type": "claim-register", "claims": self.claims}))
        for rel, text in self.extra_files.items():
            p = r / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)

    def add_run(self, evid="EVID-001", result="pass", check="schema-fixtures"):
        out = f"specs/evidence/outputs/{evid}.txt"
        p = self.root / out
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"output {evid}\n")
        run = {
            "id": evid,
            "schema_version": 1,
            "record_type": "evidence-record",
            "stage": self.status["current_stage"],
            "check": check,
            "tool": {"name": "t", "version": "1"},
            "command": "cmd",
            "inputs": {"tree_digest": c.tree_digest(self.root), "paths": ["."]},
            "artifact_refs": ["specs"],
            "requirement_refs": [],
            "started_at": TS,
            "finished_at": TS,
            "result": result,
            "exit_code": 0,
            "output_digest": "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest(),
            "output_location": out,
        }
        if result == "blocked":
            run["blocked_reason"] = "tool missing"
        self.runs.append(run)
        rp = self.root / "specs" / "evidence" / "runs" / f"{evid}.yaml"
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(dump(run))
        return run

    def add_manifest(self, aggregate="pass", stage=None):
        stage = stage or self.status["current_stage"]
        checks = [{"check": r["check"], "status": r["result"], "evid_refs": [r["id"]]} for r in self.runs]
        self.manifest = {
            "id": f"MANIFEST-{stage.upper()}",
            "schema_version": 1,
            "record_type": "evidence-manifest",
            "stage": stage,
            "candidate_commit": None,
            "inputs_tree_digest": c.tree_digest(self.root),
            "consolidated_by": "agent-7",
            "created_at": TS,
            "coverage": {"description": "all", "artifacts": ["specs"]},
            "required_checks": checks,
            "evid_refs": [r["id"] for r in self.runs],
            "aggregate_result": aggregate,
            "gaps": [],
            "reviewer": {"role": "agent-2", "independent": False, "note": "same session"},
        }
        mp = self.root / "specs" / "evidence" / "manifests" / f"{stage}.yaml"
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(dump(self.manifest))

    def build(self):
        self.write_static()
        self.runs = []
        self.add_run()
        self.add_manifest()
        return self


def failures(root: Path, check: str | None = None):
    results = c.run_all(root)
    bad = [r for r in results if r["status"] == "FAIL"]
    if check:
        bad = [r for r in bad if r["check"] == check]
    return bad


@pytest.fixture
def tree(tmp_path):
    return Tree(tmp_path)


def test_minimal_tree_passes(tree):
    tree.build()
    assert failures(tree.root) == []


# ---- records validate against schemas ---------------------------------------
def test_record_schema_violation_fails(tree):
    tree.status["final_readiness"] = "GO"
    tree.build()
    assert failures(tree.root, "records")


def test_yaml_duplicate_key_anywhere_fails(tree):
    tree.extra_files["specs/data/schemas/fixtures/x.yaml"] = "a: 1\na: 2\n"
    tree.build()
    assert failures(tree.root, "records")


# ---- artifact registry ------------------------------------------------------
def test_unregistered_file_fails(tree):
    tree.extra_files["specs/stray.md"] = "# stray\n"
    tree.build()
    assert any("not covered" in d for r in failures(tree.root, "registry") for d in r["details"])


def test_registered_existing_artifact_missing_fails(tree):
    tree.entries.append(entry("specs/glossary.md"))
    tree.build()
    assert any("missing" in d for r in failures(tree.root, "registry") for d in r["details"])


def test_planned_entry_that_exists_fails(tree):
    tree.entries.append(entry("specs/later.md", created="phase-3", status="planned"))
    tree.extra_files["specs/later.md"] = "# early\n"
    tree.build()
    assert failures(tree.root, "registry")


def test_finalized_before_created_fails(tree):
    tree.entries[0]["finalized_in"] = "bootstrap"
    tree.entries[0]["created_in"] = "phase-1"
    tree.entries[0]["status"] = "planned"
    tree.build()
    assert failures(tree.root, "registry")


def test_owner_cannot_review_itself(tree):
    tree.entries[0]["reviewers"] = ["agent-2"]
    tree.build()
    assert failures(tree.root, "registry")


def test_stage_artifact_still_planned_fails(tree):
    tree.entries.append(entry("specs/glossary.md", status="planned"))
    tree.build()
    assert any("still planned" in d for r in failures(tree.root, "registry") for d in r["details"])


def test_draft_not_allowed_when_awaiting_checkpoint(tree):
    tree.status.update(current_stage="phase-0", stage_state="awaiting-checkpoint")
    tree.status["next_permitted_action"] = {"action": "human-checkpoint-decision", "stage": "phase-0",
                                            "description": "decide"}
    tree.build()
    assert any("draft" in d for r in failures(tree.root, "registry") for d in r["details"])


# ---- identifiers ------------------------------------------------------------
def test_reference_to_undefined_id_fails(tree):
    tree.oq_md += "\nSee RISK-001.\n"
    tree.build()
    assert any("RISK-001" in d for r in failures(tree.root, "ids") for d in r["details"])


def test_duplicate_definition_fails(tree):
    tree.oq_md += "\n### OQ-001: duplicate\n\n- Owner: agent-2\n"
    tree.build()
    assert any("defined 2" in d for r in failures(tree.root, "ids") for d in r["details"])


def test_under_padded_id_fails(tree):
    tree.oq_md += "\nSee OQ-01.\n"
    tree.build()
    assert any("padded" in d for r in failures(tree.root, "ids") for d in r["details"])


def test_id_outside_allocated_range_fails(tree):
    tree.oq_md += "\n### OQ-500: unallocated\n\n- Owner: agent-2\n"
    tree.build()
    assert any("allocated" in d for r in failures(tree.root, "ids") for d in r["details"])


def test_id_owner_must_match_range_owner(tree):
    tree.oq_md = tree.oq_md.replace("- Owner: agent-3", "- Owner: agent-4")
    tree.build()
    assert any("owner" in d for r in failures(tree.root, "ids") for d in r["details"])


def test_overlapping_ranges_fail(tree):
    tree.ids["ranges"].append({"prefix": "OQ", "start": 50, "end": 150, "owner": "agent-4", "purpose": "x"})
    tree.build()
    assert any("overlap" in d for r in failures(tree.root, "ids") for d in r["details"])


def test_reserved_id_may_be_referenced(tree):
    tree.build()
    assert failures(tree.root, "ids") == []


# ---- claims -----------------------------------------------------------------
def test_open_claim_needs_open_question(tree):
    tree.claims[1]["related_ids"] = []
    tree.build()
    assert failures(tree.root, "claims")


def test_given_claim_needs_human_source(tree):
    tree.claims[0]["sources"] = [{"kind": "derived", "ref": "x"}]
    tree.build()
    assert failures(tree.root, "claims")


def test_verified_doc_claim_needs_version_and_digest(tree):
    tree.claims[0].update(
        epistemic_state="VERIFIED",
        verified_at=TS,
        sources=[{"kind": "official-documentation", "ref": "https://docs.github.com/x"}],
    )
    tree.build()
    assert failures(tree.root, "claims")


def test_unresolved_blocking_claim_must_be_listed_as_blocker(tree):
    tree.status["blockers"] = []
    tree.build()
    assert failures(tree.root, "claims")


def test_claim_affected_artifact_must_be_registered(tree):
    tree.claims[0]["affected_artifacts"] = ["specs/nowhere.md"]
    tree.build()
    assert failures(tree.root, "claims")


# ---- evidence ---------------------------------------------------------------
def test_run_output_digest_mismatch_fails(tree):
    tree.build()
    (tree.root / "specs/evidence/outputs/EVID-001.txt").write_text("tampered\n")
    assert failures(tree.root, "evidence")


def test_run_filename_must_match_id(tree):
    tree.build()
    p = tree.root / "specs/evidence/runs/EVID-001.yaml"
    p.rename(p.with_name("EVID-009.yaml"))
    assert failures(tree.root, "evidence")


def test_manifest_reference_to_missing_run_fails(tree):
    tree.build()
    tree.manifest["evid_refs"].append("EVID-002")
    (tree.root / "specs/evidence/manifests/bootstrap.yaml").write_text(dump(tree.manifest))
    assert failures(tree.root, "evidence")


def test_manifest_aggregate_must_match_check_results(tree):
    tree.write_static()
    tree.add_run(result="fail")
    tree.add_manifest(aggregate="pass")
    assert failures(tree.root, "evidence")


def test_stale_manifest_fails_when_awaiting_checkpoint(tree):
    tree.status.update(current_stage="phase-0", stage_state="awaiting-checkpoint")
    tree.status["next_permitted_action"] = {"action": "human-checkpoint-decision", "stage": "phase-0",
                                            "description": "decide"}
    for e in tree.entries:
        if e["status"] == "draft":
            e["status"] = "candidate"
    tree.build()
    assert failures(tree.root) == []
    (tree.root / "specs/open-questions-and-assumptions.md").write_text(tree.oq_md + "\nchanged\n")
    assert any("stale" in d for r in failures(tree.root, "evidence") for d in r["details"])


def test_blocked_check_must_be_listed_as_gap(tree):
    tree.write_static()
    tree.add_run(result="blocked", check="mermaid")
    tree.add_manifest(aggregate="pass-with-gaps")
    assert failures(tree.root, "evidence")


# ---- program status gates ---------------------------------------------------
def test_execute_next_phase_without_approval_fails(tree):
    tree.status.update(current_stage="phase-0", stage_state="in-progress")
    tree.status["next_permitted_action"] = {"action": "execute-stage", "stage": "phase-1", "description": "skip"}
    tree.build()
    assert any("approval" in d for r in failures(tree.root, "gates") for d in r["details"])


def test_awaiting_checkpoint_must_wait_for_human(tree):
    tree.status.update(current_stage="phase-0", stage_state="awaiting-checkpoint")
    tree.status["next_permitted_action"] = {"action": "execute-stage", "stage": "phase-1", "description": "skip"}
    tree.build()
    assert failures(tree.root, "gates")


def test_phase0_needs_passing_bootstrap_manifest(tree):
    tree.write_static()
    tree.add_run(result="fail")
    tree.add_manifest(aggregate="fail")
    assert any("bootstrap" in d for r in failures(tree.root, "gates") for d in r["details"])


def test_spec_go_without_readiness_approval_fails(tree):
    tree.status["final_readiness"] = "SPEC-GO"
    tree.build()
    assert failures(tree.root, "gates")


def test_implementation_authorization_without_record_fails(tree):
    tree.status["implementation_authorization"] = {
        "authorized": True, "authorized_sha": SHA, "repositories": ["org/repo"],
        "record": "specs/approvals/implementation.yaml"}
    tree.build()
    assert failures(tree.root, "gates")


def test_cannot_jump_two_stages(tree):
    tree.status["next_permitted_action"] = {"action": "execute-stage", "stage": "phase-2", "description": "jump"}
    tree.build()
    assert failures(tree.root, "gates")


# ---- AGENTS.md, workflows, secrets -----------------------------------------
def test_agents_md_missing_section_fails(tree):
    tree.agents_md = tree.agents_md.replace(f"## {c.AGENTS_MD_HEADINGS[0]}", "## Something else")
    tree.build()
    assert failures(tree.root, "agents-md")


def test_workflow_registry_must_have_fourteen_documents(tree):
    tree.entries = [e for e in tree.entries if e["path"] != "specs/workflows/exception-management.md"]
    tree.build()
    assert failures(tree.root, "workflows")


def test_workflow_registry_rejects_wrong_names(tree):
    for e in tree.entries:
        if e["path"] == "specs/workflows/approval-workflow.md":
            e["workflow"]["name"] = "Approval"
    tree.build()
    assert failures(tree.root, "workflows")


def test_secret_pattern_fails(tree):
    tree.extra_files["specs/data/schemas/fixtures/leak.txt"] = "token ghp_" + "a" * 36 + "\n"
    tree.build()
    assert failures(tree.root, "secrets")


def test_permission_mapping_not_applicable_before_phase2(tree):
    tree.build()
    results = {r["check"]: r for r in c.run_all(tree.root)}
    assert results["permission-mapping"]["status"] == "N/A"


def test_run_all_reports_every_check(tree):
    tree.build()
    names = {r["check"] for r in c.run_all(tree.root)}
    assert set(c.CHECKS) == names


def test_entry_copy_isolated():
    # Guard: builder defaults must not leak between tests.
    a = entry("x")
    b = copy.deepcopy(a)
    b["owner"] = "agent-3"
    assert a["owner"] == "agent-2"


# ---- superseded checkpoint records -----------------------------------------
def _git_commit(root: Path) -> str:
    import subprocess
    run = lambda *a: subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True, text=True)
    run("init", "-q")
    run("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "x")
    return run("rev-parse", "HEAD").stdout.strip()


def _approval(candidate: str, supersedes=None) -> dict:
    return {
        "schema_version": 1, "record_type": "checkpoint-record", "stage": "phase-0", "gate": "checkpoint",
        "candidate_commit": candidate, "approver": {"identity": "owner", "role": "human-project-owner"},
        "decision": "APPROVED", "decided_at": TS, "approved_scope": ["all"], "conditions": [],
        "blocking_decisions": [], "approval_message": {"reference": "m", "timestamp": TS,
                                                       "digest": "sha256:" + "0" * 64, "excerpt": "ok"},
        "approval_lineage": [], "supersedes": supersedes, "recorded_by": "agent-2",
        "final_readiness_at_decision": "NO-GO",
    }


def test_approval_naming_unknown_commit_fails(tree):
    tree.build()
    _git_commit(tree.root)
    tree.extra_files["specs/approvals/phase-0.yaml"] = dump(_approval("1" * 40))
    tree.build()
    assert any("unknown commit" in d for r in failures(tree.root, "gates") for d in r["details"])


def test_superseded_approval_may_name_commit_absent_from_history(tree):
    tree.build()
    head = _git_commit(tree.root)
    tree.extra_files["specs/approvals/phase-0.yaml"] = dump(_approval("1" * 40))
    tree.extra_files["specs/approvals/phase-0-r1.yaml"] = dump(_approval(head, "specs/approvals/phase-0.yaml"))
    tree.build()
    assert not any("unknown commit" in d for r in failures(tree.root, "gates") for d in r["details"])


def test_superseding_approval_must_name_existing_record(tree):
    tree.build()
    head = _git_commit(tree.root)
    tree.extra_files["specs/approvals/phase-0-r1.yaml"] = dump(_approval(head, "specs/approvals/missing.yaml"))
    tree.build()
    assert any("supersedes" in d for r in failures(tree.root, "gates") for d in r["details"])
