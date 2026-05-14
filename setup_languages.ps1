# WhisperAsia.io - Language Infrastructure Setup Script
# Automates Django migration and verification for Malay, Thai, Vietnamese support

param(
    [Parameter(HelpMessage = "Skip confirmation prompts")]
    [switch]$Force
)

$ErrorActionPreference = "Stop"

function Write-Header {
    param([string]$Message)
    Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
    Write-Host "  $Message" -ForegroundColor Cyan
    Write-Host ("=" * 70) -ForegroundColor Cyan
}

function Write-Success {
    param([string]$Message)
    Write-Host "✓ $Message" -ForegroundColor Green
}

function Write-Error {
    param([string]$Message)
    Write-Host "✗ $Message" -ForegroundColor Red
}

function Write-Info {
    param([string]$Message)
    Write-Host "ℹ $Message" -ForegroundColor Blue
}

# Detect current directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent (Split-Path -Parent $scriptDir)
$backendDir = Join-Path $projectRoot "backend"
$djangoDir = Join-Path $backendDir "subtitle_generator"

Write-Header "WhisperAsia.io Language Infrastructure Setup"

# Step 1: Check Python
Write-Header "Step 1: Checking Python Environment"
try {
    $pythonVersion = python --version 2>&1
    Write-Success "Python installed: $pythonVersion"
    
    # Check version (should be 3.11 or earlier for ctranslate2)
    $versionMatch = $pythonVersion -match "Python (\d+\.\d+)"
    if ($versionMatch) {
        $version = [version]$matches[1]
        if ($version -ge "3.13") {
            Write-Info "Note: Python 3.13 may have compatibility issues with ctranslate2."
            Write-Info "Consider using Python 3.11 or 3.12 for best compatibility."
        }
    }
}
catch {
    Write-Error "Python not found. Please install Python 3.11 or earlier."
    exit 1
}

# Step 2: Install dependencies
Write-Header "Step 2: Installing Backend Dependencies"
Write-Info "Installing from: $backendDir/requirements.txt"

if (-not (Test-Path (Join-Path $backendDir "requirements.txt"))) {
    Write-Error "requirements.txt not found at $backendDir"
    exit 1
}

$installChoice = $Force -or (Read-Host "Install pip packages? (y/n)") -eq "y"
if ($installChoice) {
    try {
        pip install -q -r (Join-Path $backendDir "requirements.txt")
        Write-Success "Dependencies installed"
    }
    catch {
        Write-Error "Failed to install dependencies"
        Write-Info "Try manually: pip install -r $backendDir\requirements.txt"
        exit 1
    }
}
else {
    Write-Info "Skipped dependency installation"
}

# Step 3: Run migrations
Write-Header "Step 3: Running Django Migrations"
Write-Info "Working directory: $djangoDir"

Push-Location $djangoDir
try {
    Write-Info "Running: python manage.py migrate"
    python manage.py migrate
    Write-Success "Migrations completed"
}
catch {
    Write-Error "Migration failed"
    Pop-Location
    exit 1
}
finally {
    Pop-Location
}

# Step 4: Verify languages
Write-Header "Step 4: Verifying Language Seeding"
Push-Location $djangoDir
try {
    $verifyScript = Join-Path $djangoDir "verify_languages.py"
    if (Test-Path $verifyScript) {
        python $verifyScript
    }
    else {
        Write-Info "Running manual verification..."
        $verifyCode = @"
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'subtitle_generator.settings')
django.setup()
from video_processor.models import SupportedLanguage
langs = SupportedLanguage.objects.filter(code__in=['ms', 'th', 'vi']).values_list('code', 'name', 'is_active')
for code, name, active in langs:
    print(f'  {code}: {name} (active={active})')
"@
        python -c $verifyCode
    }
}
catch {
    Write-Error "Verification failed: $_"
    Pop-Location
    exit 1
}
finally {
    Pop-Location
}

# Step 5: Test API endpoint
Write-Header "Step 5: Testing API Endpoint"
Write-Info "To test the languages API endpoint:"
Write-Info "1. Start Django server: python manage.py runserver"
Write-Info "2. In another terminal, run:"
Write-Info "   curl http://localhost:8002/api/v1/languages/"
Write-Info ""
Write-Info "Expected response:"
Write-Info '   [{"code": "ms", "name": "Malay", ...}, {"code": "th", "name": "Thai", ...}, ...]'

# Step 6: Setup Frontend
Write-Header "Step 6: Setting Up Frontend"
$frontendDir = Join-Path $projectRoot "frontend"
if (Test-Path $frontendDir) {
    $npmSetup = $Force -or (Read-Host "Install frontend dependencies? (y/n)") -eq "y"
    if ($npmSetup) {
        Push-Location $frontendDir
        try {
            Write-Info "Running: npm install"
            npm install
            Write-Success "Frontend dependencies installed"
        }
        catch {
            Write-Error "Failed to install frontend dependencies"
        }
        finally {
            Pop-Location
        }
    }
}

# Summary
Write-Header "Setup Complete!"
Write-Success "Language infrastructure for Malay, Thai, Vietnamese is ready"

Write-Host "`nNext steps:`n" -ForegroundColor Green
Write-Host "  1. Start Django server (Terminal 1):"
Write-Host "     cd backend\subtitle_generator"
Write-Host "     python manage.py runserver"
Write-Host ""
Write-Host "  2. Start frontend dev server (Terminal 2):"
Write-Host "     cd frontend"
Write-Host "     npm run dev"
Write-Host ""
Write-Host "  3. Test at: http://localhost:3000/upload"
Write-Host "     - Verify language dropdown shows: Malay, Thai, Vietnamese"
Write-Host "     - Upload a test video in one of these languages"
Write-Host ""
Write-Host "  4. Check Django admin:"
Write-Host "     http://localhost:8002/admin/video_processor/supportedlanguage/"
Write-Host ""

Write-Host "`nFor more information, see: LANGUAGE_SETUP.md" -ForegroundColor Cyan
