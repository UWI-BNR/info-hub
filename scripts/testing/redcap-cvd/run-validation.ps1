# Run in the standard BNR checkout. Emits one path for $test on success.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[1-9][0-9]{0,8}$')][string]$ProjectId,
    [Parameter(Mandatory)][string]$ProjectName,
    [Parameter(Mandatory)][ValidatePattern('^[0-9]{6}$')][string]$Period,
    [Parameter(Mandatory)][ValidatePattern('^redcap-test-token-[A-Za-z0-9_-]+\.txt$')][string]$TokenFile,
    [ValidatePattern('^[0-9a-fA-F]{7,40}$')][string]$SourceCommit
)
$ErrorActionPreference = 'Stop'
if ($ProjectId -eq '670') { throw 'Production project forbidden.' }
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$private = Join-Path (Split-Path -Parent $repo) 'info-hub-private'
$py = Join-Path $repo 'venv-info-hub\Scripts\python.exe'
if ((Split-Path -Leaf $repo) -ne 'info-hub' -or !(Test-Path -LiteralPath $py -PathType Leaf)) {
    throw 'Use the BNR info-hub checkout with its existing Python environment.'
}
if (!(Test-Path -LiteralPath $private -PathType Container)) { throw 'Missing private root.' }
$parent = Join-Path $private 'testing'
foreach ($dir in @($private, $parent)) {
    if ((Test-Path -LiteralPath $dir) -and ((Get-Item -LiteralPath $dir).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Linked private or testing directory. Stop for review.'
    }
}
if (!$SourceCommit) { $SourceCommit = 'HEAD' }
$sha = git --no-optional-locks -C $repo rev-parse --verify ($SourceCommit + '^{commit}')
if ($LASTEXITCODE -ne 0 -or $sha -notmatch '^[a-f0-9]{40}$') { throw 'Check source commit.' }
$run = Join-Path $parent ("pid$ProjectId-" + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $parent -Force | Out-Null
New-Item -ItemType Directory -Path $run | Out-Null
Write-Host "Private test folder: $run"
$scriptFile = Join-Path $run 'validate.py'
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'validate.py') -Destination $scriptFile
& $py -B $scriptFile prepare $ProjectId $ProjectName $TokenFile $sha $Period | Out-Host
if ($LASTEXITCODE -ne 0) { throw "Preflight stopped. Preserve the preceding error and $run" }
Write-Output $run
