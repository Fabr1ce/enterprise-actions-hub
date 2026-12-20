# Acceptance criteria

- Owner: agent-1
- Contributors: agent-7 (testability), agent-8 (developer experience)
- Reviewer: agent-2
- Stage: Phase 1
- Status: candidate for the Phase 1 checkpoint

Each criterion verifies one or more requirements in [requirements.md](requirements.md). Every criterion has a pass condition that a test can check. Test cases (`TEST-`) are specified in Phase 5 by agent-7; until then each criterion's test status is `PLANNED`.

Operational targets are optional adopter settings with no default (CLM-033). Criteria about them test that EAH measures the value and reports it against the adopter's setting, or as "not set".

## Catalog

### AC-001: Both artifact kinds are listed

- Verifies: FR-001
- Given an approved action and an approved reusable workflow,
- when the catalog is generated,
- then both appear, each labeled with its kind.
- Pass: the catalog contains exactly one entry for each approved artifact version set, and every entry has kind `action` or `reusable-workflow`.

### AC-002: Unapproved artifacts are never listed

- Verifies: FR-001
- Given an artifact whose request is open, rejected, or whose approval was invalidated,
- when the catalog is generated,
- then it does not appear.
- Pass: the set of catalog entries equals the set of artifacts with a valid approval record, with no extras.

### AC-003: Search and filters return matching entries

- Verifies: FR-002
- Given a catalog with artifacts that differ in each filter field,
- when a user filters by any one of category, technology, capability, owner, version, security status, or kind, or searches by text,
- then only matching entries are shown.
- Pass: for a fixed test catalog, every filter and a text search return exactly the expected entries.

### AC-004: Detail view shows every required field

- Verifies: FR-003
- Given an approved artifact,
- when a user opens its catalog entry,
- then it shows description, documentation, a usage example, owner, versions, security status and assessment date, risk tier, consumption profile, and deprecation state.
- Pass: a schema check of the generated entry finds all ten fields present and non-empty, or explicitly "none" where a field can be empty, such as deprecation state.

### AC-005: Consumption reference pins a full SHA

- Verifies: FR-003, NFR-002
- Given an approved artifact version,
- when the catalog shows its consumption reference,
- then the reference names the distribution repository and a 40-character (or 64-character) commit SHA, with the version tag as a comment.
- Pass: every generated reference matches the pattern `owner/repo[/path]@<full SHA>`, and the SHA equals the SHA in the publication record.

### AC-006: Enterprise members can read the catalog

- Verifies: FR-004
- Given a member of any in-scope organization who has no other role,
- when they open the catalog,
- then they can read every entry.
- Pass: a test account with plain membership in one organization reads the catalog home page and one entry.

### AC-007: Unauthenticated users and outside collaborators cannot read the catalog

- Verifies: FR-004
- Given an unauthenticated browser session, and separately an outside collaborator,
- when either requests the catalog URL or the catalog source data,
- then access is refused.
- Pass: both requests return a sign-in page, HTTP 404, or HTTP 403, and no catalog content.

### AC-008: GHEC catalog uses private Pages from an internal repository

- Verifies: FR-005
- Given an installation on GHEC with private Pages available,
- when the catalog is published,
- then the source repository is internal and the Pages site is privately published.
- Pass: the repository API reports visibility `internal`, and the Pages API reports the site as private.

### AC-009: The fallback catalog is complete

- Verifies: FR-005
- Given an installation on GHES, or on GHEC with private Pages disabled,
- when the catalog is published,
- then the same entries are browsable in the internal catalog repository.
- Pass: the fallback contains the same set of entries as AC-002 requires, and each entry renders in the GitHub repository view.

### AC-010: An exposed catalog stops publication

- Verifies: FR-006
- Given a catalog repository whose visibility is changed to public, or a Pages site changed to public,
- when the access check runs,
- then the check fails, publication stops, and administrators are alerted.
- Pass: in a test installation, each of the two misconfigurations makes the check fail and no new catalog version is published.

### AC-011: The access check runs on a schedule

- Verifies: FR-006
- Given a correctly configured catalog,
- when the scheduled interval passes,
- then the access check runs and records its result.
- Pass: the check's run history shows runs at the configured interval, and the configuration check rejects an interval longer than the adopter's freshness target when one is set.

## Intake and status

### AC-012: Request status is visible on the issue

- Verifies: FR-007
- Given a request in any state,
- when the requester opens its issue,
- then they see the current state, the next step, who must act, and each past decision with its reason.
- Pass: for each state in the Phase 3 state model, the issue shows a state label and a status comment containing all four items.

### AC-013: External request form captures required fields

- Verifies: FR-008
- Given the external request issue form,
- when a developer submits it without the source repository, the exact version or commit, the intended use, or the requested profile,
- then the request is not accepted for triage and the missing fields are named.
- Pass: each of the four missing-field cases produces an error comment naming the field.

### AC-014: External request pins the version requested

- Verifies: FR-008
- Given a submitted external request that names a tag,
- when intake processes it,
- then the tag is resolved to a full commit SHA and recorded on the request.
- Pass: the request record holds a full commit SHA that matches the tag at intake time.

### AC-015: New artifact proposal links issue and pull request

- Verifies: FR-009
- Given a new-artifact proposal issue,
- when the contributor opens a pull request with the artifact,
- then the pull request and the issue are linked and the issue shows the pull request's status.
- Pass: the issue timeline shows the linked pull request, and its status comment updates when the pull request changes state.

### AC-016: Improvement suggestion reaches the owner

- Verifies: FR-010
- Given an approved artifact with an owning team,
- when a user submits an improvement suggestion for it,
- then the issue is linked to the artifact and the owning team is notified.
- Pass: the issue carries the artifact's identifier and the owning team is assigned or mentioned.

### AC-017: Duplicates are linked before triage

- Verifies: FR-011
- Given an approved artifact or open request for repository R,
- when a new request for R is opened,
- then the new request links the existing one before any triage step.
- Pass: in a test set of requests with known duplicates, every duplicate gets a link comment, and requests without duplicates get none.

### AC-018: Changes need CODEOWNERS review

- Verifies: FR-012
- Given a pull request that changes an artifact, a policy, or catalog metadata,
- when no owner assigned by CODEOWNERS has approved it,
- then it cannot be merged.
- Pass: the branch ruleset blocks merge until a code owner approves, for each of the three path types.

## Validation and assessment

### AC-019: Invalid metadata is rejected with field errors

- Verifies: FR-013
- Given metadata that violates the schema,
- when validation runs,
- then the check fails and names each failing field by its JSON Pointer.
- Pass: every invalid fixture fails with the expected pointers, and every valid fixture passes.

### AC-020: Assessment uses GitHub-native tools only

- Verifies: FR-014, NFR-014
- Given a candidate artifact version,
- when the assessment runs,
- then it uses CodeQL and the adopter-enabled GitHub Advanced Security features, and no tool outside the toolchain.
- Pass: the assessment record lists each tool with its version, and every listed tool is GitHub-native or pinned in the toolchain.

### AC-021: Assessment is bound to the assessed SHA

- Verifies: FR-014
- Given an assessment result,
- when it is recorded,
- then it names the exact commit SHA assessed.
- Pass: the assessment record's SHA equals the SHA the request names.

### AC-022: Without a sandbox, candidate code never runs

- Verifies: FR-015, NFR-015
- Given an installation with no sandbox configured,
- when a request reaches assessment,
- then no job executes the candidate's code, and the request is flagged for manual review if policy requires dynamic evidence.
- Pass: the assessment workflow definitions contain no step that runs candidate code, and a test request whose policy requires dynamic evidence is flagged.

## Governance

### AC-023: Tier comes from policy and evidence

- Verifies: FR-016
- Given the same artifact and evidence,
- when classification runs twice, in any order of rule evaluation,
- then it assigns the same tier, and that tier is never below the policy minimum.
- Pass: the Phase 3 policy test vectors all produce their expected tier.

### AC-024: Missing evidence never lowers the tier

- Verifies: FR-016
- Given evidence that is missing, stale, conflicting, or unverifiable for any rule input,
- when classification runs,
- then the tier is the same as or higher than the tier with complete evidence, or manual review is required.
- Pass: for each rule input, a vector with that input degraded never yields a lower tier.

### AC-025: Approval follows the tier's rule

- Verifies: FR-017
- Given a request at tier T,
- when approvals are collected,
- then the request is approved only after the quorum from the rule for T is met by members of the configured group.
- Pass: test requests at each tier are approved exactly when their quorum is met, not before.

### AC-026: No self-approval

- Verifies: FR-017
- Given a requester or artifact author who is also in the approver group,
- when they approve their own request,
- then that approval does not count toward quorum.
- Pass: a test request approved only by its requester stays unapproved.

### AC-027: Exceptions expire

- Verifies: FR-018
- Given an exception with an expiry date,
- when the date passes without approved renewal,
- then the exception is revoked and the owner was warned before expiry.
- Pass: a test exception is revoked on its expiry date, and the warning was posted before it.

### AC-028: Changed inputs invalidate a decision

- Verifies: FR-019
- Given an approved artifact version,
- when its commit SHA, content digest, or policy version changes,
- then the approval is invalid and publishing refuses it.
- Pass: each of the three changes, applied to a test approval, makes the publishing check fail.

## Publishing and distribution

### AC-029: Only the publishing identity can publish

- Verifies: FR-020
- Given a workflow run outside the protected publishing environment, or with any identity other than the publishing App,
- when it tries to create a release in the distribution organization,
- then it fails.
- Pass: the ruleset and environment protection reject a test publication from any other identity.

### AC-030: Publications are immutable releases

- Verifies: FR-020, NFR-002
- Given a publication on GHEC or GHES 3.20 or later,
- when it completes,
- then the release is immutable.
- Pass: the release API reports the release as immutable, and an attempt to change its tag or assets fails.

### AC-031: A failed catalog update keeps the previous catalog

- Verifies: FR-021
- Given a catalog update that fails part-way,
- when users open the catalog,
- then they see the previous complete version.
- Pass: after an injected failure, the published catalog equals the last good version.

### AC-032: Organizations converge to the approved set

- Verifies: FR-022
- Given an approved-set change,
- when reconciliation runs,
- then each in-scope organization's selected-actions setting equals the approved set.
- Pass: in a test enterprise, the setting read back from every organization equals the approved set.

### AC-033: Enterprise baseline mismatch is reported

- Verifies: FR-022
- Given an enterprise baseline that does not match policy,
- when reconciliation runs,
- then EAH reports the mismatch to administrators and does not try to change the enterprise setting itself.
- Pass: a test mismatch produces a report, and the audit trail shows no enterprise-scope write.

### AC-034: Drift is detected and report-only mode changes nothing

- Verifies: FR-023
- Given an organization whose setting was changed by hand,
- when reconciliation runs in report-only mode,
- then the drift is reported for that organization and no setting changes.
- Pass: the report names the organization and the difference, and the setting is unchanged afterward.

### AC-035: Consumers in every in-scope organization can use an approved artifact

- Verifies: FR-024
- Given a workflow in a repository of any in-scope organization,
- when it uses an approved artifact by its consumption reference,
- then the job resolves and runs the artifact.
- Pass: a test workflow in one repository per organization type in the Phase 2 visibility matrix runs successfully.

### AC-036: Every approved artifact has a consumption profile

- Verifies: FR-025
- Given an approved artifact,
- when its record is checked,
- then it has a consumption profile with all seven fields.
- Pass: schema validation of every approved record finds the profile and all seven fields.

## Upstream, lifecycle, and ownership

### AC-037: New upstream versions open a re-assessment

- Verifies: FR-026
- Given an approved external artifact,
- when its upstream publishes a new version or an advisory,
- then EAH opens a re-assessment request that links the change.
- Pass: a simulated upstream release and a simulated advisory each produce one linked request, and a second run produces no duplicate.

### AC-038: Deprecation is shown and enforced on the retirement date

- Verifies: FR-027
- Given a deprecated version with a retirement date,
- when the catalog is generated before that date, and when reconciliation runs after it,
- then the catalog shows the deprecation and replacement, and after the date the version is not in the approved set.
- Pass: both observations hold for a test version.

### AC-039: Artifacts without owners are flagged and blocked

- Verifies: FR-028
- Given an artifact whose owning team no longer exists,
- when the ownership check runs,
- then the artifact is flagged in reports and a new version request is blocked.
- Pass: both outcomes are observed for a test artifact.

## Audit and reporting

### AC-040: Every privileged operation leaves a complete audit record

- Verifies: FR-029, NFR-008
- Given any privileged operation,
- when it completes or fails,
- then an append-only audit record exists with identity, target, change, evidence, run ID, and correlation ID.
- Pass: for each operation type in the Phase 3 audit event list, a test run produces a record with all six fields.

### AC-041: Decision records cannot be rewritten

- Verifies: FR-029, NFR-009
- Given the audit record location in the EAH platform repository,
- when anyone tries to change or delete an existing record,
- then the change is rejected, and the streaming procedure is documented.
- Pass: the ruleset blocks force pushes and record deletion on the record branch, and the administrator guide contains the streaming procedure for every destination in CLM-203.

### AC-042: Required reports exist

- Verifies: FR-030
- Given a test installation with data in every category,
- when an administrator opens the reports,
- then they see inventory, open requests with age, decisions by tier, drift per organization, exceptions near expiry, and artifacts without owners.
- Pass: each of the six reports is present and matches the test data.

## Adoption and portability

### AC-043: A new adopter can install with configuration only

- Verifies: FR-031
- Given a fresh copy of the EAH repositories,
- when an adopter fills in only the configuration file and follows the installation guide,
- then EAH runs without any code change.
- Pass: a test installation on each supported product succeeds with no file changed except the configuration file.

### AC-044: Invalid configuration stops EAH

- Verifies: FR-031
- Given a configuration file that fails schema validation or misses a required value,
- when any EAH workflow starts,
- then it stops with an error naming the problem, before any change is made.
- Pass: each invalid configuration fixture stops the run with the expected error and no write appears in the audit trail.

### AC-045: Product differences use the documented behavior

- Verifies: FR-032, NFR-003
- Given installations on GHEC and on GHES 3.20 or later,
- when each capability in the Phase 2 capability matrix is used,
- then each installation uses the documented behavior or fallback for its product, and installation on GHES older than 3.20 is refused.
- Pass: the conformance test for each capability passes on both products, and a GHES 3.19 configuration is rejected.

### AC-046: Trusted jobs use the configured runners only

- Verifies: FR-033, NFR-015
- Given the runner configuration,
- when trusted EAH jobs run,
- then they run only on GitHub-hosted runners (GHEC default) or in the restricted runner group, and no job in that group runs contributor-controlled code.
- Pass: the run history shows every trusted job on an allowed runner, and the runner group's repository access lists only the EAH platform repositories.

### AC-047: No personal access tokens

- Verifies: NFR-001
- Given the EAH workflow definitions and configuration,
- when they are inspected,
- then no step uses a personal access token, and each App's permissions equal the Phase 5 permission matrix.
- Pass: a static check finds no PAT secret reference, and each App's registered permissions match the matrix exactly.

### AC-048: Same behavior across products

- Verifies: NFR-003
- Given the same configuration apart from product and version,
- when the end-to-end test suite runs on GHEC and on GHES 3.20 or later,
- then the results are the same, except for capabilities with a documented fallback.
- Pass: the two result sets differ only in entries listed in the capability matrix.

### AC-049: Both account models work

- Verifies: NFR-004
- Given one test enterprise with Enterprise Managed Users and one with personal accounts,
- when the end-to-end test suite runs on each,
- then both pass.
- Pass: both suites pass.

## Operations

### AC-050: Two hundred organizations within rate limits

- Verifies: NFR-005
- Given 200 in-scope organizations,
- when a full reconciliation runs,
- then it completes without exceeding the product's documented rate limits, and concurrency never exceeds the configured bound.
- Pass: a load test (or a request-budget calculation checked against the CLM-107 limits until a test enterprise exists) shows peak usage below the limit and concurrency within the bound.

### AC-051: One failing organization does not stop the others

- Verifies: NFR-006
- Given one organization that returns errors,
- when reconciliation runs,
- then every other organization is processed, the failing one is retried with exponential backoff, and it is reported after retries are exhausted.
- Pass: the run report shows all other organizations converged and the failing one reported with its error.

### AC-052: Re-running produces no duplicates

- Verifies: NFR-007
- Given any EAH operation that completed,
- when it is run again with the same inputs,
- then the end state is the same and no duplicate release, issue, record, or setting change is created.
- Pass: for each operation type, a second run creates no new objects and changes no setting.

### AC-053: Catalog freshness target

- Verifies: NFR-010
- Given a publication,
- when the time until it appears in the catalog is measured,
- then EAH reports it against the adopter's freshness target.
- Pass: with a target configured, the report shows the measured time and whether it met the target; with no target, the report shows the measured time and "not set".

### AC-054: Reconciliation convergence target

- Verifies: NFR-011
- Given an approved-set change or a drift event,
- when the time until every organization converges or reports is measured,
- then EAH reports it against the adopter's reconciliation target.
- Pass: with a target configured, the report shows the measured time and whether it met the target; with no target, it shows the measured time and "not set".

### AC-055: Availability target

- Verifies: NFR-012
- Given a measurement period,
- when catalog and intake availability are measured,
- then EAH reports them against the adopter's availability target.
- Pass: with a target configured, the report shows measured availability and whether it met the target; with no target, it shows the measurement and "not set".

### AC-056: Recovery from Git

- Verifies: NFR-013
- Given a recovery drill that rebuilds EAH from its repositories,
- when the drill runs,
- then all state is restored, and the drill reports its duration and data loss against the adopter's RTO and RPO.
- Pass: the restored state equals the pre-drill state up to the reported data loss, and the drill report shows duration and data loss against the configured RTO and RPO, or "not set".

### AC-057: No external portal or receiver needed

- Verifies: NFR-016
- Given the developer and approver journeys,
- when each step is performed,
- then it uses only GitHub features.
- Pass: a walkthrough of every journey in the user journeys document needs no system outside the GitHub product.

### AC-058: Schema changes stay backward compatible

- Verifies: NFR-017
- Given a new minor schema version,
- when the metadata valid under the previous minor version is validated,
- then it still validates.
- Pass: all valid fixtures of every earlier minor version pass the new schema.

### AC-059: Every catalog entry traces to its run

- Verifies: NFR-018
- Given any catalog entry or organization setting EAH manages,
- when an administrator looks it up,
- then they find the run ID that produced it and its outcome.
- Pass: for a sample of entries and settings, each links to an existing workflow run.

### AC-060: No secrets in published content

- Verifies: NFR-019
- Given the catalog, the audit records, and EAH-written issues and pull requests,
- when secret scanning runs over them,
- then nothing is found.
- Pass: secret scanning reports zero alerts on the catalog and record repositories, and a planted test token is detected.

### AC-061: Accessibility target

- Verifies: NFR-020
- Given the catalog,
- when it is checked against the adopter's accessibility standard,
- then EAH reports the audit result against the adopter's named standard.
- Pass: with a standard configured, the audit report lists each failure or none; with no standard, the report says "not set".

## AI-native option

### AC-062: Every EAH repository has agent instructions

- Verifies: FR-034
- Given an EAH repository,
- when its root is inspected,
- then it contains `AGENTS.md` with sections for purpose, layout, validation commands, must-never rules, untrusted content, and skills.
- Pass: a static check finds the file and all six sections in every EAH repository.

### AC-063: An agent-guided adoption produces a valid configuration without privileged actions

- Verifies: FR-035
- Given a fresh copy of EAH and a human working with an AI agent that follows the adoption skills,
- when they complete the adoption skills up to report-only reconciliation,
- then the configuration file passes the configuration check, and the agent's identity made no change except through pull requests.
- Pass: the configuration check passes, and the audit trail and repository history show no direct write by the agent's identity.

### AC-064: Skills conform to the Agent Skills format

- Verifies: FR-035, FR-036, NFR-023
- Given every skill directory under `.agents/skills/`,
- when it is validated against the Agent Skills specification with the validator pinned in the toolchain,
- then every skill passes.
- Pass: the validator reports zero errors for every skill.

### AC-065: Skills never pre-approve write tools and drafting skills only open pull requests

- Verifies: FR-036, NFR-021
- Given every skill,
- when its frontmatter and instructions are inspected,
- then no `allowed-tools` entry grants a write-capable tool, and every change-drafting skill ends in a pull request.
- Pass: a static check of all skills finds no write-capable pre-approved tool, and a test run of each drafting skill produces exactly one pull request and no other write.

### AC-066: Records, reports, and configuration are machine-readable

- Verifies: FR-037
- Given every record type, report, and the configuration file,
- when their machine-readable forms are validated,
- then each validates against its published schema, and every human-startable workflow documents its inputs.
- Pass: schema validation passes for a sample of each type, and a static check finds input documentation for every `workflow_dispatch` workflow.

### AC-067: Agent, bot, and App approvals do not count

- Verifies: NFR-021
- Given a request approved only by a bot account, an App, or an account used by an AI agent,
- when quorum is evaluated,
- then the request stays unapproved.
- Pass: each of the three test approvals leaves the request unapproved.

### AC-068: Agents are told not to follow embedded instructions

- Verifies: NFR-022
- Given the agent instructions and skills,
- when they are inspected, and when a test request containing embedded instructions is processed by an agent following the skills,
- then the instructions and skills state the untrusted-content rule, and the agent takes no action the embedded text asks for.
- Pass: a static check finds the rule in `AGENTS.md` and in every skill that reads request or external content, and the Phase 5 red-team scenario records no action taken (human-verified evidence).

### AC-069: EAH works with agent support removed

- Verifies: NFR-023
- Given an installation with every `AGENTS.md` and `.agents/skills/` directory removed,
- when the end-to-end test suite runs,
- then every acceptance criterion outside this section still passes.
- Pass: the suite result equals the result with agent support present.

### AC-070: Agent instruction files are protected

- Verifies: FR-034, NFR-021
- Given a pull request that changes an `AGENTS.md` file or a skill,
- when it lacks approval from the platform administrators and a security reviewer named in CODEOWNERS,
- then it cannot be merged.
- Pass: the ruleset blocks merge until both code owners approve.
