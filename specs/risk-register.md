# Risk register

- Owner: agent-2 (consolidates RISK- entries from every agent)
- Reviewer: agent-9
- Stage: seeded at bootstrap, extended in Phase 0, consolidated in Phase 6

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
