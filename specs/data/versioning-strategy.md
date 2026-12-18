# Data and schema versioning strategy

- Owner: agent-5 (Data Architect)
- Reviewer: agent-6
- Stage: bootstrap (initial). Phase 3 expands it for product data contracts.
- Status: candidate for the Phase 0 checkpoint

This document covers data formats, schema identity, and compatibility. Validation tools and their versions are chosen only in [`specs/toolchain.md`](../toolchain.md).

## Formats

- Records are YAML 1.2 files that use the core schema, with exactly one document per file.
- Anchors, aliases, merge keys, explicit tags, and duplicate keys are forbidden. The strict loader rejects them before any schema validation.
- Schemas are JSON Schema draft 2020-12. Each declares `"$schema": "https://json-schema.org/draft/2020-12/schema"`.
- Timestamps are UTC strings in the form `YYYY-MM-DDThh:mm:ssZ`, optionally with fractional seconds. Schemas check them with a `pattern`.
- Content digests are written as `sha256:<64 lowercase hex>`.
- Git commit SHAs are 40-hex (SHA-1 object format) or 64-hex (SHA-256 object format).

## Schema identity

- Every schema has an `$id` of the form `urn:eah:spec:schema:<name>:<major>`, for example `urn:eah:spec:schema:checkpoint-record:1`.
- Every record carries `schema_version` (an integer equal to the schema's major version) and `record_type` (equal to `<name>`).
- Schema files are named `specs/data/schemas/<name>.schema.json`.

## Fixtures and expectations

Each schema has fixtures under `specs/data/schemas/fixtures/<name>/`:

- `valid/` holds at least one record that must validate with zero errors.
- `invalid/` holds at least one record that must fail with exactly one error.
- Each invalid fixture has a sidecar `<fixture>.expect.yaml` with exactly four keys:
  - `schema_id`: the schema `$id`.
  - `json_pointer`: the instance location of the error (RFC 6901, where `""` is the document root).
  - `keyword`: the failing JSON Schema keyword.
  - `rationale`: why the record must be rejected.

A run fails when an invalid fixture passes, fails at a different location or keyword, or fails with more than one error.

## Compatibility rules

| Change | Classification | Required action |
|---|---|---|
| Add an optional property | Minor, backward compatible | Same `$id`. Add a valid fixture that uses the property. |
| Tighten a constraint, add a required property, remove or rename a property, or change a type or enum | Major, breaking | New `$id` major, new `schema_version`, migration note, and reapproval of the affected stage |
| Change only descriptions | Editorial | Same `$id`. No fixture change. |

Records are append-only history. A breaking schema change never rewrites existing approved records. New records use the new major version. Old records stay valid against the old major version, which is kept alongside the new one.

## Bootstrap schemas

| Schema | Purpose | Required by |
|---|---|---|
| `checkpoint-record` | Human checkpoint and gate decisions under `specs/approvals/` | v5 master prompt |
| `evidence-manifest` | Aggregate stage manifest under `specs/evidence/manifests/` | v5 master prompt |
| `evidence-record` | One `EVID-` record per validation run under `specs/evidence/runs/` | PROPOSED addition |
| `program-status` | `specs/program-status.yaml` | PROPOSED addition |
| `artifact-registry` | `specs/artifact-registry.yaml` | PROPOSED addition |
| `id-registry` | `specs/id-registry.yaml` | PROPOSED addition |
| `claim-register` | `specs/claim-register.yaml` | PROPOSED addition |

The PROPOSED schemas make machine-readable artifacts that v5 already requires checkable. CLM-300 records them for a decision at the Phase 0 checkpoint.

## Deferred to Phase 3

- Product entity schemas, including AutomationArtifact, ConsumptionProfile, and the others listed in `AGENTS.md`.
- The canonical request state model in `specs/data/request-state-model.md`.
- Event contracts and source-of-truth rules.
