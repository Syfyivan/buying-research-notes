param(
  [Parameter(Mandatory = $true)]
  [string]$NoteDir
)

$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$targetDir = if ([System.IO.Path]::IsPathRooted($NoteDir)) {
  (Resolve-Path $NoteDir).Path
} else {
  (Resolve-Path (Join-Path $repoRoot $NoteDir)).Path
}

$cardsDir = Join-Path $targetDir "cards"
$imagesDir = Join-Path $targetDir "images"

if (-not (Test-Path $cardsDir)) {
  throw "Cards directory not found: $cardsDir"
}
if (-not (Test-Path $imagesDir)) {
  New-Item -ItemType Directory -Path $imagesDir -Force | Out-Null
}

$browserCandidates = @(
  "C:\Program Files\Google\Chrome\Application\chrome.exe",
  "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
  "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
  "C:\Program Files\Microsoft\Edge\Application\msedge.exe"
)

$browser = $browserCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $browser) {
  throw "Neither Chrome nor Edge found on this machine."
}

$htmlFiles = Get-ChildItem -Path $cardsDir -Filter "*.html" | Sort-Object Name
if ($htmlFiles.Count -eq 0) {
  throw "No HTML card files found in $cardsDir"
}

foreach ($file in $htmlFiles) {
  $baseName = [System.IO.Path]::GetFileNameWithoutExtension($file.Name)
  $outPng = Join-Path $imagesDir "$baseName.png"
  $profileDir = Join-Path $env:TEMP ("xhs-card-profile-" + [guid]::NewGuid().ToString("N"))
  $fileUri = [System.Uri]::new($file.FullName).AbsoluteUri

  try {
    $args = @(
      "--headless=new",
      "--disable-gpu",
      "--no-first-run",
      "--no-default-browser-check",
      "--hide-scrollbars",
      "--allow-file-access-from-files",
      "--user-data-dir=$profileDir",
      "--window-size=540,720",
      "--force-device-scale-factor=2",
      "--virtual-time-budget=2000",
      "--screenshot=$outPng",
      $fileUri
    )

    $proc = Start-Process -FilePath $browser -ArgumentList $args -NoNewWindow -Wait -PassThru
    if ($proc.ExitCode -ne 0 -or -not (Test-Path $outPng)) {
      throw "Failed to render $($file.Name) (exit code $($proc.ExitCode))"
    }
    Write-Output "Rendered: $outPng"
  }
  finally {
    if (Test-Path $profileDir) {
      Remove-Item -Path $profileDir -Recurse -Force -ErrorAction SilentlyContinue
    }
  }
}
