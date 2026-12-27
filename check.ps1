[CmdletBinding()]
param(
    [switch]$Full,
    [ValidateSet("lint", "format", "check", "makemigrations", "test", "golden", "deploy")]
    [string]$Only
)

$ErrorActionPreference = "Stop"

$python = ".\.venv\Scripts\python.exe"
$ruff = ".\.venv\Scripts\ruff.exe"
$showFull = $Full -or ($VerbosePreference -eq "Continue")
$environmentNames = @("DJANGO_DEBUG", "DJANGO_SECRET_KEY", "DJANGO_SKIP_DOTENV")
$previousEnvironment = @{}
foreach ($name in $environmentNames) {
    $previousEnvironment[$name] = [Environment]::GetEnvironmentVariable($name, "Process")
}

function Test-ShouldRunStep {
    param([Parameter(Mandatory = $true)][string]$Name)
    return ([string]::IsNullOrEmpty($Only) -or $Only -eq $Name)
}

function Invoke-CheckedCommand {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$Executable,
        [Parameter(Mandatory = $true)][string[]]$Arguments
    )

    if ($showFull) {
        Write-Host "`n> $Executable $($Arguments -join ' ')" -ForegroundColor Cyan
        & $Executable @Arguments
        $nativeExitCode = $LASTEXITCODE
        if ($nativeExitCode -ne 0) {
            Write-Host "CHECK FAILED: command exited with code ${nativeExitCode}: $Executable $($Arguments -join ' ')" -ForegroundColor Red
            exit $nativeExitCode
        }
        return
    }

    $previousEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        $output = @(& $Executable @Arguments 2>&1)
        $nativeExitCode = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $previousEap
    }

    if ($nativeExitCode -ne 0) {
        Write-Host "FAIL $Name" -ForegroundColor Red
        $tail = $output | Select-Object -Last 30
        foreach ($line in $tail) {
            Write-Host $line
        }
        exit $nativeExitCode
    }

    Write-Host "OK $Name" -ForegroundColor Green
}

$failureCode = 0
try {
    # Keep app checks and tests independent from a developer's .env deployment values.
    $env:DJANGO_DEBUG = "1"
    $env:DJANGO_SKIP_DOTENV = "1"

    if (Test-ShouldRunStep "lint") {
        Invoke-CheckedCommand "lint" $ruff @("check", ".")
    }
    if (Test-ShouldRunStep "format") {
        Invoke-CheckedCommand "format" $ruff @("format", "--check", ".")
    }
    if (Test-ShouldRunStep "check") {
        Invoke-CheckedCommand "check" $python @("manage.py", "check")
    }
    if (Test-ShouldRunStep "makemigrations") {
        Invoke-CheckedCommand "makemigrations" $python @("manage.py", "makemigrations", "--check", "--dry-run")
    }
    if (Test-ShouldRunStep "test") {
        Invoke-CheckedCommand "test" $python @("manage.py", "test")
    }
    if (Test-ShouldRunStep "golden") {
        if (-not (Test-Path "documents\tests_golden.py")) {
            Write-Host "SKIP golden (chưa có ca)" -ForegroundColor Yellow
        }
        else {
            Invoke-CheckedCommand "golden" $python @("manage.py", "test", "documents.tests_golden")
        }
    }
    if (Test-ShouldRunStep "deploy") {
        $env:DJANGO_DEBUG = "0"
        $env:DJANGO_SECRET_KEY = (& $python -c "import secrets; print(secrets.token_urlsafe(50))").Trim()
        Invoke-CheckedCommand "deploy" $python @("manage.py", "check", "--deploy")
    }
}
catch {
    Write-Host "CHECK FAILED: $($_.Exception.Message)" -ForegroundColor Red
    $failureCode = 1
}
finally {
    foreach ($name in $environmentNames) {
        $value = $previousEnvironment[$name]
        if ($null -eq $value) {
            Remove-Item "Env:$name" -ErrorAction SilentlyContinue
        }
        else {
            Set-Item "Env:$name" $value
        }
    }
}

if ($failureCode -ne 0) {
    exit $failureCode
}

if (-not [string]::IsNullOrEmpty($Only)) {
    Write-Host "PARTIAL: chỉ chạy bước $Only. Chưa phải cổng kiểm đầy đủ; chạy .\check.ps1 không tham số trước khi báo xong." -ForegroundColor Yellow
}
else {
    Write-Host "All checks passed." -ForegroundColor Green
}
