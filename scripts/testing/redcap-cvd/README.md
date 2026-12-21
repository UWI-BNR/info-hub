# BNR CVD events | Isolated REDCap compatibility checks

Run this when a developer has changed a **TEST copy** of the events project.
It checks whether the reviewed operational extraction and preparation still work.
It does not run a monthly release, compute final rates, publish, write to REDCap
or give clearance to deploy. Never run it with a production credential.

## Before starting

Use the standard Windows info-hub checkout with its existing venv-info-hub,
Stata 19 with PyCap and a sibling info-hub-private folder. Save the dedicated
TEST token under private config, named redcap-test-token-<label>.txt. Pass only
the filename. Confirm TEST export rights and the exact title and PID. The API
needs project information, event and field metadata and record export rights.
Keep the test copy stable during extraction. Allow space for local copies.

## PowerShell

Use a clean tracked checkout. Unrelated untracked documents are ignored.
The offline test uses synthetic fixtures and mocked API, Git and Stata outputs.
The last line must confirm the offline tests passed. Intermediate messages
describe synthetic runs only.

~~~powershell
Set-Location 'C:\yoshimi-hot\output\analyse-bnr\info-hub'
$ErrorActionPreference = 'Stop'
$dir = '.\scripts\testing\redcap-cvd'
& .\venv-info-hub\Scripts\python.exe -B "$dir\test_validation.py"
if ($LASTEXITCODE -ne 0) { throw 'Offline tests failed' }

$test = & "$dir\run-validation.ps1" -ProjectId 1107 -ProjectName 'BNR-CVD_JC' -Period 202611 -TokenFile 'redcap-test-token-21dec2026.txt' -SourceCommit 05577a3
$reports = Join-Path $test 'reports'
Invoke-Item -LiteralPath $reports
Set-Clipboard -Value ('cd "' + $test.Replace('\','/') + '"')
~~~

The launcher returns the new private folder. It copies the validator, then reads
the specified Git commit, copies frozen history and searches for a verified
archived CSV and matching analytical inputs. Preflight requests project and
metadata only. Review return-1.txt before downloading records.

## Stata

Use a new disposable session with no open logs or unsaved work. Paste the copied
cd command and check pwd shows the timestamped private folder. Confirm Python
configuration with python query. Run one command at a time in that directory.
Wait for review between stages.

| Command | What to review | Return after local disclosure review |
|---|---|---|
| PowerShell preflight above | Project identity, both arms, metadata and archive coverage | return-1.txt |
| do "S1.do" | TEST keys, dates, receipt, CSV, Stata fields and archive differences | return-2.txt |
| do "S2.do" | Full exclusions, partial quarantine, retained and frozen counts | return-3.txt |
| do "S3.do" | Five analytical inputs, unique event IDs, columns and comparisons | return-4.txt and developer PDF |

Only S1 requests records. It checks identity before requesting recid and edate
without a date filter, then checks again before the normal filtered export.
The independent census includes out-of-window dates. It retains counts and a
local reconciliation digest. Visibility is limited to the TEST account.
Close the disposable session after use, including after an interruption.

## Results and recovery

- All outputs live under info-hub-private/testing/pid<PID>-<timestamp>.
  Only review files in reports for sharing. Never send detailed logs, worklists,
  credential files, private metadata or row-level data.
- STAGE COMPLETE means that stage ran. PARTIAL is expected until the final stage
  and remains if comparisons are unavailable or differences need review.
  Compare only the shared period. Edits and copy timing can explain differences.
  Review field meaning, missing codes and applicability with the developer.
  PASS covers these checks only, excluding Step 4, form behaviour and publication.
- On failure preserve the first safe error and any return-N-failed.txt.
  A failure before a stage starts may have no new file. Do not reuse stale
  evidence. Close Stata after interruption. Keep the folder for diagnosis.
  To inspect existing status without another export use PowerShell
  `& .\venv-info-hub\Scripts\python.exe -B "$test\validate.py" status`.
  A new preflight creates a fresh folder. Never bypass integrity checks.
- Record the reviewed conclusion in validation-history.md. Apply local private
  retention rules to the entire folder.

## Reusing the facility

Change the PID, title, completed YYYYMM and TEST filename together. The source
commit defaults to HEAD, or specify a reviewed ancestor. Both source and
facility commits are recorded. The validator checks Git blob IDs for the three
monthly do-files and quarantine helper. If changed, inspect paths, nested
calls, schemas, QA checks and fixtures before updating the list. The frozen
December 2023 v02 reference has 16,306 rows. Revisit that assertion if reissued.
The validator targets the existing two-arm CVD project at the BNR API endpoint.
The private wrappers temporarily redirect Stata globals. Never invoke copied
inner scripts directly. No local profile or operational source edits are needed.
