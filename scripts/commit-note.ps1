param(
  [Parameter(Mandatory = $true)]
  [string]$NoteDir,

  [Parameter(Mandatory = $true)]
  [string]$Message
)

$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$normalizedDir = $NoteDir.Replace("\", "/").Trim("/")

if (-not $normalizedDir.StartsWith("notes/")) {
  throw "NoteDir must be inside notes/ (e.g. notes/01-pull-up-bar). Got: $NoteDir"
}

$fullNoteDir = Join-Path $repoRoot $normalizedDir
if (-not (Test-Path $fullNoteDir)) {
  throw "Directory does not exist: $fullNoteDir"
}

$mutex = New-Object System.Threading.Mutex($false, "Global\buying-research-notes-git-lock")
$acquired = $false

try {
  try {
    $acquired = $mutex.WaitOne(180000)
  }
  catch [System.Threading.AbandonedMutexException] {
    $acquired = $true
  }

  if (-not $acquired) {
    throw "Timed out waiting for git mutex lock after 180s."
  }

  Set-Location $repoRoot

  git add -- $normalizedDir
  if ($LASTEXITCODE -ne 0) { throw "git add failed" }

  git diff --cached --quiet -- $normalizedDir
  if ($LASTEXITCODE -ne 0) {
    git commit -m $Message -- $normalizedDir
    if ($LASTEXITCODE -ne 0) { throw "git commit failed" }
  } else {
    Write-Output "No new staged changes in $normalizedDir; checking push status..."
  }

  $pushed = $false
  for ($attempt = 1; $attempt -le 4; $attempt++) {
    git push origin main
    if ($LASTEXITCODE -eq 0) {
      $pushed = $true
      break
    }

    Write-Output "git push attempt $attempt failed, trying rebase --autostash..."
    git pull --rebase --autostash origin main
    if ($LASTEXITCODE -ne 0) {
      git rebase --abort 2>$null
      throw "git pull --rebase --autostash failed on attempt $attempt"
    }

    Start-Sleep -Seconds (2 * $attempt)
  }

  if (-not $pushed) {
    throw "Failed to push to origin main after 4 attempts."
  }

  Write-Output "Successfully committed and pushed $normalizedDir to origin/main"
}
finally {
  if ($acquired) {
    $mutex.ReleaseMutex() | Out-Null
  }
  $mutex.Dispose()
}
