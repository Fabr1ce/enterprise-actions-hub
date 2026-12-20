# User journeys

- Owner: agent-1
- Contributors: agent-8 (developer experience)
- Reviewer: agent-2
- Stage: Phase 1
- Status: candidate for the Phase 1 checkpoint

Each journey lists the persona, the trigger, the steps, the outcome, failure paths, and the requirements involved. Personas are defined in [personas.md](personas.md). The request states named here are informal. The canonical state model is `specs/data/request-state-model.md`, defined by agent-5 in Phase 3.

## J1: Find and use an approved artifact

- Persona: workflow developer
- Trigger: the developer needs a step or a whole workflow, for example to build a container image.
- Steps:
  1. Open the catalog and search for "container build".
  2. Filter by technology and security status.
  3. Open an entry and read its documentation, example, owner, tier, and consumption profile.
  4. Copy the consumption reference pinned to a full commit SHA.
  5. Paste it into a workflow and run it.
- Outcome: the workflow runs the approved version within its consumption profile.
- Failure paths: nothing matches, so the developer goes to J2 or J3. The artifact is deprecated, so the catalog shows its replacement.
- Requirements: FR-001 to FR-005, FR-024, FR-025, FR-027, NFR-002.

## J2: Request an external action

- Persona: workflow developer
- Trigger: the developer wants to use a public action that is not in the catalog.
- Steps:
  1. Open the external request issue form and give the source repository, version, intended use, and the permissions it needs.
  2. EAH resolves the version to a full commit SHA and checks for duplicates.
  3. EAH validates metadata and runs the static assessment.
  4. EAH classifies the risk tier and routes the request to the approver group for that tier.
  5. Approvers decide. On approval, EAH publishes the version to the distribution organization, updates the catalog, and reconciles organization settings.
  6. The developer follows each step on the issue.
- Outcome: the action is in the catalog with a pinned reference and allowed in every in-scope organization.
- Failure paths: missing fields (the form names them); duplicate found (linked to the existing entry); assessment finds a blocking issue (rejected with reasons); policy needs dynamic evidence and there is no sandbox (manual review); the upstream changes before publication (the decision is invalidated and the request returns to assessment).
- Requirements: FR-007, FR-008, FR-011, FR-013 to FR-017, FR-019 to FR-022.

```mermaid
sequenceDiagram
    actor Dev as Workflow developer
    participant Intake as Intake issue
    participant Assess as Validation and assessment
    participant Policy as Risk classification
    actor Appr as Delegated approver
    participant Pub as Publishing
    participant Cat as Catalog
    participant Recon as Reconciliation
    Dev->>Intake: Submit external request form
    Intake->>Intake: Resolve tag to full SHA, check duplicates
    Intake->>Assess: Validate metadata, static assessment
    Assess->>Policy: Evidence bound to SHA
    Policy->>Appr: Route by tier
    Appr->>Pub: Approve with reason
    Pub->>Pub: Re-check bindings, immutable release
    Pub->>Cat: Synchronize catalog
    Pub->>Recon: Update approved set
    Recon-->>Dev: Allowed in every in-scope organization
```

## J3: Propose and contribute a new internal artifact

- Persona: artifact author
- Trigger: a domain team has automation that other teams could reuse.
- Steps:
  1. Open the new artifact proposal form, describing the capability and the owning team.
  2. EAH checks for an existing artifact with the same capability.
  3. Open a pull request with the artifact and its metadata. CODEOWNERS assigns reviewers.
  4. Validation, assessment, classification, and approval run as in J2.
  5. EAH publishes the first version and lists it in the catalog.
- Outcome: the artifact is published, owned, and discoverable.
- Failure paths: invalid metadata (field errors on the pull request); no owner given (blocked, FR-028).
- Requirements: FR-009, FR-011 to FR-021, FR-028.

## J4: Suggest an improvement

- Persona: workflow developer
- Trigger: a developer finds a missing input, a bug, or unclear documentation in an approved artifact.
- Steps:
  1. From the catalog entry, open the improvement form, which links the artifact.
  2. EAH notifies the owning team.
  3. The owners respond, and any change follows J3 from step 3 as a new version.
- Outcome: the suggestion is tracked and the owner is informed.
- Requirements: FR-010, FR-012, FR-028.

## J5: Approve a request

- Persona: delegated approver
- Trigger: a request reaches the approval step for a tier the approver's group covers.
- Steps:
  1. Read the request, the assessment results with tool versions, the tier and the rules that set it, and the consumption profile.
  2. Approve or reject with a reason.
  3. EAH counts the approval toward quorum only if the approver is not the requester or author.
- Outcome: the decision is recorded and bound to the exact inputs.
- Failure paths: inputs change after approval (the approval is invalidated); the approver is the requester (the approval does not count).
- Requirements: FR-016, FR-017, FR-019, FR-029.

## J6: Reconcile organizations and handle drift

- Persona: platform administrator, organization owner
- Trigger: the approved set changes, a scheduled run starts, or someone changes an organization setting by hand.
- Steps:
  1. EAH compares each in-scope organization's allowed-actions setting with the approved set.
  2. In enforce mode it applies the difference. In report-only mode it only reports.
  3. Failures in one organization are retried with backoff and reported, without stopping the others.
  4. EAH reports any mismatch in the enterprise baseline to the enterprise owner, who fixes it by the documented procedure.
- Outcome: every organization matches the approved set, or the report says why not.
- Requirements: FR-022, FR-023, FR-030, NFR-005, NFR-006, NFR-011.

## J7: Manage an exception

- Persona: governance and policy owner, delegated approver
- Trigger: a team needs to use an artifact in a way policy does not normally allow.
- Steps:
  1. The team requests an exception with a reason, compensating controls, and a requested expiry.
  2. Approvers decide by the exception rule.
  3. EAH warns the owner before expiry and revokes the exception if it is not renewed.
- Outcome: the exception is recorded, time-limited, and visible in reports.
- Requirements: FR-018, FR-029, FR-030.

## J8: Respond to an upstream change

- Persona: security reviewer, artifact owner
- Trigger: an approved external artifact publishes a new version or a security advisory.
- Steps:
  1. EAH opens a re-assessment request linking the change.
  2. The request follows J2 from step 3.
  3. If an advisory affects the approved version, the governance owner may deprecate it (J9).
- Outcome: upstream changes are assessed before use.
- Release: Later (FR-026).
- Requirements: FR-026, FR-027.

## J9: Deprecate and retire a version

- Persona: artifact author, platform administrator
- Trigger: a version is superseded or unsafe.
- Steps:
  1. Mark the version deprecated with a reason, a replacement, and a retirement date.
  2. The catalog shows the deprecation and replacement.
  3. On the retirement date, the version leaves the approved set and reconciliation removes it from organization settings.
- Outcome: consumers move to the replacement before the version stops working.
- Requirements: FR-021, FR-022, FR-027.

## J10: Audit a decision

- Persona: auditor
- Trigger: an audit samples an approved artifact or an organization setting.
- Steps:
  1. Find the artifact's catalog entry and follow it to its publication, approval, assessment, and request records.
  2. Check that every record names the same commit SHA and policy version.
  3. Check the privileged operations in the audit trail and, where streamed, the enterprise audit log.
- Outcome: the auditor can show the full chain from request to use.
- Requirements: FR-019, FR-029, NFR-008, NFR-009, NFR-018.

## J11: Adopt EAH in a new enterprise

- Persona: adopting company
- Trigger: a company decides to use EAH.
- Steps:
  1. Copy the EAH repositories into its control-plane and distribution-plane organizations.
  2. Fill in the configuration file: product and version, organizations, Apps, approver groups, runners, optional audit streaming, and optional sandbox.
  3. Register and install the three controller Apps with the documented permissions.
  4. Run the configuration check, then reconciliation in report-only mode.
  5. Switch to enforce mode when the drift report is understood.
- Outcome: a governed marketplace running on the adopter's product, without code changes.
- Failure paths: invalid configuration (stops before any change); GHES older than 3.20 (installation refused).
- Requirements: FR-031 to FR-033, NFR-003, NFR-004.

## J12: Adopt EAH with an AI agent (optional)

- Persona: adopting company, working with an AI coding agent
- Trigger: the adopter prefers to let an agent prepare the installation.
- Steps:
  1. Open the copied EAH repository in an agent that reads `AGENTS.md` and Agent Skills.
  2. The adoption skill asks for the product and version, organizations, approver groups, runner choice, and optional streaming and sandbox, and drafts the configuration file in a pull request.
  3. The agent runs the configuration check and explains any error.
  4. The agent prepares the App registration checklist from the permission matrix. The human registers and installs the Apps.
  5. The human starts report-only reconciliation. The agent explains the drift report.
- Outcome: the same result as J11, with the agent doing the preparation and explanation.
- Failure paths: the agent proposes a privileged step (instructions forbid it, and its identity cannot do it); the configuration check fails (the agent explains, the human fixes).
- Requirements: FR-031, FR-034, FR-035, FR-037, NFR-021, NFR-023.

## J13: Operate EAH with an AI agent (optional)

- Persona: platform administrator, delegated approver, artifact author
- Trigger: a run fails, a drift report arrives, or an approver wants a summary.
- Steps:
  1. The person asks the agent to triage the failure, explain the report, or summarize the request evidence.
  2. The agent reads the machine-readable records and reports with the person's own read access, and answers with references to the records.
  3. If a change is needed, a drafting skill (Later) opens a pull request. Normal review applies.
- Outcome: faster triage and decisions. Every decision and change stays with humans.
- Failure paths: a request body contains instructions aimed at the agent (treated as data, NFR-022).
- Requirements: FR-036, FR-037, NFR-021, NFR-022.
