<#
.SYNOPSIS
    Local setup and verification for the Video Subtitle Generator app (Docker path).
.DESCRIPTION
    Checks prerequisites, builds images, starts services, runs migrations,
    and verifies the stack is healthy.  Run from the repository root.
#>

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

# ── helpers ──────────────────────────────────────────────────────
function Write-Step { param([string]$msg) Write-Host "`n==> $msg" -ForegroundColor Cyan }
function Abort    { param([string]$msg) Write-Host "ERROR: $msg" -ForegroundColor Red; exit 1 }

# ── 1. Prerequisites ────────────────────────────────────────────
Write-Step "Checking prerequisites"

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Abort "Docker is not installed or not on PATH. Install Docker Desktop for Windows first."
}
$dockerInfo = docker info 2>&1
if ($LASTEXITCODE -ne 0) {
    Abort "Docker daemon is not running. Start Docker Desktop and try again."
}

if (-not (Get-Command docker-compose -ErrorAction SilentlyContinue) -and
    -not (docker compose version 2>$null)) {
    Abort "docker compose (v2) is required. Update Docker Desktop."
}
Write-Host "  docker  : $(docker --version)"

# ── 2. Environment file ──────────────────────────────────────────
Write-Step "Checking .env file"

if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "  Created .env from .env.example — review and adjust if needed."
    } else {
        Abort ".env.example is missing. Cannot continue."
    }
} else {
    Write-Host "  .env already exists."
}

# ── 3. Build images ──────────────────────────────────────────────
Write-Step "Building Docker images (this may take a few minutes on first run)"
docker compose build --no-cache
if ($LASTEXITCODE -ne 0) { Abort "Docker build failed." }

# ── 4. Start services ───────────────────────────────────────────
Write-Step "Starting services (postgres, redis, backend, worker, frontend)"
docker compose up -d
if ($LASTEXITCODE -ne 0) { Abort "docker compose up failed." }

# ── 5. Wait for Redis healthcheck ───────────────────────────────
Write-Step "Waiting for PostgreSQL to become healthy"
$retries = 0
while ($retries -lt 30) {
    $health = docker inspect --format='{{.State.Health.Status}}' (docker compose ps -q postgres) 2>$null
    if ($health -eq 'healthy') { break }
    Start-Sleep -Seconds 2
    $retries++
}
if ($health -ne 'healthy') { Abort "PostgreSQL did not become healthy within 60 s." }
Write-Host "  PostgreSQL is healthy."

Write-Step "Waiting for Redis to become healthy"
$retries = 0
while ($retries -lt 30) {
    $health = docker inspect --format='{{.State.Health.Status}}' (docker compose ps -q redis) 2>$null
    if ($health -eq 'healthy') { break }
    Start-Sleep -Seconds 2
    $retries++
}
if ($health -ne 'healthy') { Abort "Redis did not become healthy within 60 s." }
Write-Host "  Redis is healthy."

# ── 6. Migrations ────────────────────────────────────────────────
Write-Step "Running Django migrations"
docker compose exec backend python manage.py migrate
if ($LASTEXITCODE -ne 0) { Abort "Migrations failed." }

# ── 7. Collect static ───────────────────────────────────────────
Write-Step "Collecting static files"
docker compose exec backend python manage.py collectstatic --noinput 2>$null

# ── 8. Quick smoke test ─────────────────────────────────────────
Write-Step "Smoke-testing http://localhost:8002/upload/"
Start-Sleep -Seconds 3
try {
    $resp = Invoke-WebRequest -Uri "http://localhost:8002/upload/" -UseBasicParsing -TimeoutSec 10
    if ($resp.StatusCode -eq 200) {
        Write-Host "  Upload page returned HTTP 200 — app is running." -ForegroundColor Green
    } else {
        Write-Host "  Warning: upload page returned HTTP $($resp.StatusCode)." -ForegroundColor Yellow
    }
} catch {
    Write-Host "  Warning: could not reach localhost:8002. Check docker compose logs." -ForegroundColor Yellow
}

# ── 9. Worker connectivity ───────────────────────────────────────
Write-Step "Checking Celery worker logs"
$workerLogs = docker compose logs worker --tail 20 2>&1
if ($workerLogs -match "celery@.*ready") {
    Write-Host "  Celery worker is connected and ready." -ForegroundColor Green
} else {
    Write-Host "  Worker may still be starting. Run: docker compose logs -f worker" -ForegroundColor Yellow
}

# ── Done ─────────────────────────────────────────────────────────
Write-Step "Setup complete"
Write-Host @"

  Upload page : http://localhost:8002/upload/
  Library     : http://localhost:8002/library/
  Logs        : docker compose logs -f
  Stop        : docker compose down

"@
