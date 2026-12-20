# Personas

- Owner: agent-1
- Contributors: agent-8 (developer experience)
- Reviewer: agent-2
- Stage: Phase 1
- Status: candidate for the Phase 1 checkpoint

These personas describe roles, not real people. No enterprise-specific names, group names, or headcounts are assumed. Approver groups and team names are adopter configuration (FR-017, FR-031).

Each persona lists goals, main tasks, the GitHub access they need, and the requirements that serve them.

## Workflow developer

A developer who writes GitHub Actions workflows in any in-scope organization.

- Goals: find a trustworthy action or reusable workflow fast, copy a working reference, and get a missing one approved without a long wait.
- Tasks: search the catalog, read documentation and examples, copy a pinned consumption reference, request an external action, follow request status.
- Access: membership in at least one in-scope organization. No EAH-specific role.
- Requirements: FR-001 to FR-008, FR-010, FR-011, FR-024, NFR-016.
- Pain points today: unclear approval status, unpinned references in examples, no visible request status.

## Artifact author

A member of a domain team that builds and maintains internal actions or reusable workflows.

- Goals: publish a reusable artifact with little friction and keep it maintained.
- Tasks: propose a new artifact, open pull requests, answer assessment findings, respond to improvement suggestions, deprecate old versions.
- Access: write access to the artifact's source repository. Ownership recorded in the artifact metadata (FR-028).
- Requirements: FR-009, FR-010, FR-012 to FR-014, FR-027, FR-028.

## Delegated approver

A member of an approver group that the adopter configures for one or more risk tiers.

- Goals: decide quickly with all the evidence in one place, and never approve something different from what was assessed.
- Tasks: review the assessment and classification, approve or reject with a reason, review exception requests and renewals.
- Access: membership in the configured approver group. Cannot approve their own requests (FR-017).
- Requirements: FR-016 to FR-019.

## Governance and policy owner

The person or team accountable for the enterprise's automation policy.

- Goals: express policy as reviewed, versioned rules, and see that every organization follows it.
- Tasks: change policy through pull requests, define tier rules and approval rules, review exceptions near expiry, review drift reports.
- Access: code owner of the policy paths in the control-plane repositories.
- Requirements: FR-016 to FR-019, FR-022, FR-023, FR-030.

## Platform administrator

The team that installs and operates EAH.

- Goals: keep EAH running, keep every organization in line with policy, and recover from failures without manual clean-up.
- Tasks: install and configure EAH, manage the App registrations and runner groups, watch reconciliation status and failures, run recovery drills, configure audit-log streaming.
- Access: administrator of the control-plane and distribution-plane organizations. Holds no personal token for EAH automation (NFR-001).
- Requirements: FR-020 to FR-023, FR-029 to FR-033, NFR-005 to NFR-013, NFR-018.

## Enterprise owner

An owner of the enterprise account.

- Goals: keep the enterprise-wide allowed-actions baseline correct and approve the App installations EAH needs.
- Tasks: maintain the enterprise allowed-actions baseline by the documented procedure (CLM-024), act on baseline mismatch reports, approve App installation across organizations.
- Access: enterprise owner role.
- Requirements: FR-022, FR-029.

## Organization owner

An owner of one of the in-scope organizations.

- Goals: know why their organization's allowed-actions setting is what it is, and understand any drift report.
- Tasks: read the reconciliation status for their organization, raise questions through the intake repository.
- Access: organization owner role. EAH reconciles their organization's allowed-actions setting, so manual changes are reported as drift (FR-023).
- Requirements: FR-022, FR-023, FR-030.

## Security reviewer

A security engineer who reviews assessment results for higher tiers and owns the security baseline.

- Goals: see exactly which code was assessed, with which tools, and what was found.
- Tasks: triage CodeQL and GitHub Advanced Security results, request manual review when dynamic evidence is missing, review upstream advisories.
- Access: read access to assessment results; may also be a delegated approver.
- Requirements: FR-014, FR-015, FR-019, FR-026, NFR-014, NFR-015.

## Auditor

An internal or external auditor who checks that governance happened as recorded.

- Goals: trace any approved artifact or organization setting back to its request, evidence, and decision.
- Tasks: read the audit trail and the streamed enterprise audit log, sample decisions, check exception expiry.
- Access: read access to the audit records. Read access to the adopter's audit-log destination is outside EAH.
- Requirements: FR-019, FR-029, NFR-008, NFR-009, NFR-018.

## Adopting company

A company that copies EAH and installs it in its own enterprise. On GHEC or GHES, with or without Enterprise Managed Users.

- Goals: get a working, governed marketplace by configuration, without forking the code.
- Tasks: copy the repositories, fill in the configuration file, register and install the Apps, choose runners, optionally configure audit streaming and a sandbox.
- Access: the enterprise owner and platform administrator roles above, in their own enterprise.
- Requirements: FR-031 to FR-033, NFR-003, NFR-004.

## AI coding agents (not a persona)

An AI coding agent is a tool a persona uses, not a persona of its own. It acts with the identity and permissions of the human who runs it, or read-only (NFR-021). It can help every persona above, mainly the adopting company and the platform administrator (FR-034 to FR-036). It is never an approver.
