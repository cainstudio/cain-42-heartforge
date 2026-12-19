# GitHub Publication Runbook

1. `git remote -v` — confirm intended repo.
2. `git branch --show-current` — confirm intended branch.
3. `git status --short` — review working tree.
4. `git add <intended files only>` and `git diff --cached --name-only`.
5. `git commit -m "..."`
6. `git push origin <branch>`
7. `git ls-remote origin refs/heads/<branch>` — capture remote HEAD.
8. Compare local `git rev-parse HEAD` to remote HEAD.
9. `curl -sI https://github.com/cainstudio/cain-42-heartforge/tree/<branch>` (expect 200).
10. Generate file links as `https://github.com/cainstudio/cain-42-heartforge/blob/<branch>/<path>`.
11. If any step fails: report PUBLICATION_FAILED; do not claim success.
