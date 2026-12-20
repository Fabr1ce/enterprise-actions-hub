# Glossary

- Owner: agent-2
- Reviewer: agent-1
- Stage: created at bootstrap and extended every stage

| Term | Meaning |
|---|---|
| Action | A GitHub Action: a reusable step defined by an `action.yml` or `action.yaml` metadata file. It can be a JavaScript, Docker container, or composite action. |
| Adopter | A company that copies EAH and installs it in its own enterprise by configuration (CLM-020). |
| Agent skill | A directory with a `SKILL.md` file (Markdown with YAML frontmatter) and optional resources that an AI agent loads for a specialized task. Defined by the open Agent Skills specification (CLM-114). |
| `AGENTS.md` | A Markdown file of instructions for AI coding agents, placed in a repository. The nearest one in the directory tree applies (CLM-114). The specification repository's own AGENTS.md is the program's standing rules file. |
| Allowed-actions policy | The GitHub Actions setting that limits which actions and reusable workflows may run, at enterprise, organization, or repository scope. |
| Approved set | The artifact versions that currently have valid approval records and are not retired. Reconciliation makes organization settings match it. |
| AutomationArtifact | The EAH data-model parent of the `action` and `reusable-workflow` kinds. Defined in Phase 3. |
| Bootstrap | The stage before Phase 0 that creates the process files, schemas, registries, toolchain, and baseline commit. |
| Candidate commit | The commit presented at a checkpoint or gate for a human decision. |
| Catalog | The static, GitHub-hosted marketplace site that lists approved automation. |
| Checkpoint | A mandatory human decision after each of Phases 0 to 5. Its decision is `APPROVED`, `APPROVED_WITH_CONDITIONS`, `REJECTED`, or `BLOCKED`. |
| Claim | A material statement recorded in the claim register with an epistemic state and a separate decision status. |
| Consumption reference | The `uses:` value EAH gives consumers: the distribution repository and a full commit SHA, with the version tag as a comment. |
| ConsumptionProfile | The maximum approved use envelope for an artifact: token permissions, secrets, runners, network, deployment targets, callers, and reference rules. Defined in Phase 3. |
| Control plane | The `enterprise-platform` organization, which hosts governance, intake, and controller automation. |
| Decision status | The human decision on a claim: `UNDECIDED`, `APPROVED`, `REJECTED`, or `SUPERSEDED`. |
| Distribution plane | The `enterprise-actions` organization, which hosts approved, published automation for consumption. |
| Drift | A difference between an organization's allowed-actions setting and the approved set. |
| EAH | Enterprise Actions Hub. |
| EMU | Enterprise Managed Users: a GHEC account model where the enterprise identity provider provisions and controls user accounts. |
| Epistemic state | How much is known about a claim: `GIVEN`, `VERIFIED`, `ASSUMED`, `PROPOSED`, or `OPEN`. |
| EVID record | One validation run's evidence record, under `specs/evidence/runs/`. |
| Fallback catalog | The catalog content browsable directly in the internal catalog repository, used on GHES and whenever private Pages is unavailable (CLM-028). |
| Gate | The Phase 6 review-entry gate or the Phase 7 readiness gate. |
| GHEC | GitHub Enterprise Cloud. |
| GHES | GitHub Enterprise Server, the self-hosted product. Capabilities depend on its version. |
| GitHub App | A GitHub integration identity with fine-grained permissions and short-lived installation tokens. |
| `GITHUB_TOKEN` | The automatic, job-scoped token GitHub Actions issues to each workflow job. |
| Immutable release | A GitHub release whose tag and assets cannot change after publication, where the platform supports it. |
| Installation access token | A short-lived token a GitHub App obtains for one installation, limited to that installation's permissions and repositories. |
| Internal repository | A repository visibility that gives every organization member in the enterprise read access, and no access to outside collaborators (CLM-113). |
| Manifest | An aggregate stage evidence record (`MANIFEST-` identifier) that cites EVID records. |
| MVP | Minimum viable product: the first implementation release (PROPOSED in CLM-700). |
| NO-GO | The final readiness value used when any readiness criterion is unmet. |
| PAT | Personal access token. EAH automation does not use PATs. |
| Placeholder | A bootstrap artifact that names its final owner and phase. It never silently becomes final. |
| Report-only mode | A reconciliation mode that detects and reports drift without changing any setting. |
| Reusable workflow | A workflow file with an `on: workflow_call` trigger that other workflows call with `uses:`. |
| Risk tier | Tier 1 Low, Tier 2 Moderate, Tier 3 High, or Tier 4 Critical, assigned by policy from evidence. |
| Ruleset | A GitHub rule collection that governs branches, tags, or pushes at repository, organization, or enterprise scope. |
| SPEC-GO | The final readiness recommendation that every Phase 7 criterion passes. It does not authorize implementation. |
| Tree digest | SHA-256 over every tracked path and content hash except `specs/evidence/`. Used to detect stale evidence. |
