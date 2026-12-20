# Risk register

- Owner: agent-2 (consolidates RISK- entries from every agent)
- Reviewer: agent-9
- Stage: seeded at bootstrap, extended in Phase 0, consolidated in Phase 6
- Status: approved at the Phase 0 checkpoint (specs/approvals/phase-0.yaml), then extended with the checkpoint's consequences

Each entry lists owner, likelihood and impact (qualitative and PROPOSED until a scoring method is approved), mitigation, and status. Numeric targets are never invented.

## Process and bootstrap risks

### RISK-001: Workspace sits physically inside two other Git repositories

- Owner: agent-2
- Description: The workspace path (CLM-001) is inside `~/Documents` and `~/Documents/Practice/agentic-ai`, both of which are Git repositories. Neither ignores this directory. A `git add -A` in either parent would record it as an embedded repository, and parent tooling may scan it.
- Likelihood: medium. Impact: low to medium (accidental tracking or exposure in a parent history).
- Mitigation: This program never modifies the parent repositories. The human project owner may add `original-projects/enterprise-actions-hub/` to the parent ignore rules.
- Status: open, non-blocking (proposed)

### RISK-002: One session authors several roles

- Owner: agent-2
- Description: One session performs the agent-2 to agent-8 roles (CLM-007). Its cross-role reviews share context and are not independent.
- Likelihood: certain. Impact: medium (correlated errors across specifications).
- Mitigation: Record the owning role for each artifact. Never present same-session review as independent. agent-9 reviews in a fresh session with a different model family or a human before readiness.
- Status: open, non-blocking for Phase 0 (proposed)

### RISK-500: Python validator dependencies are not hash-pinned

- Owner: agent-7
- Description: `tools/requirements.txt` pins exact versions, but `pip` installs without `--require-hashes`, so a compromised index could substitute a package at a pinned version.
- Likelihood: low. Impact: medium (tampered validation results).
- Mitigation: Add hash pinning (for example `pip-compile --generate-hashes`) before Phase 2. Until then, the lock file records the resolved set.
- Status: open, non-blocking (proposed)

### RISK-501: Mermaid rendering runs headless Chrome without its sandbox

- Owner: agent-7
- Description: The agent sandbox lacks the kernel features Chrome's sandbox needs, so `mermaid_check.py` passes `--no-sandbox`.
- Likelihood: low. Impact: low, because only first-party diagram text from this repository is rendered.
- Mitigation: Render only tracked diagrams. Never render untrusted input. Move rendering to an isolated runner when spec-validation CI is designed in Phase 5.
- Status: open, non-blocking (proposed)

## Phase 0 risks

### RISK-003: Reference practices copied into EAH unreviewed

- Owner: agent-2
- Description: The reference repository (CLM-012, CLM-200) uses a PAT secret, `GITHUB_TOKEN` write publishing, and audit-only egress. Copying its workflows would bring these patterns into EAH.
- Likelihood: medium. Impact: high (credential exposure, ungoverned publishing).
- Mitigation: Replace the reference (CLM-013, approved at the Phase 0 checkpoint) and reuse only the patterns listed in discovery report section 2.4. Any reused code goes through Phase 4 review.
- Status: open, non-blocking

### RISK-100: Organization-level reconciliation needs broad permissions at scale

- Owner: agent-3
- Description: If OQ-100 resolves to option A or D, the Enterprise Policy Controller App needs Organization "Administration" write in 200 or more organizations (CLM-101). That is a broad permission, and its compromise would affect every organization.
- Likelihood: low. Impact: critical.
- Mitigation (PROPOSED for Phase 2 and Phase 4): key isolation in a protected environment, short-lived installation tokens, bounded concurrency, per-organization change logs, drift-only mode until approval, and a separate App that is never used for publishing.
- Status: open, non-blocking. OQ-100 resolved to option D at the Phase 0 checkpoint (CLM-024), so the risk now applies and no longer waits on a decision. Phase 2 and Phase 4 must specify the mitigations.

### RISK-101: Conclusions drawn from absence in documentation

- Owner: agent-3
- Description: CLM-101 rests on endpoints not being listed in the official references. Documentation can lag the product.
- Likelihood: low to medium. Impact: medium (an option might be rejected unnecessarily, or appear wrongly available).
- Mitigation: Confirm against a real enterprise or with GitHub support before Phase 2 makes the decision normative. Re-retrieve the docs and compare digests at each checkpoint.
- Status: open, non-blocking (proposed)

### RISK-102: GHEC and GHES feature gaps

- Owner: agent-3
- Description: EAH must run on both products (CLM-020), but they differ. GHES has no GitHub-hosted runners (CLM-110), no documented per-site Pages visibility (CLM-105), immutable releases only from 3.20 (CLM-106), and different rate-limit and audit-log retention behavior (CLM-203). Designing for GHEC alone would break GHES adopters.
- Likelihood: high. Impact: medium to high (features unavailable or insecure on one product).
- Mitigation (PROPOSED for Phase 2): a product and version feature matrix, a capability flag in adopter configuration for each difference, a documented fallback for each gap, and conformance tests per product.
- Status: open, non-blocking (proposed)

### RISK-502: Documentation evidence ages

- Owner: agent-7
- Description: Platform claims cite documentation retrieved on 2026-12-18. GitHub changes features and API versions over time.
- Likelihood: high over the program's duration. Impact: medium.
- Mitigation: Record digests (done). Re-retrieve cited pages before the Phase 2 and Phase 5 checkpoints and flag any claim whose digest changed.
- Status: open, non-blocking (proposed)

## Phase 1 risks

### RISK-700: AI agents misused against EAH governance

- Owner: agent-1
- Description: AI agents that follow EAH skills could be steered by text embedded in requests, external repositories, or release notes (prompt injection), or could be run with a privileged identity, and then make or approve changes that bypass governance.
- Likelihood: medium. Impact: high (ungoverned publication or policy change).
- Mitigation (PROPOSED in CLM-703): agents act only as the human who runs them or read-only, never hold App keys, never count toward quorum, change things only through reviewed pull requests, and treat external content as data (NFR-021, NFR-022). Agent instruction files are code-owned by administrators and security (AC-070). Phase 4 threat-models agent use.
- Status: open, non-blocking (proposed)
