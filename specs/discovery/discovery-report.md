# Phase 0 discovery report

- Owner: agent-2 (Solution Architect)
- Contributors: agent-3 (GitHub platform capabilities), agent-4 (security observations), agent-7 (evidence and tooling)
- Required reviewer: agent-3. This review happened in the same session and is not independent (CLM-007).
- Stage: Phase 0
- Status: candidate for the Phase 0 checkpoint
- Expected final readiness: `NO-GO`. Blocking enterprise facts are `OPEN` (CLM-003).

Every material statement here points to a claim in [`specs/claim-register.yaml`](../claim-register.yaml). Each claim carries its evidence state, sources, digests, and blocking classification. Open questions and risks are defined in [`specs/open-questions-and-assumptions.md`](../open-questions-and-assumptions.md) and [`specs/risk-register.md`](../risk-register.md).

## 1. Scope, method, and access

| Item | Value |
|---|---|
| Access used | Public network only. No enterprise, organization, or repository credentials (CLM-003). |
| Sources allowed | The reference repository and official GitHub documentation only (CLM-005) |
| Mutations | None. No enterprise, organization, repository, App, or policy setting was read with credentials or changed. |
| Reference repository retrieval | `git clone --depth 1` into the gitignored `.scratch/` folder, read only. Its code was never executed. |
| Documentation retrieval | GitHub Docs article-body API, `https://docs.github.com/api/article/body?pathname=<page path>`. Each claim records the SHA-256 of the response body. Pages are not committed. |
| Retrieval window | 2026-12-18T06:34Z to 2026-12-18T07:10Z |
| Product versions inspected | GHEC (`enterprise-cloud@latest`) and GHES 3.23 (latest). At retrieval time the docs site listed GHES 3.19 to 3.23 as supported (CLM-109). |
| REST API version in docs | `2026-03-10` (latest). Requests without a version header default to `2022-11-28` (CLM-108). |

Absence findings need care. Some conclusions say a capability is not listed in official docs. Absence from documentation is strong evidence but not proof, so RISK-101 tracks confirming each one on a real enterprise.

## 2. Reference repository: gh-actions-governance/actions-marketplace

### 2.1 Pinned source

| Item | Value | Claim |
|---|---|---|
| URL | `https://github.com/gh-actions-governance/actions-marketplace` | CLM-008 |
| Inspected commit | `6d4decba573290fc8da4b4e4efc3b4e42fcbbb88` (committed 2026-12-15T15:51:28+01:00, "Pin PowerShell workflow image by digest (#141)") | CLM-008 |
| Retrieved | 2026-12-18T06:34:36Z | CLM-008 |
| License | MIT, "Copyright (c) 2021 Rob Bos". `LICENSE` SHA-256 `19cdc1a0…67d7`. | CLM-008 |
| Size | 35 tracked files | CLM-008 |

Files relevant to the findings, with SHA-256 digests at the pinned commit:

| Path | SHA-256 |
|---|---|
| `.github/workflows/get-action-data.yml` | `fe63d21a0d369b659ec5583e08c6b4dd564f0ee9f1dea897d5af4cae7e312609` |
| `src/updater.ps1` | `c55376e48a82d1af69fd98cd23801deda8c594fc55c0adcd6520eee857809350` |
| `script.js` | `fda776e3743087193a594f2db2fbb9957342becf1ff76c1864c290808dc723c7` |
| `README.md` | `445aea7777790355acab90e135a3e86b9b2e8eccfb8b030789922e8c2fba215d` |
| `AGENTS.md` | `6da83381a640662e148e0bda630f74348ec9896c4e4a1523c1beaaf7243ec6a8` |
| `.github/workflows/new-issue.yml` | `8c03a317247c7338e0c8d56e7ae7fc6c6ab61020c824810508f4f57294885439` |

### 2.2 Architecture as built

```mermaid
flowchart LR
  subgraph Org["One organization (github.repository_owner)"]
    Repos["Repositories with actions"]
    subgraph MP["actions-marketplace repository"]
      Collect["get-action-data.yml<br/>job 1: read-only GITHUB_TOKEN + PAT secret"]
      Publish["get-action-data.yml<br/>job 2: contents: write"]
      Sync["sync-to-gh-pages.yml"]
      Deploy["jekyll-gh-pages.yml<br/>pages: write, id-token: write"]
      Branch[("gh-pages branch<br/>actions-data.json<br/>actions-data-url.txt")]
    end
  end
  Ext["devops-actions/load-available-actions<br/>pinned d52c1edd"]
  Site["GitHub Pages static site<br/>index.html, script.js"]
  Collect -->|uses| Ext
  Ext -->|REST with PAT| Repos
  Collect -->|artifact| Publish
  Publish -->|upload via GITHUB_TOKEN| Branch
  Sync --> Branch
  Branch --> Deploy --> Site
```

- A scheduled, push, or manual workflow collects metadata through an external action, pinned by commit SHA, that receives a `PAT` secret. A second job with `contents: write` uploads `actions-data.json` and a cache-busting pointer file to the `gh-pages` branch. Pages then deploys a static site that reads the pointer and the JSON (CLM-012).
- The older PowerShell path, `src/updater.ps1`, does the same work with direct REST calls and is still in the repository (CLM-010).
- Every `uses:` reference in active workflows is pinned to a full commit SHA. Jobs run `step-security/harden-runner` in `egress-policy: audit` mode, which audits egress but does not block it (CLM-200).

### 2.3 Hypotheses from the master prompt

| Hypothesis | Verdict at the pinned commit | Evidence | Claim |
|---|---|---|---|
| H1. Limited to one organization | **Confirmed.** Collection passes `user: ${{ github.repository_owner }}`. README: "check all repositories in the organization it sits in". | `get-action-data.yml` line 32. `README.md` lines 4 and 21. | CLM-009 |
| H2. Discovers only root-level `action.yml` | **Confirmed for the documented and legacy behavior. Not verifiable for the active collector.** README line 21 says discovery looks "for an `action.yml` file in the root of the repository". `src/updater.ps1` lines 26 and 60 check only root `action.yml`, with a todo to add `action.yaml` (line 59). Active collection is delegated to the external action at lines 27 to 32, whose code is outside the approved sources (OQ-006). | Listed paths | CLM-010 |
| H3. Omits reusable-workflow discovery | **Refuted for the repository's documented collection. Confirmed for the catalog UI.** `AGENTS.md` line 8 says collection covers "action and reusable workflow data", and the summary step counts `.workflows` (line 45). The site renders only `json.actions` (`script.js` lines 235 to 240), so reusable workflows are never shown. | Listed paths | CLM-011 |

### 2.4 Capabilities EAH can reuse

These are patterns, not code. The MIT license would also allow code reuse with attribution.

- Full-SHA pinning of every third-party action, plus Dependabot for updates.
- Separating a read-only collection job from a write-scoped publishing job.
- Static catalog served from Pages, with a JSON data file and a cache-busting pointer.
- Visual regression screenshots for catalog UI pull requests.
- Runner egress auditing as a first step toward controlled egress.

### 2.5 Shortcomings against EAH requirements

| Area | Reference behavior | EAH requirement | Claim |
|---|---|---|---|
| Scale | One organization per deployment | 200 or more organizations, centralized distribution | CLM-009 |
| Identity | `PAT` secret for discovery. `PROJECT_TOKEN` secret in `new-issue.yml`. | GitHub Apps, no PATs (AGENTS.md section 9) | CLM-012 |
| Publishing | `GITHUB_TOKEN` with `contents: write` pushes catalog data to `gh-pages` | Separate Publishing Controller App, protected environment, bound approvals | CLM-012 |
| Discovery depth | Root `action.yml` only (legacy and documented). UI omits reusable workflows. | Both artifact kinds, explicit metadata contracts | CLM-010, CLM-011 |
| Governance | None: no intake, risk tiers, approvals, exceptions, lifecycle, or audit trail | Central policy, delegated approval, bound evidence | CLM-013 |
| Catalog access | No access-control design. The UI shows public and private badges. | Validated, authorized-only access (OQ-005) | CLM-013 |
| Egress | Audit mode only | Controlled egress for untrusted execution | CLM-200 |

### 2.6 Disposition: replace (PROPOSED)

**Proposal (CLM-013):** Replace the reference project. Do not migrate it or run it alongside EAH as a production component. Keep it only as a design reference for the patterns in section 2.4, and record any reused code with MIT attribution.

**Rationale:** Every shortcoming in section 2.5 is architectural. The single-owner scope, PAT-based discovery, and `GITHUB_TOKEN` publishing conflict with established EAH decisions, so migrating would mean rewriting nearly every component. Running both side by side would leave a second, ungoverned catalog that weakens "the approved path is the easiest path".

**Alternatives considered:**
- Migrate: rejected, because the identity and publishing model would be rewritten anyway.
- Coexist: rejected, because two catalogs with different trust levels would confuse consumers.

This disposition is blocking for Phase 2, where the architecture ADR depends on it. It is not blocking for Phase 1.

## 3. GitHub platform capabilities (agent-3)

### 3.1 Capability matrix

| Capability | GHEC (latest) | GHES 3.23 | Earliest documented GHES among 3.19 to 3.23 | Claim |
|---|---|---|---|---|
| Enterprise-scope allowed-actions policy | Yes. `PUT /enterprises/{enterprise}/actions/permissions` and `PUT /enterprises/{enterprise}/actions/permissions/selected-actions`. | Yes, same endpoints at `/api/v3` | Not probed for earlier versions | CLM-100 |
| GitHub App tokens for enterprise allowed-actions | **Not listed.** The docs name only OAuth app tokens and classic PATs with `admin:enterprise`. | **Not listed** | n/a | CLM-101 |
| Organization-scope allowed-actions with App tokens | Yes. `PUT /orgs/{org}/actions/permissions/selected-actions` uses the Organization "Administration" permission (write), with user and installation access tokens. | Yes, same | n/a | CLM-101 |
| Enterprise rulesets with App tokens | Yes. `POST`/`PUT`/`DELETE /enterprises/{enterprise}/rulesets…` use the Enterprise "Enterprise Ruleset" permission, with user and installation access tokens. | Yes | 3.19 | CLM-103 |
| Enterprise-installed App managing org installations | Yes. Enterprise permission "Enterprise organization installations", for example `POST /enterprises/{enterprise}/apps/organizations/{org}/installations`. | Yes | 3.19 | CLM-103 |
| Private Pages access control | Yes, GHEC only. Site readable only by people with read access to the source repository. Available for project sites from private or internal repositories. Always private with Enterprise Managed Users. | Not documented. The GHES 3.23 visibility page does not exist (HTTP 404). | n/a | CLM-104, CLM-105 |
| Immutable releases | Yes. Tags locked, assets locked, release attestation generated. | Yes | 3.20 (not documented in 3.19) | CLM-106 |
| REST rate limits | Installation tokens: 15,000 requests per hour on GHEC organizations or enterprises. `GITHUB_TOKEN`: 15,000 per hour per repository for GHEC resources. Secondary limits include 100 concurrent requests, 900 points per minute per REST endpoint, and 80 content-creating requests per minute or 500 per hour. | Disabled by default. A site administrator configures them. Secondary limits are documented. | n/a | CLM-107 |

Endpoint details, including token type, role, App permission, installation scope, and rate-limit category, are in the claim sources. They become a provisional permission matrix in Phase 2 (`specs/github/app-permissions.md`) and are finalized against exact workflow endpoints in Phase 5.

### 3.2 Enterprise Policy Controller question

**Question:** Can the allowed-actions policy be set at enterprise scope, which would cut per-organization work, and can a GitHub App authenticate for it?

**Answer:**

1. **Enterprise scope: yes.** It is documented for GHEC and GHES 3.23 (CLM-100, `VERIFIED`).
2. **GitHub App authentication: no, according to the official documentation.** The enterprise endpoints list only OAuth app tokens and classic PATs with `admin:enterprise`. Neither the GHEC nor the GHES 3.23 reference lists them for GitHub App installation or user access tokens, and no Enterprise App permission covers `/enterprises/{enterprise}/actions/permissions` (CLM-101, `VERIFIED` from documentation, with the RISK-101 caveat).

The mandated GitHub App identity therefore cannot perform this enterprise-scope operation. Under AGENTS.md section 9 this is a **stop for a human architecture decision** (OQ-100, proposed blocking). Verified options, presented without choosing one:

| Option | How it works | Trade-offs |
|---|---|---|
| A. Organization-level App reconciliation | The Enterprise Policy Controller App holds Organization "Administration" write in every organization and sets `PUT /orgs/{org}/actions/permissions/selected-actions` asynchronously, with per-organization status and drift reports. On GHEC and GHES 3.19 or later, an enterprise-installed App with "Enterprise organization installations" could automate installing it into each organization. | Keeps the App-only rule. Organization "Administration" write is a broad permission and needs compensating controls. 200 or more installations to monitor. Organization owners could still change settings between reconciliations. |
| B. Manual enterprise administration | Enterprise owners set the enterprise-level policy by hand through a documented, audited change procedure. Automation only reads and reports drift. | No standing privileged credential. Manual and slower. Needs a human runbook and audit evidence. |
| C. Approved service-identity exception | A classic PAT or OAuth app token with `admin:enterprise`, under an ADR, explicit approval, expiration, vaulting, and compensating controls. | Contradicts "GitHub Apps instead of PATs". `admin:enterprise` is very broad. Allowed only as a documented, expiring exception. |
| D. Hybrid of B and A | Enterprise owners set a coarse enterprise baseline manually, for example "allow enterprise actions and reusable workflows plus selected" and "require full-length SHA pinning". The App reconciles organization-level allowlists inside that ceiling. | Smallest manual surface with no PAT. Two layers of policy to keep consistent. |

No option is selected. Phase 2 depends on this decision.

### 3.3 Catalog access for all intended users

- On **GHEC**, a privately published project site is readable by everyone who has read access to its source repository (CLM-104). Reaching every intended user across 200 or more organizations therefore depends on repository visibility and membership. Phase 0 did not establish whether every intended user would have read access to an internal or private catalog repository in the `enterprise-actions` organization (OQ-005).
- Enterprise Managed Users change the model, because Pages sites are always private (CLM-104). Whether the enterprise uses EMU is unknown (OQ-003).
- On **GHES 3.23**, the docs describe no per-site visibility control (CLM-105). Access would then depend on instance-level settings (OQ-101).
- **Fallback (PROPOSED, CLM-014):** If private Pages cannot reach every intended user, serve the catalog as rendered Markdown and JSON in an internal repository that all members can read, with no Pages site. This needs validation in Phase 1 and Phase 2.

## 4. What "Inside GitHub Enterprise" includes (PROPOSED, CLM-014)

| Component | Proposed placement | Reason | Decision needed |
|---|---|---|---|
| Repositories, issues, pull requests, Actions workflows, Pages | Inside | GitHub is the system of record and the developer surface | No |
| GitHub App registrations and installations | Inside (enterprise or organization owned) | Required identity model | Owner of the registrations (OQ-002) |
| Webhook receivers | Avoid in the initial design. Use Actions triggers, `repository_dispatch`, and scheduled reconciliation instead of an external receiver. | No external hosting needed | Whether any App needs real-time webhooks (Phase 2) |
| Runners for trusted jobs | GitHub-hosted runners, inside | No persistent runner state | Whether self-hosted runners are mandated (OQ-004) |
| Truly tokenless sandbox for untrusted code | **Outside** GitHub Actions job context by definition (AGENTS.md section 9) | Hostile code must not see Actions platform context | Its availability and owner (OQ-200). Without it, dynamic execution stays out of scope. |
| Static assessment tools | Inside where GitHub-native, for example dependency review and code scanning | Least new infrastructure | Which security tools exist (OQ-004) |
| Audit storage | Probably outside, because GitHub audit-log retention may not meet requirements | Retention periods are unknown and must not be invented | Retention and storage (OQ-201) |
| Reporting | Inside (Pages and repository data) | Static and auditable | No |

## 5. Enterprise facts that remain OPEN

All of these are proposed blocking. The human project owner confirms or changes each classification at the checkpoint.

| Question | Why it matters | Claim |
|---|---|---|
| OQ-001: GHEC or GHES, and which GHES version | Capabilities differ: private Pages, immutable releases (GHES 3.20 or later), rate limits, App enterprise permissions. Every platform design stays conditional until this is answered. | CLM-015 |
| OQ-002: Organization inventory and structure, including whether `enterprise-platform` and `enterprise-actions` exist and who owns the App registrations | Reconciliation scope and installation strategy | CLM-016 |
| OQ-003: Identity provider, SSO or SCIM, and whether the enterprise uses Enterprise Managed Users | Catalog access, approver identity source, membership snapshots | CLM-017 |
| OQ-004: Existing security tooling and runner standards | Assessment design and runner placement | CLM-018 |
| OQ-005: Who the intended catalog users are and whether they can all get read access to the catalog repository | Catalog access-control validation | CLM-019 |
| OQ-006: May Phase 0 inspect `devops-actions/load-available-actions` at the pinned SHA to finish H2? | It is outside the approved sources (CLM-005) | CLM-010 |
| OQ-100: Authentication path for the enterprise allowed-actions policy | The mandated App identity cannot perform it | CLM-102 |
| OQ-101: GHES Pages access controls, if the product is GHES | Catalog access fallback | CLM-105 |
| OQ-200: Is an isolated, truly tokenless dynamic-assessment sandbox available? | Without one, dynamic assessment is out of scope and needs manual review | CLM-201 |
| OQ-201: Audit storage location and retention requirements | Must not be invented. Drives audit architecture. | CLM-202 |

## 6. Security observations for Phase 4 (agent-4)

These observations come from reading the reference repository only. They are not yet EAH requirements (CLM-200).

- A long-lived `PAT` secret is passed to a third-party action. EAH forbids this pattern.
- `GITHUB_TOKEN` with `contents: write` publishes catalog data. EAH puts publishing behind its own App and a protected environment.
- `harden-runner` in audit mode records egress but does not block it.
- SHA pinning and Dependabot are good baselines to carry forward.

## 7. Risks raised in Phase 0

- RISK-003: reference practices could be copied into EAH unreviewed.
- RISK-100: organization-level reconciliation needs broad organization permissions across 200 or more organizations.
- RISK-101: conclusions drawn from absence in documentation.
- RISK-502: documentation evidence ages.

Details are in the risk register.

## 8. Phase 0 completion against the master prompt

| v5 Phase 0 requirement | Where it is answered |
|---|---|
| Read-only, no mutation, enterprise facts `OPEN` | Section 1, section 5 |
| Reference repository at a pinned commit, with SHA, date, license, and paths | Section 2.1 |
| Architecture, reusable capabilities, shortcomings | Sections 2.2, 2.4, 2.5 |
| The three hypotheses verified against the pinned source | Section 2.3 |
| Migrate, replace, or coexist decision with rationale | Section 2.6 (PROPOSED) |
| GHEC or GHES and version, organization structure, identity, security tooling | Section 5 (`OPEN`) |
| Pages access control, rulesets, enterprise policy APIs, App enterprise support, immutable releases | Section 3.1 |
| Enterprise allowed-actions scope and App authentication decision | Section 3.2 (human decision required) |
| Endpoint, versions, token type, role and permission, installation scope, rate-limit category for the minimum operation set | Section 3.1 and claim sources |
| Catalog access for all users, and a fallback | Section 3.3 |
| What "Inside GitHub Enterprise" includes | Section 4 |
| Nothing invented | Every enterprise-specific value is `OPEN` |
