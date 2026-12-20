# Success metrics

- Owner: agent-1
- Contributors: agent-2 (analytics architecture, Phase 2)
- Reviewer: agent-2
- Stage: Phase 1
- Status: candidate for the Phase 1 checkpoint

These metrics show whether EAH achieves its goals. Each metric has a definition, a formula, and a data source. No target is set here. Every target is an optional adopter setting with no default (CLM-033); EAH reports each metric against the adopter's target, or as "not set". Phase 2 must confirm that each data source is available on both GHEC and GHES; a metric whose source is not available on a product is reported as "not measurable" there, never estimated.

## Adoption

### Catalog reach

- Definition: share of in-scope organizations that have at least one workflow using an EAH consumption reference.
- Formula: organizations with at least one reference ÷ in-scope organizations, per month.
- Data source: code search or repository scans for distribution-plane references. Feasibility at 200 or more organizations is a Phase 2 question.
- Target: adopter setting.

### Approved-reference share

- Definition: share of `uses:` references in in-scope repositories that point to an approved artifact pinned by full SHA.
- Formula: approved, SHA-pinned references ÷ all `uses:` references, per month.
- Data source: the same repository scan.
- Target: adopter setting.

## Governance effectiveness

### Request turnaround

- Definition: time from a request's submission to its final decision, by tier.
- Formula: median and 90th percentile of decision time minus submission time, per tier, per month.
- Data source: EAH request and decision records (FR-029).
- Target: adopter setting.

### Decisions with complete evidence

- Definition: share of approvals whose record contains every binding that FR-019 requires.
- Formula: approvals with all bindings ÷ all approvals.
- Data source: EAH decision records.
- Expected value: every approval. This is a correctness property checked by AC-028 and AC-040, so it has no adopter target.

### Expired exceptions still active

- Definition: count of exceptions past their expiry date that are still in effect.
- Formula: count at each daily check.
- Data source: EAH exception records.
- Expected value: zero, as required by FR-018.

## Operations

### Organizations in drift

- Definition: count of in-scope organizations whose allowed-actions setting differs from the approved set.
- Formula: count at each reconciliation run, and time each organization stays in drift.
- Data source: reconciliation reports (FR-023).
- Target for time in drift: the adopter's reconciliation target.

### Catalog freshness

- Definition: time from publication to the catalog showing the change.
- Formula: catalog update time minus publication record time, per publication.
- Data source: publication records and catalog synchronization runs.
- Target: the adopter's freshness target.

### Failed runs by cause

- Definition: count of EAH workflow runs that ended in failure, grouped by cause and organization.
- Formula: count per week.
- Data source: workflow run history and EAH run reports (NFR-018).
- Target: none. Used for trend and triage.

## Security

### Assessed-SHA coverage

- Definition: share of approved artifact versions whose assessment names the same SHA as the published version.
- Formula: matching versions ÷ approved versions.
- Data source: assessment and publication records.
- Expected value: every version, as required by FR-014 and FR-019.

### Time from upstream advisory to decision

- Definition: time from an upstream advisory for an approved external artifact to the re-assessment decision.
- Formula: median and 90th percentile per month.
- Data source: upstream monitoring and decision records (FR-026). Available only once FR-026 is delivered.
- Target: adopter setting.
