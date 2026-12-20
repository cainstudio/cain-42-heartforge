# GitHub Publication Audit

## Date (UTC)
2026-12-19T04:38:25.425876+00:00

## Repository audited
- Directory: `/tmp/opencode/heartforge`
- Remote: `https://github.com/cainstudio/cain-42-heartforge.git` (fetch/push)
- Branch: `research/crypton-genesis-vii`
- Tracking: `origin/research/crypton-genesis-vii`
- Local HEAD: `3143a371a0e80496d24569aedfd26dd70638b293`
- Remote HEAD: `3143a371a0e80496d24569aedfd26dd70638b293`
- MATCH: YES
- Working tree at audit: had untracked Genesis XIII files (now committed/pushed).
- Repo visibility: public (HTTP 200). Research branch visible on GitHub (HTTP 200).
- Default branch: `main` (remote HEAD points to main).

## Claimed commits verification
- `134d875fc51ac741e84dca3810c20018f337c278` (Genesis XI): PRESENT on local+remote, ancestry confirmed.
- `2645cf09f44d00ffd51615305b84a6fc241150bf` (Genesis XII): PRESENT on local+remote.
- `805c281dddf2d53b5aac39f5fa523a65c7da640a` (Genesis XII forensic audit): PRESENT on local+remote.

## Diagnosis: why evidence may not be visible
1. **Default branch is `main`**, not `research/crypton-genesis-vii`. Users opening repo landing page see main, which lacks research evidence. (Most likely cause)
2. **Untracked files** existed locally (Genesis XIII artifacts) but were not committed/pushed until this audit. (Confirmed)
3. Links/reports sometimes referenced commits without emphasizing branch.
4. No evidence of wrong origin, wrong remote, detached HEAD, or push rejection for the claimed commits.

## Not observed
- No force-push.
- No detached HEAD.
- No credential exposure in this report.
- No silent push failure for verified commits.

## Remediation
- Committed and pushed previously untracked Genesis XIII artifacts.
- Added publication runbook and status JSON.
- Updated evidence index.
- Recommend: always share links with full branch path `/blob/research/crypton-genesis-vii/...`.
