# Validation toolchain

- Owner: agent-7 (Quality and Reliability Architect)
- Reviewer: agent-2
- Stage: bootstrap draft, refined every stage through change control
- Status: candidate for the Phase 0 checkpoint

This file is the only place where validation tools are selected, pinned, replaced, installed, configured, and invoked. `specs/data/versioning-strategy.md` covers data and schema compatibility only and does not choose tool versions.

A validation result counts as evidence only when it was produced by a tool listed here, at the pinned version, through `tools/validate/run_check.py`, which writes one `EVID-` run record per run.

## Install

Everything installs inside the workspace. Nothing installs globally or with elevated rights. Installed files are gitignored (`.venv/`, `node_modules/`). Lock and pin files are committed.

```sh
# Python validators (Python 3.10 or later)
python3 -m venv .venv
.venv/bin/pip install pip==24.3.1
.venv/bin/pip install -r tools/requirements.txt

# lychee: pinned release binary, verified by SHA-256 before use
mkdir -p .venv/opt/lychee && cd .venv/opt/lychee
curl -sSLo lychee.tar.gz https://github.com/lycheeverse/lychee/releases/download/lychee-v0.24.2/lychee-x86_64-unknown-linux-gnu.tar.gz
echo "1f4e0ef7f6554a6ed33dd7ac144fb2e1bbed98598e7af973042fc5cd43951c9a  lychee.tar.gz" | sha256sum -c -
tar xzf lychee.tar.gz && cd - && ln -sf ../opt/lychee/lychee-x86_64-unknown-linux-gnu/lychee .venv/bin/lychee

# mermaid-cli with a local headless browser cache
export PUPPETEER_CACHE_DIR="$PWD/.venv/opt/puppeteer"
(cd tools/mermaid && npm ci && npx --no-install puppeteer browsers install chrome-headless-shell)
```

## Pinned tools

| Check | Tool and pinned version | Trusted source | Pin file | Config |
|---|---|---|---|---|
| Strict YAML loading | `ruamel.yaml` 0.19.1, YAML 1.2 core schema, pure-Python mode | PyPI | `tools/requirements.txt`, `tools/requirements.lock.txt` | `tools/validate/strict_yaml.py` |
| JSON Schema metaschema | `check-jsonschema` 0.38.2 | PyPI | `tools/requirements.txt` | none |
| JSON Schema fixtures and sidecars | `jsonschema` 4.26.0 (`Draft202012Validator`) | PyPI | `tools/requirements.txt` | `tools/validate/schema_fixtures.py` |
| Validator unit tests | `pytest` 9.2.0 | PyPI | `tools/requirements.txt` | `pytest.ini` |
| Internal links and anchors | `lychee` 0.24.2, x86_64 Linux GNU build | GitHub release `lycheeverse/lychee` tag `lychee-v0.24.2` | archive SHA-256 `1f4e0ef7f6554a6ed33dd7ac144fb2e1bbed98598e7af973042fc5cd43951c9a` | offline mode, fragments on |
| Mermaid rendering | `@mermaid-js/mermaid-cli` 12.2.0 with puppeteer 25.19.0 and chrome-headless-shell 158.0.8127.88 | npm registry, Chrome for Testing | `tools/mermaid/package.json`, `tools/mermaid/package-lock.json` (npm integrity hashes) | `tools/validate/mermaid_check.py` |
| Cross-specification consistency | `tools/validate/consistency.py` v1 | this repository | committed source and tests | none |
| Policy rules and test vectors | Not selected | Phase 3 | Phase 3 | Phase 3 |

The Python pins are exact versions. `tools/requirements.lock.txt` records the full resolved set from `pip freeze`. Package hashes are not pinned yet. RISK-500 tracks that gap.

## Checks and exact invocations

Run every command from the workspace root. `run_check.py` sets `PYTHONPATH=tools` and `PUPPETEER_CACHE_DIR`, captures output, probes the tool version, and writes the run record.

```sh
PYTHONPATH=tools .venv/bin/python -m validate.run_check <check> --stage <stage>
```

| Check name | Command run by `run_check.py` | Pass means |
|---|---|---|
| `validator-unit-tests` | `.venv/bin/pytest -q -p no:randomly` | Every loader, fixture-runner, and consistency-checker test passes, including the failing-fixture tests. |
| `schema-metaschema` | `.venv/bin/check-jsonschema --check-metaschema specs/data/schemas/*.schema.json` | Every schema is valid against its declared metaschema. This is a second, independent validator. |
| `schema-fixtures` | `.venv/bin/python -m validate.schema_fixtures specs/data/schemas` | Every schema declares draft 2020-12 and an `$id`. Every valid fixture passes. Every invalid fixture fails with exactly one error at the sidecar's JSON Pointer and keyword. |
| `internal-links` | `.venv/bin/lychee --offline --include-fragments --no-progress <tracked *.md>` | Every relative link and anchor resolves. External URLs are excluded in offline mode. |
| `mermaid` | `.venv/bin/python -m validate.mermaid_check` | Every fenced `mermaid` block in tracked Markdown renders. Exit 77 records `blocked`. |
| `consistency` | `.venv/bin/python -m validate.consistency .` | All consistency checks report PASS or N/A. |

### Strict YAML rules

YAML files are parsed as YAML 1.2 with the core schema before any JSON Schema validation. The loader rejects:

- more or fewer than one document,
- duplicate mapping keys,
- anchors and aliases,
- merge keys (`<<`),
- explicit tags of any kind, including standard ones such as `!!str`.

Timestamps stay strings, so schemas check their format with patterns. Schemas do not rely on the JSON Schema `format` keyword, because `jsonschema` skips format checks silently when optional packages are missing.

### What the consistency checker verifies

| Check | Verifies |
|---|---|
| `records` | Every tracked YAML file loads strictly. Program status, registries, claim register, run records, manifests, and approval records validate against their schemas. |
| `registry` | Every tracked file is covered by `specs/artifact-registry.yaml`. Registered artifacts exist and planned ones do not. Stage order holds, placeholders name a final owner and phase, owners do not review themselves, completed stages have no planned artifacts, and no artifact stays `draft` while its stage awaits a checkpoint. |
| `ids` | Identifiers use registered prefixes and at least three digits. Each is defined exactly once, inside an allocated range whose owner matches the defining owner. References resolve to a definition or a reservation. Ranges do not overlap. |
| `claims` | Claim state and decision status stay separate. `GIVEN` cites human instructions. `VERIFIED` documentation sources carry retrieval date, product, version, and digest. `OPEN` claims link an `OQ-` and `ASSUMED` claims link an `ASM-`. Unresolved blocking claims appear in the program-status blockers. |
| `evidence` | Run record file names match their IDs. Output digests match. Manifests reference existing runs from their own stage and tree. Check status matches the latest run. Gaps cover every blocked or not-applicable check. The aggregate result is derived, not chosen. The manifest for the gate-relevant stage matches the current tree. |
| `gates` | `next_permitted_action` never skips a checkpoint or gate. Phase 0 needs a passing bootstrap manifest. Phases 1 to 7 need a human approval record for the previous stage. `SPEC-GO` and implementation authorization need their records. Approval lineage and commits resolve. |
| `agents-md` | `AGENTS.md` contains every required section. |
| `workflows` | The registry holds exactly the fourteen workflow documents, one shared lifecycle and thirteen required workflows, with their exact names. |
| `secrets` | No tracked file contains a GitHub token, private key header, or AWS access key pattern. |
| `permission-mapping` | N/A before Phase 2. Agent 7 must implement it before the Phase 2 checkpoint. |

The tree digest is SHA-256 over every tracked or untracked-but-not-ignored file path and content hash, excluding `specs/evidence/`. Adding evidence therefore does not make earlier runs stale, but any other change does.

## Evidence sequence for a stage

`tools/validate/record_stage.py` runs this sequence:

1. Run each applicable check except `consistency` through `run_check.py`.
2. Build the manifest with `validate.build_manifest`, listing those checks and any not-applicable checks with reasons.
3. Run `consistency`, which validates the manifest.
4. Rebuild the manifest so it references that consistency run. The tree digest is unchanged, because evidence is excluded.
5. Run `consistency` once more as the final verification. This run is recorded as its own `EVID-` record and checks the final manifest.
6. Commit.

The consistency run cited in the manifest checked the manifest before the manifest cited it. The final verification run closes that gap. Each run still gets its own record.

## External and volatile evidence

External links and official documentation change over time, so they are captured as dated evidence, not as deterministic link results. Each source records URL, retrieval timestamp, applicable product and version, and the SHA-256 digest of the retrieved content, in the claim register and the discovery report. Retrieved pages are not committed, for licensing reasons. Only digests and short excerpts are committed.

## Update procedure

1. Propose the new version in a change record with the reason and changelog link.
2. Update the pin file and this document in the same commit.
3. Rerun every check and confirm that the failing-fixture tests still fail for the expected reason.
4. Reapproval follows the change-control rules in `AGENTS.md`.

## Known gaps

- No Markdown style linter is selected. The v5 prompt does not require one. Deferred and non-blocking.
- No policy engine is selected. It is chosen in Phase 3 by agent-4 and pinned here.
- The `permission-mapping` check is not implemented. It is required before the Phase 2 checkpoint.
- Python dependency hashes are not pinned (RISK-500).
- `mermaid_check.py` starts headless Chrome with `--no-sandbox`, because the agent sandbox lacks Chrome's sandbox features. Only first-party diagram text is rendered.
