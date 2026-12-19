<#
.SYNOPSIS
  Runs a command against a disposable PostgreSQL container, then destroys the container.

.DESCRIPTION
  For automated tests only (DEC-021, NFR-012). The container:
    - has no volume (its data directory is RAM-backed and vanishes with it),
    - listens on 127.0.0.1 only, on a free random port,
    - uses a random throwaway password generated for this run and never stored,
    - is removed when the command ends, even if it fails.
  The command sees TEST_DATABASE_URL. With -SetDatabaseUrl it also sees DATABASE_URL, which is
  useful for a quick smoke run of the development server; never use it against real data.

  The image is never pulled automatically. Pull it once yourself: docker pull postgres:17-alpine

  The command is a script block, so any flags (for example pytest -v -k health) pass through
  untouched; a plain argument list would let PowerShell mistake -v or -p for its own switches.

.EXAMPLE
  cd backend
  ..\scripts\with-test-db.ps1 { pytest }
  ..\scripts\with-test-db.ps1 { pytest -v -k health }
  ..\scripts\with-test-db.ps1 { python manage.py makemigrations --check --dry-run --settings=config.settings.test }
#>
param(
  [Parameter(Mandatory = $true, Position = 0)]
  [scriptblock]$Command,
  [string]$Image = "postgres:17-alpine",
  [switch]$SetDatabaseUrl
)

$ErrorActionPreference = "Continue"

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
  throw "docker was not found on PATH."
}
docker info --format "{{.ServerVersion}}" | Out-Null
if ($LASTEXITCODE -ne 0) {
  throw "The Docker engine is not running. Start Docker Desktop and try again."
}
docker image inspect $Image | Out-Null
if ($LASTEXITCODE -ne 0) {
  throw "Image $Image is not present locally. Pull it once with: docker pull $Image"
}

# A free local port, a random password and a unique container name for this run only.
$listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 0)
$listener.Start()
$port = $listener.LocalEndpoint.Port
$listener.Stop()
$bytes = New-Object byte[] 24
[System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
$password = [Convert]::ToBase64String($bytes).Replace("+", "a").Replace("/", "b").TrimEnd("=")
$name = "reading-portal-testdb-" + [Guid]::NewGuid().ToString("N").Substring(0, 8)

$previousTestUrl = $env:TEST_DATABASE_URL
$previousDbUrl = $env:DATABASE_URL
$exitCode = 1
try {
  docker run -d --rm --pull=never --name $name `
    -e "POSTGRES_PASSWORD=$password" `
    --tmpfs /var/lib/postgresql/data `
    -p "127.0.0.1:${port}:5432" `
    $Image postgres -c fsync=off -c synchronous_commit=off -c full_page_writes=off | Out-Null
  if ($LASTEXITCODE -ne 0) { throw "Could not start the test database container." }

  # Ready means the final server answers over TCP, not the temporary one used by initdb.
  $ready = $false
  for ($attempt = 0; $attempt -lt 60; $attempt++) {
    docker exec $name pg_isready -h 127.0.0.1 -U postgres | Out-Null
    if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    Start-Sleep -Seconds 1
  }
  if (-not $ready) { throw "The test database did not become ready within 60 seconds." }

  $url = "postgres://postgres:$password@127.0.0.1:$port/postgres"
  $env:TEST_DATABASE_URL = $url
  if ($SetDatabaseUrl) { $env:DATABASE_URL = $url }

  $global:LASTEXITCODE = 0
  & $Command
  $exitCode = $LASTEXITCODE
}
finally {
  $env:TEST_DATABASE_URL = $previousTestUrl
  $env:DATABASE_URL = $previousDbUrl
  docker rm -f $name 2>&1 | Out-Null
}
exit $exitCode
