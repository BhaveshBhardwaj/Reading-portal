<#
.SYNOPSIS
  Moves frontend/node_modules out of OneDrive and leaves a junction in its place.

.DESCRIPTION
  node_modules holds hundreds of megabytes of small files that OneDrive would sync for no
  benefit. npm cannot install into a junction (it removes it), so the order is:
    1. npm install            (creates a real node_modules folder)
    2. this script            (moves it to the external folder and links it back)
  Run this script again after every `npm install` or `npm ci`.

  The real folder is <Target>\node_modules, which defaults to
  $HOME\.node-modules\reading-portal-frontend\node_modules. The last folder MUST be named
  node_modules: Node finds a package's dependencies by walking up from its real path, so a
  differently named target breaks every import. It holds only re-creatable dependency files;
  nothing in it is a secret or application data.

.PARAMETER Target
  Folder outside OneDrive that will contain the real node_modules folder.
#>
param(
  [string]$Target = (Join-Path $HOME ".node-modules\reading-portal-frontend")
)

$ErrorActionPreference = "Stop"
$frontend = Join-Path (Split-Path -Parent $PSScriptRoot) "frontend"
$link = Join-Path $frontend "node_modules"

if (-not (Test-Path $link)) {
  throw "frontend/node_modules does not exist. Run 'npm install' in frontend first."
}

$item = Get-Item $link -Force
if ($item.LinkType -eq "Junction") {
  Write-Host "node_modules is already a junction to: $($item.Target)"
  exit 0
}

if ($Target -like "*OneDrive*") {
  throw "The target folder is inside OneDrive: $Target"
}

$store = Join-Path $Target "node_modules"
New-Item -ItemType Directory -Force $store | Out-Null
# Replace whatever is in the store with the freshly installed packages.
Get-ChildItem $store -Force | Remove-Item -Recurse -Force
robocopy $link $store /MOVE /E /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy failed with exit code $LASTEXITCODE" }
if (Test-Path $link) { Remove-Item $link -Recurse -Force }
New-Item -ItemType Junction -Path $link -Target $store | Out-Null
Write-Host "node_modules now lives in $store and is linked from frontend/node_modules."
