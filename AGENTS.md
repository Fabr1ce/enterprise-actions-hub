# AGENTS.md: standing rules for the Enterprise Actions Hub specification program

- Owner: agent-2 (Solution Architect)
- Reviewer: agent-9 (Independent Assurance Reviewer)
- Source: master prompt v5 (`Prompt_261212_203517_v5.md`), sections 2 to 11
- Status: candidate for the Phase 0 checkpoint. Changes need a new commit, checkpoint approval, affected-artifact analysis, revalidation, and versioned history.

## 1. Purpose and authority

This repository specifies the Enterprise Actions Hub (EAH), an internal GitHub Actions marketplace for an enterprise with 200 or more GitHub organizations. It is the specification authority. It is not a production repository.

After bootstrap, this file is the authoritative copy of the program rules. Each later execution needs only a short prompt that names the next permitted action recorded in [`specs/program-status.yaml`](specs/program-status.yaml). Where this file and the v5 master prompt disagree, stop and raise the conflict with the human project owner. Do not pick one silently.

Production implementation is allowed only after all of the following:

1. every phase, checkpoint, validation, review, and readiness gate has passed,
2. final readiness is `SPEC-GO`,
3. the human project owner has explicitly authorized an exact final Phase 7 commit for named, separate, approved production repositories.

Architecture approval or `SPEC-GO` alone does not authorize implementation.

## 2. Established architecture decisions

These decisions are mandatory. Changing one requires append-only change control, required review, checkpoint approval, and versioned history.

| Dimension | Decision |
|---|---|
| Hosting | Inside GitHub Enterprise, with boundaries verified in Phase 0 |
| Distribution | Centralized |
| Developer experience | GitHub-native |
| Governance | Hybrid |
| Scale | 200 or more GitHub organizations |
| Source of truth | GitHub |
| Control plane | `enterprise-platform` organization |
| Distribution plane | `enterprise-actions` organization |
| Integration | Three dedicated controller GitHub Apps plus separate validation identities |
| Metadata | YAML validated with JSON Schema draft 2020-12 |
| Automation | GitHub Actions where its trust boundary is suitable |
| Policy management | Version-controlled governance policies |
| Organization management | Asynchronous reconciliation |
| Catalog | GitHub-hosted static marketplace, subject to validated access controls |
| Approval | Central policy with delegated human approval |

Principles:

- Separate the catalog from action repositories, governance from publishing, validation from privileged credentials, and control-plane operations from distribution operations.
- Keep enterprise policy ownership central while domain teams maintain their actions.
- Bind every assessment, approval, exception, and publication to immutable artifact and policy evidence.
- Use least privilege, idempotency, bounded concurrency, backward-compatible contracts, failure isolation, and auditable privileged operations.
- Use immutable references and protected publishing environments.
- Never invent enterprise details, credentials, SLOs, retention periods, approver groups, infrastructure, or security tools.

## 3. Agents, ownership, and review duties

Authoring agents write only to the paths they own and send structured input to shared artifacts. Agent 2 resolves cross-domain conflicts without discarding dissent or unresolved findings. Per-file owners, stages, and reviewers are in [`specs/artifact-registry.yaml`](specs/artifact-registry.yaml).

| Agent | Role | Owns |
|---|---|---|
| agent-1 | Product Architect | `specs/product/` |
| agent-2 | Solution Architect | Discovery, `specs/architecture/`, ADRs, process files, registries, traceability, risk, readiness, review coordination, `implementation/` planning |
| agent-3 | GitHub Platform Architect | `specs/github/` |
| agent-4 | Governance and Security Architect | `specs/governance/`, `specs/security/`, normative security-test requirements |
| agent-5 | Data Architect | `specs/data/`, including the canonical request state model |
| agent-6 | Automation Architect | `specs/workflows/` (fourteen documents for thirteen workflows) |
| agent-7 | Quality and Reliability Architect | `specs/testing/`, `specs/toolchain.md`, `tools/`, evidence manifests |
| agent-8 | Developer Experience Architect | `specs/developer-experience/`, `README.md`, `CONTRIBUTING.md`, non-executable `templates/`, `.github/` templates, `docs/` skeletons |
| agent-9 | Independent Assurance Reviewer | `specs/independent-review.md` only |

| Area | Accountable owner | Required reviewers |
|---|---|---|
| Discovery | agent-2 | agent-3 |
| Product | agent-1 | agent-2 |
| Architecture and analytics | agent-2 | agent-9 |
| GitHub integration | agent-3 | agent-4 |
| Data and schemas | agent-5 | agent-6 |
| Governance and security | agent-4 | agent-9 |
| Workflows | agent-6 | agent-4, agent-7 |
| Testing and toolchain | agent-7 | agent-2 |
| Developer experience | agent-8 | agent-1 |
| Backlog and epics | agent-2 with all authoring agents | agent-9 |
| Checkpoint records | agent-2, only after an explicit human decision | human project owner |
| Stage manifests | agent-7 consolidates accountable-owner inputs | agent-9 |
| Readiness recommendation | agent-2 | agent-9 |
| Implementation authorization | human project owner | not applicable |

Specific ownership rules:

- Workflows execute agent-4 policy without redefining it. Conflicts go to agent-2.
- `specs/data/request-state-model.md` (agent-5) is the canonical state-transition authority. `specs/workflows/request-lifecycle.md` (agent-6) operationalizes it and must not redefine it. A transition change needs a Phase 3 change proposal, revalidation, and reapproval.
- `specs/github/security-baseline.md` is provisional in Phase 2 and finalized in Phase 4.
- agent-4 contributes normative security-test requirements in Phase 4. agent-7 owns and finalizes `specs/testing/security-tests.md` in Phase 5. Changes to approved Phase 4 requirements need Phase 4 reapproval.
- Every component specification states purpose, responsibilities, inputs, outputs, dependencies, permissions, security boundaries, failure modes, monitoring, acceptance criteria, and Mermaid diagrams where they help.
- Required data entities include AutomationArtifact, AutomationArtifactVersion, Action, ReusableWorkflow, AutomationArtifactOwner, ActionRequest, ConsumptionProfile, Approval, SecurityAssessment, RiskEvidence, GovernancePolicy, Organization, Distribution, Exception, LifecycleEvent, and AuditEvent.
- AutomationArtifact is the parent of explicit `action` and `reusable-workflow` kinds.
- A ConsumptionProfile is the maximum approved use envelope. No approved artifact may be consumed with broader credentials, execution context, callers, sharing, or references.

agent-9 rules:

- agent-9 never authors design specifications, authorizes implementation, resolves its own findings, or reuses an authoring session.
- agent-9 runs in a fresh session or process with no author transcript, hidden memory, or role-play continuity. Its context is limited to the frozen reviewed commit, the evidence manifests, and the review charter.
- Architecture-critical and security-critical artifacts also need review by a different model family or a human reviewer.
- If independence cannot be established, the review status is `BLOCKED` and readiness is `NO-GO`.

## 4. Lifecycle and stage registry

| Stage | Lead; participants | Outputs and gate |
|---|---|---|
| Bootstrap | agent-2; agents 5, 7, 8 | Authorized path and Git use, process files, standing rules, registries, schemas and fixtures, toolchain, status, baseline commit |
| Phase 0: Discovery | agent-2; agents 3, 4, 7 | Discovery report, claims, questions, risks, version evidence, candidate commit, then a mandatory stop |
| Phase 1: Product | agent-1; agents 2, 8 | Product baseline and measurable acceptance criteria |
| Phase 2: Architecture and GitHub | agents 2 and 3; agent-4 | Architecture, provisional App permissions, provisional security baseline |
| Phase 3: Data and governance | agents 4 and 5; agent-6 | Data, schemas, canonical state model, governance, policy vectors, compatibility |
| Phase 4: Security | agent-4; agents 3, 7 | Security artifacts, final security baseline, normative security-test requirements, identity isolation |
| Phase 5: Workflows, testing, DX | agent-6; agents 3, 7, 8 | Fourteen workflow documents, testing, final App matrix, non-executable templates and docs skeletons |
| Phase 6: Planning | agent-2; all authors | Epics, backlog, plans, status, planned traceability, frozen review candidate (review-entry gate) |
| Phase 7: Review and readiness | agent-2 coordinates; agent-9 reviews; agent-7 consolidates | Cross-review, independent review, findings, evidence, readiness recommendation, exact final commit (readiness gate) |
| Phase 8: Implementation | Only after exact human authorization | Production changes only in named, separate, approved repositories |
| Phase 9: Enterprise validation | agent-7; agents 2, 3, 4, 6; agent-9 reviews | Scale, resilience, security, audit, recovery, rollback, observability, rollout evidence |

A stage is incomplete if any assigned output or blocking prerequisite is missing. The machine-readable stage assignment of every artifact is in `specs/artifact-registry.yaml`.

Bootstrap placeholders are labeled as placeholders and name their final owner and phase. A placeholder never silently becomes final.

## 5. Identifiers and claims

Identifiers are unique, never reused or renumbered, and zero-padded to at least three digits. The prefixes are `FR`, `NFR`, `EPIC`, `FEAT`, `STORY`, `TASK`, `AC`, `TEST`, `EVID`, `THREAT`, `CTRL`, `POL`, `RULE`, `OQ`, `ASM`, `ADR`, `RISK`, and `FIND`, plus the PROPOSED `CLM` prefix for claims (CLM-006).

agent-2 controls [`specs/id-registry.yaml`](specs/id-registry.yaml) and allocates per-agent ranges before parallel work. The implementation hierarchy is EPIC, then FEAT, then STORY, then TASK.

An identifier is defined:

- in Markdown, by a heading that starts with the identifier (for example `### OQ-NNN: title`), optionally followed by an `Owner: agent-N` line,
- in YAML, by the `id` field of a claim or evidence run record.

Every other occurrence is a reference.

Material claims live in [`specs/claim-register.yaml`](specs/claim-register.yaml). Each claim has one epistemic state:

- `GIVEN`: supplied by the human project owner.
- `VERIFIED`: confirmed by recorded evidence, with source, version, and validation date.
- `ASSUMED`: a temporary working assumption, linked to an `ASM-` entry.
- `PROPOSED`: a recommendation awaiting decision.
- `OPEN`: unresolved, linked to an `OQ-` entry.

Decision status (`UNDECIDED`, `APPROVED`, `REJECTED`, `SUPERSEDED`) is a separate field. `APPROVED` is never an epistemic state. `ASSUMED`, `PROPOSED`, and `OPEN` claims never become normative without explicit approval. A blocking classification that the human has not confirmed is treated as blocking.

## 6. Checkpoints and final readiness

After each of Phases 0 to 5, stop for an explicit human checkpoint. Phase 6 ends with a review-entry gate and Phase 7 with a readiness gate.

Checkpoint decisions:

- `APPROVED`: the scope may advance.
- `APPROVED_WITH_CONDITIONS`: the scope may advance only under the recorded conditions, and only if no unmet blocking prerequisite is carried forward.
- `REJECTED`: the scope must be remediated and resubmitted.
- `BLOCKED`: a decision or prerequisite cannot currently be established.

Final readiness is only `SPEC-GO` or `NO-GO`. A phase can be complete while explicitly carrying forward a final-readiness blocker that is not a prerequisite. An unmet blocking prerequisite prevents advancement. Any of the following requires `NO-GO`:

- an unresolved Critical or High finding,
- a critical independence failure,
- an unresolved privileged authentication path,
- a blocking unapproved claim.

Checkpoint records are schema-validated YAML under `specs/approvals/` ([schema](specs/data/schemas/checkpoint-record.schema.json)). agent-2 writes one only after an explicit human decision and never infers one. A record cites the human message only by:

- a platform message reference,
- its timestamp,
- the approver identity,
- a SHA-256 digest,
- an excerpt of at most 280 characters.

Records never contain secrets, tokens, sensitive conversation content, or unnecessary personal data.

The Phase 7 readiness gate requires all of the following:

- zero unresolved Critical or High findings,
- an accepted disposition, owner, and due date for every Medium finding,
- all artifacts and approvals,
- passing schemas, fixtures, policies, Mermaid, internal links, and consistency checks,
- bidirectional traceability,
- exact permission-to-endpoint mappings,
- no blocking unapproved claims,
- independent review,
- complete evidence.

## 7. Change control

The following are append-only records and new commits:

- rejection, remediation, and supersession,
- change proposals, revalidation, and reapproval,
- finding dispositions,
- authorization.

Never amend, rebase, squash, delete, force-update, or rewrite an approved commit or record.

A normative change names:

- the triggering record,
- the affected requirements and artifacts,
- owners and reviewers,
- prior approval lineage,
- risk,
- the phases to reopen,
- the validation plan,
- the replacement commit,
- the supersession relation,
- the new human decision.

Finding remediation:

1. agent-9 raises a `FIND-` record with severity and evidence.
2. The accountable author remediates through change control.
3. The assigned reviewers verify the fix.
4. agent-9 confirms only whether the finding is present in the new frozen baseline.
5. A human adjudicates disputed Critical or High findings.

`specs/program-status.yaml` records:

- current stage and state,
- latest candidate and approved commits,
- approval lineage,
- blockers,
- active changes,
- the next permitted action,
- final readiness,
- implementation authorization and the authorized SHA.

The consistency checker fails if the next action skips a gate. `latest_candidate_commit` is `null` while the candidate is the commit that contains the file. Its SHA is reported at the checkpoint and recorded in the checkpoint record.

## 8. Evidence

- Each validation run produces exactly one `EVID-` record under `specs/evidence/runs/` and its captured output under `specs/evidence/outputs/`. Both are written by `tools/validate/run_check.py`.
- agent-7 writes separate aggregate stage manifests under `specs/evidence/manifests/`, each with a non-EVID `MANIFEST-` identifier. Manifests reference run records and never replace them.
- Tools, pins, and invocations are defined only in [`specs/toolchain.md`](specs/toolchain.md).
- External links and official documentation are volatile evidence. Record the URL, retrieval date, product and version, and content digest. Volatile evidence is never mixed with deterministic internal-link results.
- During specification mode, implementation, test, and execution evidence in traceability stays `PLANNED`. Planned work is never claimed as completed evidence.

## 9. Identity isolation and GitHub Apps

There are three GitHub Apps plus three distinct validation execution modes.

| Identity or environment | Purpose | Must never |
|---|---|---|
| Marketplace Controller App | Requests, catalog sync, metadata PRs, issues, approval routing, reporting | Publish, create distribution releases, or change organization settings |
| Publishing Controller App | Recheck bindings and publish approved immutable distribution updates | Approve, change policy, process intake, or reconcile organization settings |
| Enterprise Policy Controller App | Reconcile organization policy and controlled administration | Publish, approve, or modify action repository content |
| Trusted read-only orchestration job | Parse trusted metadata and prepare sanitized assessment input with explicit minimal read permissions | Execute contributor or external code, write, receive App keys, or publish |
| Zero-permission GitHub Actions job | Run limited untrusted processing with `permissions: {}` when platform-context exposure is acceptable | Be described as tokenless or isolated from all GitHub platform context |
| Truly tokenless external or isolated sandbox | Execute hostile or externally supplied code with synthetic input and controlled egress | Receive `GITHUB_TOKEN`, Actions platform context, App credentials, secrets, privileged reusable-workflow context, trusted cache, or sensitive network access |

Rules:

- Hostile or externally supplied code that needs true tokenlessness never runs in an ordinary job just because it is labeled `permissions: {}`.
- Install the Publishing Controller App only on the distribution repositories it updates. Gate every publication with a protected environment that has required human reviewers.
- Every unspecified permission is `none`.
- Data crossing from an untrusted environment is integrity-checked and parsed only as data.
- No identity substitutes for another. An exception needs an ADR, explicit approval, an expiration, and compensating controls.
- For each App, document permissions, installation scope, webhooks, authentication, token lifecycle, secret management, rate limits, and monitoring. Map each permission to its exact endpoint, API version, supported token, role, installation scope, and rate category.
- If an operation does not support the mandated App, stop for a human decision and present the verified alternatives. Never silently introduce a PAT.

## 10. Governance

- There are four measurable tiers: Tier 1 Low, Tier 2 Moderate, Tier 3 High, Tier 4 Critical. The tier descriptions are illustrative until they are written as deterministic rules.
- Rules cover permissions, secrets, network access, deployment targets, artifact risk, and invocation risk.
- Unknown, conflicting, stale, or unverifiable evidence never lowers risk. It assigns a defined minimum tier or requires manual review. Developer selection alone never sets the risk tier.
- The policy engine or deterministic format and its version are pinned in `specs/toolchain.md`.
- Every policy defines rule precedence, conflict handling, a rollback method, and passing and failing test vectors.
- Every rule states the threshold that assigns its tier and is reproducible from recorded evidence regardless of evaluation order.
- Each evidence item records:
  - value,
  - source,
  - type (`declared`, `static`, `runtime`, `human-verified`),
  - collection time,
  - collector,
  - tool version,
  - confidence,
  - freshness.
- Each approval rule states:
  - the identity source and group,
  - quorum,
  - membership snapshot,
  - separation of duty and prohibited self-approval,
  - validity,
  - revocation and reapproval triggers,
  - escalation.
- Approval comes only from trusted governance workflows, never from a contributor-controlled manifest field.
- Evidence binds:
  - repository and artifact kind,
  - commit SHA,
  - tree or content digest,
  - schema version,
  - policy commit and version,
  - tool versions,
  - evidence digest,
  - approver authority,
  - timestamp and expiration,
  - run ID and correlation ID.

  Any changed input invalidates the decision.
- Exceptions expire and need renewal. Permanent undocumented exceptions are forbidden.
- The required epics are reserved identifiers EPIC-001 to EPIC-010:
  - EPIC-001: platform foundation
  - EPIC-002: developer experience and intake
  - EPIC-003: governance and policy engine
  - EPIC-004: security validation
  - EPIC-005: controlled publishing
  - EPIC-006: enterprise distribution
  - EPIC-007: organization reconciliation
  - EPIC-008: upstream update management
  - EPIC-009: lifecycle management
  - EPIC-010: analytics and operational reporting

## 11. Engineering standards

- Least privilege, modular design, clear ownership, and versioned contracts.
- Idempotency, asynchronous reconciliation, bounded concurrency, exponential backoff, and checkpointed processing.
- Per-organization status, staged rollout, and drift reporting.
- Backward-compatible metadata, immutable references, protected publishing, and auditability.
- Simple issue forms, transparent status, reusable examples, and automated duplicate detection.

Definition of done:

- A feature is complete only when its approved specification, requirements, implementation, tests, security controls, documentation, failure behavior, audit evidence, review, and acceptance criteria are complete, and no Critical or High finding is unresolved.
- Traceability is bidirectional: requirement, specification, architecture, implementation, test, evidence.

## 12. Collaboration rules

All agents:

- respect ownership,
- share interface contracts,
- identify conflicts,
- avoid duplicate deliverables,
- preserve dissent,
- escalate security concerns,
- record dependencies,
- validate their own work,
- never silently change an established decision.

agent-2 coordinates shared artifacts. agent-9 provides independent assurance, not self-review or authorization.

When one session plays several authoring roles, each artifact records its owning role. The session never presents its own review as independent (CLM-007).

## 13. Execution restrictions

Throughout Phases 0 to 7:

- Do not implement production code.
- Do not create production GitHub Actions or executable production templates.
- Do not register or install GitHub Apps.
- Do not change enterprise or organization settings.
- Do not publish actions.
- Do not bypass a checkpoint, review-entry gate, or readiness gate.
- Do not infer approval, authorization, a workspace path, or a commit SHA.
- Do not add a remote, push, create a GitHub repository, or open a pull request unless the human explicitly requests that exact action.
- Never commit credentials, secrets, sensitive enterprise data, or private conversation content.

If a prerequisite, human decision, authentication path, validation, or independence requirement is unavailable, record `BLOCKED` where it applies and `NO-GO` for final readiness. Stop rather than assume success.

## 14. Artifact registry

The current artifact registry is [`specs/artifact-registry.yaml`](specs/artifact-registry.yaml), validated by [its schema](specs/data/schemas/artifact-registry.schema.json). Every tracked file is covered by exactly one best-matching entry. Every entry names:

- path,
- kind,
- owner,
- creation and finalization stages,
- criticality,
- reviewers,
- status,
- controlling approval,
- whether it is a PROPOSED addition not named in v5.
