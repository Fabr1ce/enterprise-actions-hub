# Open questions and assumptions

- Owner: agent-2 (consolidates OQ- and ASM- entries from every agent)
- Reviewer: agent-9
- Stage: created at bootstrap, extended in Phase 0, extended every stage

Each entry states owner, the question or assumption, why it matters, a proposed blocking classification with its rationale, and what would resolve it. The human project owner confirms or changes each blocking classification at a checkpoint. Until then, every proposed-blocking item is treated as blocking.

## Open questions

### OQ-001: GitHub product and version

- Owner: agent-2
- Question: Does the enterprise use GitHub Enterprise Cloud or GitHub Enterprise Server? If Server, which version?
- Why it matters: Private Pages exist only on GHEC. Immutable releases are documented only for GHES 3.20 and later. GHES rate limits are set by the instance administrator. Under v5, every platform design stays conditional and final readiness is `NO-GO` while this is unknown (CLM-015).
- Proposed blocking: yes. Phase 2 platform design cannot become normative without it.
- Resolution: the human project owner supplies the product and version, which become `GIVEN`.

### OQ-002: Organization inventory and ownership

- Owner: agent-2
- Question: Which organizations are in scope? Do `enterprise-platform` and `enterprise-actions` exist? Who owns the three GitHub App registrations?
- Why it matters: Reconciliation scope, installation strategy, and per-organization failure isolation (CLM-016).
- Proposed blocking: yes, for Phase 2.
- Resolution: an inventory (count and names, or an agreed source of truth) and an ownership decision.

### OQ-003: Identity provider and account model

- Owner: agent-2
- Question: Which identity provider is used, how are SSO and SCIM configured, and does the enterprise use Enterprise Managed Users?
- Why it matters: Catalog access, because Pages are always private with EMU. Also the approver identity source and membership snapshots for approval rules (CLM-017).
- Proposed blocking: yes, for Phase 1 access requirements and Phase 3 approval rules.
- Resolution: a statement from the human project owner or an identity team.

### OQ-004: Security tooling and runner standards

- Owner: agent-2
- Question: Which security tools are in use, such as code scanning, secret scanning, dependency review, or third-party scanners? Are self-hosted runners mandated or forbidden?
- Why it matters: Assessment design and runner placement (CLM-018). v5 forbids inventing tools.
- Proposed blocking: yes, for Phase 4.
- Resolution: a tooling and runner inventory.

### OQ-005: Intended catalog users and read access

- Owner: agent-2
- Question: Who must see the catalog: every enterprise member, specific organizations, outside collaborators? Can all of them get read access to the catalog source repository?
- Why it matters: A private Pages site on GHEC is readable only by people with read access to its repository (CLM-104). v5 requires catalog access to be validated and a fallback defined (CLM-019).
- Proposed blocking: yes, for Phase 1.
- Resolution: an audience definition and confirmation that membership or visibility gives them read access, or approval of the fallback in CLM-014.

### OQ-006: Inspect the reference repository's external collector?

- Owner: agent-2
- Question: May discovery inspect `devops-actions/load-available-actions` at commit `d52c1eddcfbb3a1971dcdbf9eb7dff7dde22cab2`, which the reference repository delegates collection to, so that H2 can be finished?
- Why it matters: The approved sources exclude it (CLM-005), so whether the active collector also finds nested `action.yml` files or `action.yaml` is unknown (CLM-010).
- Proposed blocking: no. The replace proposal (CLM-013) does not depend on the answer.
- Resolution: approve or decline the extra source.

### OQ-100: Authentication path for the enterprise allowed-actions policy

- Owner: agent-3
- Question: The documentation shows that a GitHub App cannot call the enterprise-scope allowed-actions endpoints (CLM-101). Which path should EAH use: A (organization-level App reconciliation), B (manual enterprise administration), C (an approved service-identity exception), or D (a manual enterprise baseline plus organization-level App reconciliation)? See discovery report section 3.2.
- Why it matters: An unresolved privileged authentication path requires `NO-GO`. The Phase 2 App architecture depends on the answer (CLM-102).
- Proposed blocking: yes. This is the human architecture decision v5 requires.
- Resolution: a human decision, recorded in an ADR in Phase 2.

### OQ-101: GHES Pages access controls

- Owner: agent-3
- Question: If the product is GHES, which instance settings control Pages access, and do they meet the catalog access model?
- Why it matters: The GHES 3.23 docs describe no per-site visibility control (CLM-105).
- Proposed blocking: yes, but only if OQ-001 resolves to GHES. It closes as not applicable for GHEC.
- Resolution: the instance configuration from the site administrator.

### OQ-200: Isolated dynamic-assessment sandbox

- Owner: agent-4
- Question: Is there, or will there be, an ephemeral, truly tokenless sandbox with controlled egress and synthetic data for running untrusted or external code?
- Why it matters: Without one, dynamic assessment stays out of scope and needs manual review (CLM-201).
- Proposed blocking: yes, for Phase 4 assessment scope.
- Resolution: a statement of availability and ownership.

### OQ-201: Audit storage and retention

- Owner: agent-4
- Question: Where must audit evidence be stored, and for how long? Is an external audit store or SIEM required?
- Why it matters: Retention periods must not be invented. GitHub's own audit-log retention may not meet requirements (CLM-202).
- Proposed blocking: yes, for Phase 1 non-functional targets and the Phase 4 audit specification.
- Resolution: the retention policy and the approved storage location.

## Assumptions

No working assumptions were made in bootstrap or Phase 0. Every unknown enterprise fact is recorded as an open question.
