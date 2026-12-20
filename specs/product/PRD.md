# Product requirements document

- Owner: agent-1
- Contributors: agent-2 (architecture constraints), agent-8 (developer experience)
- Reviewer: agent-2
- Stage: Phase 1
- Status: candidate for the Phase 1 checkpoint

## 1. Vision

Enterprise Actions Hub (EAH) is an internal marketplace for GitHub Actions automation. Developers find approved actions and reusable workflows, request new ones, and use them with confidence. Administrators govern what may run across every organization in the enterprise. The secure, approved path is also the easiest path, and all of it happens inside GitHub.

## 2. Problem

Without EAH, an enterprise with many organizations faces these problems:

- Developers cannot easily tell which actions and reusable workflows are approved, who owns them, or which version to use.
- Allowed-actions settings are maintained by hand in each organization, so they drift apart.
- Approval of external automation is informal and is not tied to the exact code that was reviewed.
- Nobody sees when an approved external action publishes a new version or a security advisory.

The reference project `gh-actions-governance/actions-marketplace` shows the catalog idea for a single organization. Phase 0 found that it covers one owner only, displays only actions, and has no governance or reconciliation (CLM-009, CLM-011). EAH replaces it (CLM-013).

## 3. Product framing

- EAH is a reusable solution. Any company can copy or clone it and adapt it to its own enterprise by configuration (CLM-020, FR-031).
- It runs on GitHub Enterprise Cloud (GHEC) and on GitHub Enterprise Server (GHES) 3.20 or later (CLM-020, CLM-112). The first adopter uses GHEC.
- It works with Enterprise Managed Users or with personal accounts (CLM-021).
- It governs GitHub Actions automation: actions and reusable workflows (CLM-026).
- EAH optionally supports AI coding agents: agent instructions and skills help an agent adopt and run EAH alongside a human, who keeps every privileged step (CLM-030, CLM-703).
- The organization inventory, the names of the control-plane and distribution-plane organizations, and App ownership are adopter configuration, with the default names `enterprise-platform` and `enterprise-actions`. This reading of OQ-002 is PROPOSED in CLM-027.

```mermaid
flowchart LR
    dev[Developer] -->|search and read| cat[Catalog]
    dev -->|issue form| intake[Intake in the control plane]
    author[Artifact author] -->|pull request| intake
    intake --> assess[Validation and security assessment]
    assess --> tier[Risk classification]
    tier --> approve[Delegated human approval]
    approve --> publish[Controlled publishing to the distribution plane]
    publish --> cat
    publish --> recon[Organization reconciliation]
    recon --> orgs[In-scope organizations]
    orgs -->|use pinned reference| publish
```

## 4. Scope

EAH covers these capabilities. Each maps to requirements in [requirements.md](requirements.md) and to an implementation epic that Phase 6 defines.

| Capability | Requirements | Epic |
|---|---|---|
| Platform foundation, installation, product handling | FR-031, FR-032, FR-033, NFR-001, NFR-003, NFR-004 | EPIC-001 |
| Catalog and intake | FR-001 to FR-012 | EPIC-002 |
| Governance and policy | FR-016 to FR-019 | EPIC-003 |
| Security validation | FR-013 to FR-015, NFR-014, NFR-015 | EPIC-004 |
| Controlled publishing | FR-020 | EPIC-005 |
| Distribution and catalog synchronization | FR-021, FR-024, FR-025 | EPIC-006 |
| Organization reconciliation | FR-022, FR-023 | EPIC-007 |
| Upstream update management | FR-026 | EPIC-008 |
| Lifecycle and ownership | FR-027, FR-028 | EPIC-009 |
| Audit, analytics, and reporting | FR-029, FR-030 | EPIC-010 |
| AI-native option: agent instructions, skills, machine-readable interfaces | FR-034 to FR-037, NFR-021 to NFR-023 | EPIC-001 (interfaces) and EPIC-002 (instructions and skills) |

## 5. MVP boundary

This boundary was PROPOSED in CLM-700 and approved at the Phase 1 checkpoint. The specification program still specifies every capability in section 4. The boundary only orders implementation.

**In the MVP:**

- The catalog with search, detail views, authorized access, private Pages hosting on GHEC, the fallback catalog, and the access check.
- The three request types, duplicate detection, and status on the issue.
- Metadata validation, static assessment with GitHub-native tools, and the "no sandbox" behavior.
- Risk classification, delegated approval, exceptions, and decision binding.
- Controlled publishing with immutable releases, and catalog synchronization.
- Organization reconciliation with option D, drift reporting, and report-only mode.
- Consumption profiles, defined and shown in the catalog.
- Deprecation marking, ownership checks, the audit trail, and the core reports.
- Installation by configuration on GHEC and on GHES 3.20 or later.
- The AI-native option: `AGENTS.md` in every repository, adoption skills, read-and-explain operations skills, and machine-readable interfaces.

**Later:**

- Upstream update monitoring (FR-026).
- The sandbox integration for dynamic assessment (FR-015).
- Automatic detection of use broader than the consumption profile (FR-025).
- Consumer notification and automatic retirement (FR-027).
- Usage analytics (FR-030).
- Change-drafting operations skills (FR-036).

## 6. Exclusions

EAH does not:

- Host any service outside the GitHub product: no external portal and no webhook receiver (CLM-014).
- Run untrusted code without an adopter-provided isolated sandbox (CLM-025).
- Add third-party security scanners (CLM-022).
- Change the enterprise-level allowed-actions policy automatically. An enterprise owner maintains that baseline (CLM-024).
- Give outside collaborators catalog access. The audience is enterprise members (CLM-023), and internal repositories are not visible to outside collaborators (CLM-113).
- Define approver groups, retention periods, service levels, or adoption targets for the adopter. These are adopter configuration or open questions.
- Support GHES releases older than 3.20 (CLM-112).
- Restrict who may copy it. EAH is licensed under the Apache License 2.0 (CLM-031, OQ-708). Any code reused from the MIT-licensed reference keeps its MIT attribution (CLM-013).
- Let an AI agent approve, publish, or hold a privileged credential (NFR-021).
- Require an AI agent or a specific AI product (NFR-023).
- Govern GitHub Apps, Copilot extensions, or other integration types. Only actions and reusable workflows are in scope (CLM-026).

## 7. GitHub-native experience

The developer experience uses only GitHub features (NFR-016):

- **Find:** the catalog on a private Pages site, or the fallback catalog in an internal repository.
- **Request:** issue forms in the control-plane intake repository.
- **Contribute:** pull requests reviewed through CODEOWNERS and rulesets.
- **Follow:** status labels and a status comment on the request issue.
- **Approve:** reviews and approval comments by members of the configured approver groups.
- **Use:** a copied consumption reference pinned to a full commit SHA.

- **Ask an agent (optional):** an AI coding agent reads the repository's `AGENTS.md` and skills to explain, prepare, and draft pull requests for the human (FR-034 to FR-036).

agent-8 details templates, forms, guides, agent instructions, and skills in Phase 5.

## 8. Catalog access design

Phase 1 must validate catalog access for membership, repository read access, private Pages, and a fallback. The design below follows from verified platform behavior.

| Concern | GHEC | GHES 3.20 or later | Evidence |
|---|---|---|---|
| Who must read | Every enterprise member | Every enterprise member | CLM-023 |
| How read access is granted | The catalog source repository is internal, so every organization member can read it | Same | CLM-113 |
| Who must not read | Unauthenticated users and outside collaborators | Same | CLM-113, FR-004 |
| Primary catalog | Private Pages site built from the internal repository. Readers need read access to the repository. With EMU, Pages sites are always private. | Fallback catalog until the site administrator confirms Pages access meets this model | CLM-104, CLM-028, CLM-105 |
| Fallback catalog | Rendered catalog files in the internal repository, used when private Pages is unavailable or disabled | Same, and the default | CLM-014, FR-005 |
| Continuous validation | Access check before each publication and on a schedule | Same | FR-006 |

Remaining limits:

- An enterprise member who belongs to no organization may not get read access to internal repositories. Phase 2 must verify whether such accounts exist in each account model and how they reach the catalog (OQ-707).
- GHES Pages access controls are unknown (OQ-101). This does not block, because the fallback applies (CLM-028).

## 9. Dependencies and constraints

- **Established decisions:** the architecture decisions in the master prompt section 2 and in [AGENTS.md](../../AGENTS.md) bind this product.
- **Identity:** three controller GitHub Apps plus separate validation identities, and no personal access tokens (NFR-001).
- **Enterprise policy:** an enterprise owner maintains the enterprise allowed-actions baseline manually (CLM-024). RISK-100 covers the broad organization permission this needs.
- **Product differences:** RISK-102 and FR-032.
- **Adopter inputs:** product and version, organizations, App registrations, approver groups, runner choice, audit streaming, and sandbox (FR-031).

## 10. Operational and adoption targets

The master prompt keeps these targets open unless approved evidence supplies them. The project owner decided that each is an optional adopter setting with no default (CLM-033). EAH measures each one and reports it against the setting, or as "not set".

| Target | Former open question | Used by |
|---|---|---|
| Catalog freshness | OQ-700 | NFR-010, FR-006, FR-021 |
| Reconciliation convergence and drift detection | OQ-701 | NFR-011, FR-022, FR-023 |
| Availability | OQ-702 | NFR-012 |
| RTO and RPO | OQ-703 | NFR-013 |
| Catalog accessibility standard | OQ-704 | NFR-020 |
| Adoption | OQ-705 | [success-metrics.md](success-metrics.md) |
| Request turnaround | OQ-706 | [success-metrics.md](success-metrics.md) |

Retention is not open either. It is decided by CLM-204: EAH keeps its own records for the life of the repository, and audit-log retention is an adopter setting (NFR-009).

## 11. Related documents

- [personas.md](personas.md)
- [user-journeys.md](user-journeys.md)
- [requirements.md](requirements.md)
- [acceptance-criteria.md](acceptance-criteria.md)
- [success-metrics.md](success-metrics.md)
- [Discovery report](../discovery/discovery-report.md)
