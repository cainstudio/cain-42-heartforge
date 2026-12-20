# CAIN-42 Repository Forensic Baseline

- Generated (UTC): 2026-12-20T00:58:00Z
- Scope: **Publication/discoverability forensic baseline** (Phase 1). This is not scientific validation.
- Source of truth: live GitHub remote state inspected via GitHub API/git on 2026-12-20.

## Organization

- GitHub owner (user): `cainstudio` ("CAIN-42") — https://github.com/cainstudio
- Authenticated inspection: yes (read access via API; push capability exists but no merges performed).

## Repositories inspected (relevant)

### 1) cain-42-heartforge

- URL: https://github.com/cainstudio/cain-42-heartforge
- Visibility: public | Default branch: `main` | Archived: no | Releases: none | Tags: none
- Default-branch HEAD (verified remote): `ee2c1c9aeb0d391d8f6587dad6c079c6e6709b93` — "Docs: link main README to research evidence branch (discovery entry point)"

**Branches (remote, verified):**
| Branch | HEAD SHA |
|---|---|
| `main` (default) | `ee2c1c9aeb0d391d8f6587dad6c079c6e6709b93` |
| `research/crypton-genesis` | `d92b7d1b7e8b31f1238f2926f5d6527f14c7a4e4` |
| `research/crypton-genesis-iv` | `255904702335d4b3a1222371bf0b2a5f9a973a31` |
| `research/crypton-genesis-vi` | `8cdbdc2be56f557910f1d0ee2120d909f2a26b1d` |
| `research/crypton-genesis-vii` | `178b4422998b228ec95d7f4f483decdf685b3a67` |
| `research/integration-viii-evolution` | `850364a96bfb15d3c5c3c46fb5bbd2ae6f47c7c5` |

**Pull requests:**
| # | State | Title | Head -> Base | URL |
|---:|---|---|---|---|
| 1 | OPEN (not merged) | Research integration: CAIN-42/CRYPTON evidence, governance verifier, and unified index | `research/integration-viii-evolution` (`850364a`) -> `main` | https://github.com/cainstudio/cain-42-heartforge/pull/1 |

**Main contains (real, inspected):** tiny transformer/micrograd baseline, char data engine, controlled experiment loop (`recursive_improvement/experiment_loop.py`), program invention v2, smoke tests, evidence manifest/verifier, baseline run report. No CI workflows on default branch.

**Research/evidence locations:**
- On main: `EVIDENCE_INDEX.md`, `reports/baseline_run/*`, `reports/SYSTEM_AUDIT_2026-12-19.md` (referenced), README links to research branch.
- On `research/crypton-genesis-vii`: Genesis XI–XIII/XVI–XVIII/XXI evidence, CRYPTON toy-cipher artifacts, raw records, verifiers, historical `GITHUB_PUBLICATION_STATUS.json`.
- On `research/integration-viii-evolution` (PR #1 head): `CAIN42_RESEARCH_INDEX.md`, `CAIN42_PUBLICATION_STATUS.json`, `tools/validate_publication_status.py`, `CRYPTON/README.md`, `CRYPTON_*` docs, evolution VIII evidence, LSD reconciliation refs.

### 2) cain-42-rsi-x

- URL: https://github.com/cainstudio/cain-42-rsi-x
- Visibility: public | Default branch: `main` | Archived: no | Releases: none | Tags: none
- Default-branch HEAD (verified remote): `4d443f380f23ded0d206a48cffe9a691cac7385f` — "Publish RSI-X G0-G10 evidence package (experimental, locally verified)"

**Branches (remote, verified):**
| Branch | HEAD SHA |
|---|---|
| `main` (default) | `4d443f380f23ded0d206a48cffe9a691cac7385f` |
| `docs/unified-cain42-index-link` | `3b703ad19392ee63f88fdc4131a2af3e39971b5d` |
| `research/audit-and-c2plus` | `c430266acc117c82b399e3de457535a258ce2726` |
| `research/b731b1` | `1d79e9555eba4a4c04765d5da2c45fc6a90858aa` |
| `research/la90ab58-c5` | `51f7958cdb68e010ef821a1fea5794196700f3f2` |

**Pull requests:**
| # | State | Title | Head -> Base | URL |
|---:|---|---|---|---|
| 1 | OPEN (not merged) | Docs: cross-link RSI-X to unified CAIN-42 research index | `docs/unified-cain42-index-link` (`3b703ad`) -> `main` | https://github.com/cainstudio/cain-42-rsi-x/pull/1 |

**Main contains (real, inspected):** G0-G10 generation snapshots (config/evaluation/lineage/mechanism/policy/candidates/policy_search/selector_stats), experiments (compounding, second-order, transfer, inheritance, equal-compute, preregistrations, PS1 objective repair, campaign2), evidence index/README/status/architecture/roadmap. No CI workflows on default branch. No pytest tests collected on main.

## CRYPTON / KRYPTON discovery

- Org search (cainstudio public repos, name-matched): only `cain-42-heartforge` and `cain-42-rsi-x` match HEARTFORGE/RSI-X/CRYPTON patterns.
- **No separate CRYPTON/KRYPTON repository found.**
- CRYPTON evidence/material exists inside HEARTFORGE research branches (notably `research/crypton-genesis-vii` and PR #1 branch) and as `/root/cain-42-crypton-genesis` local workspace (not a git repo).
- Conclusion: CRYPTON is a subsystem/research track inside HEARTFORGE; a dedicated entry point inside HEARTFORGE is justified. A separate repo is **not** technically justified by current evidence (would duplicate provenance).

## Reconciled discrepancy (HEARTFORGE publication status)

The mission asked to reconcile:
- `3143a371a0e80496d24569aedfd26dd70638b293` (previously reported)
- `178b4422998b228ec95d7f4f483decdf685b3a67` (later branch listing)

**Finding (verified):** Both are real states of `research/crypton-genesis-vii`.
- The branch's historical `GITHUB_PUBLICATION_STATUS.json` (timestamp `2026-12-19T04:38:25.425876+00:00`) recorded `local_head=remote_head=3143a371...` and `publication_status: PUBLISHED_VERIFIED` at audit time.
- The **current live remote HEAD** of `research/crypton-genesis-vii` is `178b4422998b228ec95d7f4f483decdf685b3a67` ("Genesis XXI..." commit), verified via GitHub API on 2026-12-20.
- Explanation: the branch advanced after the earlier audit; the old status file captured the then-current HEAD. This is a stale-status-record issue, not evidence of missing remote publication.
- PR #1 publication status also notes a related reconciliation (2645cf09 vs 178b4422). 2645cf09 is present in ancestry/claimed commits.

**Status:** RECONCILED.

## Actual verification runs (this session)

| Check | Command | Result |
|---|---|---|
| HEARTFORGE main smoke tests | `python3 tests/test_smoke.py` (cwd: cain-42-heartforge@ee2c1c9) | **PASS 4/4** |
| RSI-X main pytest | `python3 -m pytest -q` (cwd: cain-42-rsi-x@4d443f3) | **NO TESTS RAN** (0 collected) |

Not run in this pass (but scripts exist): HEARTFORGE integration-branch `tools/validate_publication_status.py`, crypton verifiers, evolution_viii tests, LSD verifiers, RSI-X reproduction commands beyond file inspection. These must be run before claiming PASS for those components.

## Gaps / blockers (factual)

- HEARTFORGE research evidence is **not integrated into main**; PR #1 is open (merge requires authorized human control).
- RSI-X cross-link PR #1 is open (not merged).
- No CI workflows on default branches for publication/manifest/link validation.
- No releases/tags.
- No `CAIN42_PUBLICATION_STATUS.json` on HEARTFORGE main (exists on integration branch).
- **Second-order improvement / "improver improves the improver" / sustained recursive continuation:** NOT ESTABLISHED by current public evidence. RSI-X contains G0-G10 generational artifacts and some controls, but the mission's stricter claim requires preregistered, equal-resource, multi-generation, independent-evaluator evidence against the full arm set. Current status: EXPERIMENTAL / PARTIAL evidence; not a validated sustained second-order RSI claim.
- Independent external replication: NOT ESTABLISHED (0 verified).

## Evidence / artifact pointers

- This baseline JSON: `CAIN42_REPOSITORY_FORENSIC_BASELINE.json` (same directory)
- Existing HEARTFORGE integration PR: https://github.com/cainstudio/cain-42-heartforge/pull/1
- Existing RSI-X docs PR: https://github.com/cainstudio/cain-42-rsi-x/pull/1
- HEARTFORGE integration-branch publication status: `CAIN42_PUBLICATION_STATUS.json` on PR #1 branch
- HEARTFORGE integration-branch validator: `tools/validate_publication_status.py` on PR #1 branch
