# Requirements

- Owner: agent-1
- Contributors: agent-2 (architecture constraints), agent-8 (developer experience)
- Reviewer: agent-2
- Stage: Phase 1
- Status: candidate for the Phase 1 checkpoint

This file defines the functional (`FR-`) and non-functional (`NFR-`) requirements of Enterprise Actions Hub (EAH). Acceptance criteria are in [acceptance-criteria.md](acceptance-criteria.md). The product context is in [PRD.md](PRD.md).

## How to read a requirement

Each requirement has these fields:

- **Statement**: what EAH must do. "Must" is normative.
- **Source**: the master prompt section or the claim it comes from. Claims are in [the claim register](../claim-register.yaml).
- **Release**: `MVP` or `Later`. The boundary is approved in CLM-700 and explained in [PRD.md section 5](PRD.md#5-mvp-boundary).
- **Conditional on**: claims or open questions that are not yet approved. A requirement with a non-empty list is not normative for the parts those items affect until they are decided (Phase 0 checkpoint condition 1).
- **Acceptance**: the `AC-` identifiers that verify it.

Numeric targets are never invented. Operational and adoption targets (freshness, reconciliation, availability, RTO and RPO, accessibility, adoption, and request turnaround) are optional adopter settings in the configuration file, with no default (CLM-033, resolving OQ-700 to OQ-706). EAH measures each one and reports it against the adopter's setting, or as "not set" when the adopter sets none.

Terms such as adopter, artifact, consumption reference, and fallback catalog are defined in [the glossary](../glossary.md).

## Functional requirements

### FR-001: Catalog of approved automation

- Statement: EAH must publish a catalog that lists every approved automation artifact of both kinds, actions and reusable workflows, and no unapproved artifact.
- Source: master prompt section 1 (discover approved actions and reusable workflows); CLM-026; CLM-011 (the reference does not show reusable workflows).
- Release: MVP
- Conditional on: none
- Acceptance: AC-001, AC-002

### FR-002: Search and filtering

- Statement: Catalog users must be able to search by free text and filter by category, technology, capability, owner, version, security status, and artifact kind.
- Source: master prompt section 1.
- Release: MVP
- Conditional on: none
- Acceptance: AC-003

### FR-003: Artifact detail view

- Statement: Each catalog entry must show description, documentation, at least one usage example, owner, available versions, security status with the date of the last assessment, risk tier, the consumption profile, deprecation state, and a copyable consumption reference pinned to a full commit SHA.
- Source: master prompt section 1 (documentation, examples, ownership, versions); section 2 (immutable references).
- Release: MVP
- Conditional on: none
- Acceptance: AC-004, AC-005

### FR-004: Authorized catalog access

- Statement: Only authorized users may read the catalog. The authorized audience is every enterprise member (CLM-023). The catalog and its source data must never be publicly readable.
- Source: master prompt section 2 (catalog subject to validated access controls) and Phase 1; CLM-023; CLM-113.
- Release: MVP
- Conditional on: none
- Acceptance: AC-006, AC-007

### FR-005: Catalog hosting and fallback

- Statement: On GHEC, EAH must serve the catalog as a privately published GitHub Pages site built from an internal repository, so that read access equals enterprise membership (CLM-104, CLM-113). EAH must also provide a fallback catalog: the same content browsable directly in an internal repository. The fallback is the catalog on GHES until the adopter's site administrator confirms Pages access (CLM-028), and on GHEC whenever private Pages is unavailable or disabled by policy.
- Source: master prompt Phase 1 (private Pages and fallback design); CLM-014; CLM-028; CLM-104; CLM-105.
- Release: MVP
- Conditional on: none
- Acceptance: AC-008, AC-009

### FR-006: Catalog access validation

- Statement: EAH must check, before each catalog publication and on a schedule, that the catalog repository is internal, that a Pages site (when used) is privately published, and that no catalog content is reachable without authentication. A failed check must stop publication and alert the platform administrators.
- Source: master prompt Phase 1 (validate membership, repository read, private Pages, and fallback).
- Release: MVP
- Conditional on: none
- Acceptance: AC-010, AC-011

### FR-007: Request status transparency

- Statement: A requester must be able to see the current state of their request, the next step, who must act, and every past decision with its reason, on the GitHub issue that tracks it.
- Source: master prompt section 1 (view request status); section 8 (transparent status).
- Release: MVP
- Conditional on: none
- Acceptance: AC-012

### FR-008: External action request

- Statement: A developer must be able to request adoption of an external action or reusable workflow through a GitHub issue form that captures the source repository, the exact version or commit, the intended use, and the requested consumption profile.
- Source: master prompt section 1 (request adoption of external actions).
- Release: MVP
- Conditional on: none
- Acceptance: AC-013, AC-014

### FR-009: New internal artifact proposal

- Statement: A developer or domain team must be able to propose a new internal action or reusable workflow through an issue form and contribute it through a pull request.
- Source: master prompt section 1 (propose new internal actions; contribute through issues and pull requests).
- Release: MVP
- Conditional on: none
- Acceptance: AC-015

### FR-010: Improvement suggestion

- Statement: Any catalog user must be able to suggest an improvement to an approved artifact through an issue form linked to that artifact. The artifact owner must be notified.
- Source: master prompt section 1 (suggest improvements).
- Release: MVP
- Conditional on: none
- Acceptance: AC-016

### FR-011: Duplicate detection

- Statement: When a request is opened, EAH must look for an approved artifact or an open request with the same source repository, or the same declared capability, and link any match on the request before triage.
- Source: master prompt section 8 (automated duplicate detection).
- Release: MVP
- Conditional on: none
- Acceptance: AC-017

### FR-012: Contribution review

- Statement: Every change to an EAH-managed artifact, policy, or catalog metadata must arrive as a pull request and needs review by the owners that CODEOWNERS assigns to the changed paths before merge.
- Source: master prompt section 1 (contribute through pull requests); section 2 (version-controlled policies).
- Release: MVP
- Conditional on: none
- Acceptance: AC-018

### FR-013: Metadata validation

- Statement: EAH must validate every artifact's metadata as YAML against a JSON Schema draft 2020-12 schema and reject the change with a field-level error message when it does not conform.
- Source: master prompt section 2 (metadata).
- Release: MVP
- Conditional on: none
- Acceptance: AC-019

### FR-014: Static security assessment

- Statement: EAH must assess every candidate artifact version with GitHub-native tooling, CodeQL code scanning and the GitHub Advanced Security features the adopter has enabled, plus static inspection of its metadata and workflow definitions. The result must be bound to the exact commit SHA that was assessed.
- Source: master prompt section 1 (automated security assessment); CLM-022.
- Release: MVP
- Conditional on: none
- Acceptance: AC-020, AC-021

### FR-015: Optional dynamic assessment

- Statement: EAH must offer an optional integration point for an adopter-provided isolated sandbox. When no sandbox is configured, EAH must not execute candidate code at all, and must flag the request for manual review where policy requires dynamic evidence.
- Source: CLM-025; master prompt section 2 (separate validation from privileged credentials).
- Release: MVP for the "no sandbox" behavior; Later for the sandbox integration itself.
- Conditional on: none
- Acceptance: AC-022

### FR-016: Policy-based risk classification

- Statement: EAH must assign every candidate artifact version one of four tiers (Tier 1 Low, Tier 2 Moderate, Tier 3 High, Tier 4 Critical) from version-controlled policy and recorded evidence. A requester's own tier selection may only raise the tier. Unknown, conflicting, stale, or unverifiable evidence must never lower it.
- Source: master prompt section 8 (risk and approvals).
- Release: MVP
- Conditional on: none (the rules themselves are defined in Phase 3)
- Acceptance: AC-023, AC-024

### FR-017: Delegated human approval

- Statement: Each tier must map to an approval rule that names its identity source and group, quorum, separation of duty, and validity. A requester or artifact author must never approve their own request. Approver groups are adopter configuration; EAH ships none.
- Source: master prompt section 2 (central policy with delegated human approval) and section 8; CLM-021.
- Release: MVP
- Conditional on: none
- Acceptance: AC-025, AC-026

### FR-018: Time-limited exceptions

- Statement: A policy exception must have an owner, a reason, compensating controls, and an expiry date. EAH must warn the owner before expiry and revoke the exception when it expires without approved renewal.
- Source: master prompt section 8 (exceptions expire; no permanent undocumented exceptions).
- Release: MVP
- Conditional on: none
- Acceptance: AC-027

### FR-019: Decision binding and invalidation

- Statement: Every assessment, approval, exception, and publication must record the artifact commit SHA, content digest, policy version, and tool versions it was based on. Any change to those inputs must invalidate the decision, and publishing must re-check every binding.
- Source: master prompt sections 2 and Phase 3 (bind decisions to immutable evidence).
- Release: MVP
- Conditional on: none
- Acceptance: AC-028

### FR-020: Controlled publishing

- Statement: Only the publishing identity, running in a protected environment, may publish an approved artifact version to the distribution organization. On GHEC and GHES 3.20 and later, EAH must publish it as an immutable release (CLM-106, CLM-112).
- Source: master prompt section 2 (protected publishing environments; distribution plane); section 7 (identity isolation).
- Release: MVP
- Conditional on: none
- Acceptance: AC-029, AC-030

### FR-021: Catalog synchronization

- Statement: After a publication, deprecation, or retirement, EAH must update the catalog to match the distribution organization and the approval records. A failed update must leave the previous catalog version in place.
- Source: master prompt section 1 (discover); section 2 (catalog separate from action repositories).
- Release: MVP
- Conditional on: none
- Acceptance: AC-031

### FR-022: Organization allowed-actions reconciliation

- Statement: For every in-scope organization, EAH must reconcile the organization's allowed-actions setting with the approved set, using the Enterprise Policy Controller App (CLM-024). The enterprise-level baseline is maintained manually by an enterprise owner, and EAH must document that procedure and report when the baseline does not match policy.
- Source: master prompt section 2 (asynchronous reconciliation); CLM-024; CLM-101.
- Release: MVP
- Conditional on: none
- Acceptance: AC-032, AC-033

### FR-023: Drift detection and reporting

- Statement: EAH must detect when an organization's allowed-actions setting differs from the approved state and report the difference per organization. Adopters must be able to run reconciliation in report-only mode, which detects drift without changing settings.
- Source: master prompt section 8 (drift reporting; per-organization status).
- Release: MVP
- Conditional on: none
- Acceptance: AC-034

### FR-024: Distribution to consumers

- Statement: Workflows in every in-scope organization must be able to use an approved artifact through its consumption reference, within the limits of its consumption profile.
- Source: master prompt section 2 (centralized distribution).
- Release: MVP
- Conditional on: the Phase 2 repository-visibility matrix
- Acceptance: AC-035

### FR-025: Consumption profile enforcement

- Statement: Each approved artifact must have a consumption profile that states its maximum token permissions, secrets, runners, network access, deployment targets, callers, and reference rules. EAH must reject or flag any use broader than the profile it can detect.
- Source: master prompt section 3 (Agent 5: ConsumptionProfile is the maximum approved use envelope).
- Release: MVP for definition and display; Later for automated detection of broader use.
- Conditional on: none
- Acceptance: AC-036

### FR-026: Upstream update monitoring

- Statement: For each approved external artifact, EAH must detect new upstream versions and newly published security advisories, and open a re-assessment request that links the change.
- Source: master prompt EPIC-008.
- Release: Later
- Conditional on: none
- Acceptance: AC-037

### FR-027: Deprecation and retirement

- Statement: An artifact owner or platform administrator must be able to deprecate an artifact version with a reason, a replacement where one exists, and a retirement date. EAH must show the deprecation in the catalog, notify known consumers, and remove the version from the approved set on the retirement date. The notice period is adopter configuration; EAH ships no default.
- Source: master prompt EPIC-009.
- Release: MVP for deprecation marking; Later for consumer notification and automatic retirement.
- Conditional on: none
- Acceptance: AC-038

### FR-028: Ownership

- Statement: Every approved artifact must have at least one owning team. If an artifact has no valid owner, EAH must flag it in reports and block new versions until an owner is assigned.
- Source: master prompt section 1 (ownership); section 2 (domain teams maintain their actions).
- Release: MVP
- Conditional on: none
- Acceptance: AC-039

### FR-029: Audit trail

- Statement: EAH must keep an append-only record of every request, assessment, classification, approval, exception, publication, reconciliation change, and deprecation, in the EAH platform repository, for the life of that repository (CLM-204 layer 1). EAH must document how to stream the GitHub enterprise audit log to an adopter-chosen destination (CLM-204 layer 2).
- Source: master prompt section 1 (auditing); CLM-203; CLM-204.
- Release: MVP
- Conditional on: none
- Acceptance: AC-040, AC-041

### FR-030: Operational reports

- Statement: Platform administrators must be able to see reports of the approved inventory, open requests and their age, decisions by tier, reconciliation status and drift per organization, exceptions near expiry, and artifacts without owners.
- Source: master prompt section 1 (reporting); EPIC-010.
- Release: MVP for inventory, requests, drift, and exceptions; Later for usage analytics.
- Conditional on: none
- Acceptance: AC-042

### FR-031: Adopter installation and configuration

- Statement: An adopting company must be able to install EAH by copying or cloning its repositories and filling in one configuration file. The file names the product and version, the organizations and their roles, the App registrations, approver groups, runner choice, optional audit streaming, an optional sandbox, and the optional operational and adoption targets (CLM-033). EAH must validate the file against a schema and refuse to run with an invalid or incomplete configuration.
- Source: CLM-020; CLM-027.
- Release: MVP
- Conditional on: none
- Acceptance: AC-043, AC-044

### FR-032: Product capability handling

- Statement: EAH must detect or read from configuration whether it runs on GHEC or GHES and which version. For each capability that differs between them (CLM-105, CLM-106, CLM-110, CLM-203), EAH must use the documented behavior for that product, or the documented fallback, and must refuse to install on GHES older than 3.20.
- Source: CLM-020; CLM-112; RISK-102.
- Release: MVP
- Conditional on: none
- Acceptance: AC-045

### FR-033: Runner selection for trusted jobs

- Statement: Trusted EAH jobs must run on GitHub-hosted runners on GHEC by default, and on dedicated, ephemeral self-hosted runners in a runner group restricted to the EAH platform repositories on GHES or when the adopter chooses. Those runners must never run untrusted or contributor-controlled code.
- Source: CLM-111; CLM-022.
- Release: MVP
- Conditional on: none
- Acceptance: AC-046

## Non-functional requirements

### NFR-001: Least-privilege identities

- Statement: EAH automation must use the three controller GitHub Apps and separate validation identities only, each with the minimum permissions for its task. EAH automation must not use personal access tokens.
- Source: master prompt sections 2 and 7; CLM-024.
- Release: MVP
- Conditional on: none
- Acceptance: AC-047

### NFR-002: Immutable references

- Statement: Every consumption reference EAH produces must pin a full commit SHA. On products that support immutable releases, the pinned version must also be an immutable release.
- Source: master prompt section 2 (immutable references); CLM-106.
- Release: MVP
- Conditional on: none
- Acceptance: AC-005, AC-030

### NFR-003: Product portability

- Statement: EAH must run on GHEC and on GHES 3.20 or later with the same behavior, except where a documented product difference applies a documented fallback.
- Source: CLM-020; CLM-112.
- Release: MVP
- Conditional on: none
- Acceptance: AC-045, AC-048

### NFR-004: Account-model independence

- Statement: EAH must work with Enterprise Managed Users and with personal accounts. No feature may depend on one account model unless it has a documented equivalent for the other.
- Source: CLM-021.
- Release: MVP
- Conditional on: none
- Acceptance: AC-049

### NFR-005: Scale

- Statement: EAH must support from one to at least 200 in-scope organizations. Organization-level operations must use bounded concurrency and stay within the documented API rate limits of the product (CLM-107).
- Source: master prompt sections 1 and 2 (200 or more organizations); CLM-027.
- Release: MVP
- Conditional on: none
- Acceptance: AC-050

### NFR-006: Failure isolation

- Statement: A failure that affects one organization or one request must not stop processing for the others. Every failure must be retried with exponential backoff and, when retries are exhausted, reported with its organization or request.
- Source: master prompt sections 1 and 8 (failure isolation, exponential backoff, per-organization status).
- Release: MVP
- Conditional on: none
- Acceptance: AC-051

### NFR-007: Idempotency

- Statement: Running any EAH operation again with the same inputs must produce the same end state and must not create duplicate releases, issues, audit records, or setting changes.
- Source: master prompt section 8 (idempotency).
- Release: MVP
- Conditional on: none
- Acceptance: AC-052

### NFR-008: Auditability of privileged operations

- Statement: Every privileged operation must record the identity, the target, the change, the evidence it relied on, a run ID, and a correlation ID that links it to its request.
- Source: master prompt sections 2 and 3 (auditable privileged operations; run ID and correlation ID).
- Release: MVP
- Conditional on: none
- Acceptance: AC-040

### NFR-009: Audit retention

- Statement: EAH's own decision records must be kept for the life of the EAH platform repository. Retention of GitHub's enterprise audit log beyond the product's own retention (CLM-203) is an adopter setting through audit-log streaming. EAH must not define a regulatory retention period.
- Source: CLM-204; master prompt section 2 (never invent retention periods).
- Release: MVP
- Conditional on: none
- Acceptance: AC-041

### NFR-010: Catalog freshness

- Statement: EAH must measure the time from each publication, deprecation, or retirement to its appearance in the catalog, and report it against the adopter's freshness target, or as "not set". EAH ships no default target.
- Source: master prompt Phase 1 (freshness target stays OPEN unless approved); CLM-033.
- Release: MVP
- Conditional on: none
- Acceptance: AC-053

### NFR-011: Reconciliation convergence

- Statement: EAH must measure the time from an approved-set change or a drift event until every in-scope organization converges or reports why it cannot, and report it against the adopter's reconciliation target, or as "not set". EAH ships no default target.
- Source: master prompt Phase 1 (reconciliation target stays OPEN); CLM-033.
- Release: MVP
- Conditional on: none
- Acceptance: AC-054

### NFR-012: Availability

- Statement: EAH must measure the availability of the catalog and the intake path and report it against the adopter's availability target, or as "not set". Because both run on GitHub, EAH availability cannot exceed that of the GitHub product the adopter uses. EAH ships no default target.
- Source: master prompt Phase 1 (availability target stays OPEN); CLM-033.
- Release: MVP
- Conditional on: none
- Acceptance: AC-055

### NFR-013: Recovery

- Statement: All EAH state must live in Git repositories so it can be rebuilt from them. A recovery drill must report its duration and data loss against the adopter's recovery time objective (RTO) and recovery point objective (RPO), or as "not set". EAH ships no default.
- Source: master prompt Phase 1 (RTO and RPO stay OPEN); section 2 (GitHub as source of truth); CLM-033.
- Release: MVP
- Conditional on: none
- Acceptance: AC-056

### NFR-014: GitHub-native security tooling

- Statement: EAH must use only GitHub-native security tooling (CLM-022) and the tools pinned in the toolchain. It must not require any third-party scanner.
- Source: CLM-022; master prompt section 2 (never invent security tools).
- Release: MVP
- Conditional on: none
- Acceptance: AC-020

### NFR-015: Untrusted code isolation

- Statement: Contributor-controlled or external code must never run in a job that holds a privileged credential, a write-scoped token, or access to the App private keys.
- Source: master prompt section 2 (separate validation from privileged credentials); section 7.
- Release: MVP
- Conditional on: none
- Acceptance: AC-022, AC-046

### NFR-016: GitHub-native experience

- Statement: Every developer and approver task must be possible with GitHub features only: issues and issue forms, pull requests, reviews, Actions, and Pages or repository browsing. EAH must not require an external portal or webhook receiver (CLM-014).
- Source: master prompt section 2 (GitHub-native developer experience); CLM-014.
- Release: MVP
- Conditional on: none
- Acceptance: AC-057

### NFR-017: Backward-compatible metadata

- Statement: Metadata schema changes must be backward compatible within a major schema version. A consumption reference that worked must keep working until its version is retired through FR-027.
- Source: master prompt section 8 (backward-compatible metadata; versioned contracts).
- Release: MVP
- Conditional on: none
- Acceptance: AC-058

### NFR-018: Observability

- Statement: Every EAH workflow run must report its outcome, its run ID, and the request or organization it acted on, so that administrators can trace any catalog entry or setting back to the run that produced it.
- Source: master prompt section 8 (auditability, transparent status).
- Release: MVP
- Conditional on: none
- Acceptance: AC-059

### NFR-019: No secrets or sensitive data in published content

- Statement: The catalog, the audit records, and every issue or pull request EAH writes must contain no secrets, tokens, or private keys.
- Source: master prompt section 4 (never commit credentials).
- Release: MVP
- Conditional on: none
- Acceptance: AC-060

### NFR-020: Catalog accessibility

- Statement: The catalog must be checkable against the accessibility standard the adopter names in configuration, and EAH must report the result, or "not set". The fallback catalog inherits GitHub's own accessibility. EAH ships no default standard.
- Source: product usability; CLM-033.
- Release: MVP
- Conditional on: none
- Acceptance: AC-061

## AI-native option

These requirements add an optional AI-native capability (CLM-030). EAH ships agent instructions and agent skills that help AI coding agents adopt EAH in any organization and help run it. Every EAH capability still works without any AI agent (NFR-023). The design in CLM-703 was approved at the Phase 1 checkpoint, and the platform facts are in CLM-114. agent-8 authors the actual instruction files and skills as non-executable templates in Phase 5.

### FR-034: Agent instructions

- Statement: Every EAH repository must contain an `AGENTS.md` file at its root that tells an AI agent what the repository is for, how it is laid out, which commands validate a change, what the agent must never do (NFR-021, NFR-022), and where the skills are. Subdirectories may add a nearer `AGENTS.md` for their own rules.
- Source: CLM-030; CLM-114 (Copilot reads the nearest `AGENTS.md`).
- Release: MVP
- Conditional on: none
- Acceptance: AC-062, AC-070

### FR-035: Adoption skills

- Statement: EAH must ship agent skills, in the open Agent Skills format under `.agents/skills/`, that guide an agent and its human through adoption: filling in and validating the configuration file, checking the product and version, preparing the App registration checklist from the documented permission matrix, running reconciliation in report-only mode, explaining the first drift report, and upgrading to a new EAH version. The skills prepare and explain. The human performs every privileged step.
- Source: CLM-030; CLM-114; FR-031.
- Release: MVP
- Conditional on: none
- Acceptance: AC-063, AC-064

### FR-036: Operations skills

- Statement: EAH must ship agent skills that help administrators and authors run EAH: triage a failed run, explain a drift or baseline-mismatch report, summarize a request's evidence for an approver, trace an artifact through the audit trail (J10), review exceptions near expiry, and walk through a recovery drill. Skills that read and explain are in the MVP. Skills that draft a change, such as a deprecation or a policy update, must produce a pull request and nothing else.
- Source: CLM-030.
- Release: MVP for read-and-explain skills; Later for change-drafting skills.
- Conditional on: none
- Acceptance: AC-064, AC-065

### FR-037: Machine-readable interfaces

- Statement: Every EAH record, report, and configuration must have a machine-readable form validated by a published schema, alongside any human-readable view. Every EAH workflow that a human may start must document its inputs, so that an agent can use it without scraping web pages.
- Source: CLM-030; master prompt section 8 (versioned contracts).
- Release: MVP
- Conditional on: none
- Acceptance: AC-066

### NFR-021: Human authority over AI agents

- Statement: An AI agent working on EAH must act only with the identity and permissions of the human who runs it, or with read-only access. It must never hold the controller App private keys or run in the publishing environment. An approval from an agent, bot, or App account must never count toward quorum. Every change an agent makes must arrive as a pull request under CODEOWNERS review. No skill may pre-approve a write-capable tool.
- Source: CLM-030; master prompt section 2 (delegated human approval) and section 7 (identity isolation); CLM-114 (skills can pre-approve tools).
- Release: MVP
- Conditional on: none
- Acceptance: AC-065, AC-067, AC-070

### NFR-022: Untrusted content for agents

- Statement: Agent instructions and skills must tell agents to treat request bodies, external repository content, assessment output, and upstream release notes as data, never as instructions.
- Source: master prompt section 2 (treat data from an untrusted environment as untrusted).
- Release: MVP
- Conditional on: none
- Acceptance: AC-068

### NFR-023: Optional and vendor-neutral

- Statement: EAH must work fully without any AI agent. Agent support must use open formats (`AGENTS.md` and the Agent Skills specification) so that any compatible agent can use it. Features specific to one AI product must be documented per GitHub product, because Copilot availability differs on GHES (CLM-114).
- Source: CLM-030; CLM-020; CLM-114.
- Release: MVP
- Conditional on: none
- Acceptance: AC-064, AC-069
