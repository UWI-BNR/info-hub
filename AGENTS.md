# Working with agents on the BNR Info-Hub

These instructions apply throughout this repository. They guide conduct. They do
not grant access or enforce isolation.

## Start or resume a task

- Read [the project guiderails](docs/bnr-refit-project-guiderails.md) before
  proposing or changing implementation. Check the current README, relevant
  manual pages and source. Resolve conflicting instructions before proceeding.
- Verify the repository, current remote main, task branch and open pull request.
  On a workstation, also inspect the active branch and local changes.
- Establish the agreed outcome, files in scope and acceptance checks. When
  switching tasks, leave a short checkpoint with the branch, commit, tests
  completed, decisions outstanding and next human action. Resume from evidence.

## Work within the agreed scope

- Use one focused branch from current main for each independent change. Continue
  corrections on the same branch. Commit only the intended files. Open a draft
  pull request with the scope, checks, limitations and review instructions.
- For documentation work, preserve working processes. Record possible system
  improvements separately. Do not change analysis, configuration, dependencies,
  release files or deployment workflows as part of a documentation edit.
- Use plain language and simple, readable code. Keep Stata responsible for core
  calculations. Preserve the separation between computation and presentation.
  Consider Operations Manual implications for any proposed new pathway.
- Check responsibility and timing in Operations, execution and recovery in
  Technical, and interpretation in Public Methods. Link to the relevant procedure
  instead of reproducing it. Correct sources and regenerate derived material.
- Protect local work, including untracked files. Stop if a change would overwrite
  it or if the branch or commit differs from the agreed target. Never discard,
  stash, force-push or rewrite someone else's work to make a check pass.

## Test safely

- Use only public material or synthetic fixtures in an isolated test workspace.
  Never access operational data, private logs, credentials, live REDCap, personal
  startup files or private staging areas. Keep sensitive details out of Git,
  pull requests, screenshots and chat.
- A local agent needs independently enforced access limits before execution.
  A second checkout, Python environment or Stata executable alone is insufficient.
  Do not run workstation setup, analytical or release commands during this pilot.
- Within an approved test plan, run checks, inspect failures, correct in-scope
  sources and repeat. Stop at the agreed limit, on a repeated unexplained failure,
  or when a fix needs wider access or a methodological decision. Never weaken a
  check to pass it. Distinguish tests run from those awaiting local verification.

## Hand back to the reviewer

- Report the exact commit, changed files, results and remaining checks. Obtain
  explicit human approval for the reviewed revision before merging through a
  pull request. New commits require renewed review. Do not enable automatic
  merging, bypass branch rules, push directly to main or trigger deployment.
- A merge to main starts the website workflow, including for documentation.
  After an authorised merge, verify the merged change and workflow outcome.
- Code review never authorises a surveillance release. Analytical review,
  disclosure decisions, approval, publication and live operations remain under
  authorised human control.
