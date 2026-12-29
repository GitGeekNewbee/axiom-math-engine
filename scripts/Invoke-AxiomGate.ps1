param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("Wave", "Full", "Seed")]
    [string]$Mode,

    [string[]]$Nodes = @(),
    [switch]$SkipSwarm,
    [string]$FrontendPath = "C:\Users\Hagan\Desktop\axiom-frontend",
    [string]$Model = "",
    [int]$Concurrency = 0,
    [double]$Delay = 0
)

$ErrorActionPreference = "Stop"
$Nodes = @($Nodes | ForEach-Object { $_ -split '[,\s]+' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$EngineRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Python = Join-Path $EngineRoot ".venv\Scripts\python.exe"
$Pytest = Join-Path $EngineRoot ".venv\Scripts\pytest.exe"
$Ruff = Join-Path $EngineRoot ".venv\Scripts\ruff.exe"

function Invoke-Step {
    param([string]$Label, [scriptblock]$Action)
    Write-Host "`n==> $Label" -ForegroundColor Cyan
    & $Action
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[FAILED] $Label (exit code $LASTEXITCODE)" -ForegroundColor Red
        exit $LASTEXITCODE
    }
    Write-Host "[PASS] $Label" -ForegroundColor Green
}

function Resolve-DatabaseTarget {
    param([string]$RootDir)

    $rawUrl = $null
    $source = ""

    if (-not [string]::IsNullOrWhiteSpace($env:DATABASE_URL)) {
        $rawUrl = $env:DATABASE_URL.Trim()
        $source = '$env:DATABASE_URL'
    }
    else {
        $envFile = Join-Path $RootDir ".env"
        if (Test-Path $envFile) {
            foreach ($line in (Get-Content -Path $envFile -Encoding UTF8)) {
                $trimmed = $line.Trim()
                if ([string]::IsNullOrEmpty($trimmed) -or $trimmed.StartsWith("#")) {
                    continue
                }
                if ($trimmed -match '^(?:export\s+)?DATABASE_URL\s*=\s*(.+)$') {
                    $val = $Matches[1].Trim()
                    if (
                        ($val.StartsWith('"') -and $val.EndsWith('"') -and $val.Length -ge 2) -or
                        ($val.StartsWith("'") -and $val.EndsWith("'") -and $val.Length -ge 2)
                    ) {
                        $val = $val.Substring(1, $val.Length - 2).Trim()
                    }
                    else {
                        $hashIdx = $val.IndexOf(" #")
                        if ($hashIdx -ge 0) {
                            $val = $val.Substring(0, $hashIdx).Trim()
                        }
                    }
                    if (-not [string]::IsNullOrWhiteSpace($val)) {
                        $rawUrl = $val
                        $source = ".env"
                    }
                    break
                }
            }
        }
    }

    if ([string]::IsNullOrWhiteSpace($rawUrl)) {
        # Mirrors app/config.py Settings.database_url default when neither env nor .env sets DATABASE_URL.
        $rawUrl = "postgresql+asyncpg://localhost:54322/postgres"
        $source = "app/config.py default (unset in env and .env)"
    }

    if ($rawUrl -match '^sqlite(?:\+[^:]+)?:///(.*)$') {
        $dbPath = ($Matches[1] -split '[?#]', 2)[0]
        if ([string]::IsNullOrWhiteSpace($dbPath)) {
            $dbPath = "<unknown-path>"
        }
        return [PSCustomObject]@{
            Source   = $source
            Dialect  = "SQLite"
            IsSqlite = $true
            Display  = "Target: LOCAL SQLite ($dbPath)"
        }
    }
    elseif ($rawUrl -match '^sqlite(?:\+[^:]+)?://(.*)$') {
        $dbPath = ($Matches[1] -split '[?#]', 2)[0]
        return [PSCustomObject]@{
            Source   = $source
            Dialect  = "SQLite"
            IsSqlite = $true
            Display  = "Target: LOCAL SQLite ($dbPath)"
        }
    }
    elseif ($rawUrl -match '^postgres(?:ql)?(?:\+[^:]+)?://(.*)$') {
        $withoutQuery = ($Matches[1] -split '[?#]', 2)[0]
        $slashIdx = $withoutQuery.IndexOf('/')
        if ($slashIdx -ge 0) {
            $authority = $withoutQuery.Substring(0, $slashIdx)
            $dbName = $withoutQuery.Substring($slashIdx + 1).Trim("/")
        }
        else {
            $authority = $withoutQuery
            $dbName = ""
        }
        # Discard any username/password before the final '@' so credentials are never printed.
        $atIdx = $authority.LastIndexOf('@')
        $hostPort = if ($atIdx -ge 0) { $authority.Substring($atIdx + 1) } else { $authority }
        if ([string]::IsNullOrWhiteSpace($hostPort)) {
            $hostPort = "<unknown-host>"
        }
        $targetLabel = if ([string]::IsNullOrWhiteSpace($dbName)) {
            "Target: PostgreSQL @ $hostPort"
        }
        else {
            "Target: PostgreSQL @ $hostPort/$dbName"
        }
        return [PSCustomObject]@{
            Source   = $source
            Dialect  = "PostgreSQL"
            IsSqlite = $false
            Display  = $targetLabel
        }
    }
    else {
        $scheme = "Unknown"
        $hostPort = "<redacted>"
        if ($rawUrl -match '^([^:]+)://(.*)$') {
            $scheme = $Matches[1]
            $withoutQuery = ($Matches[2] -split '[?#]', 2)[0]
            $authority = ($withoutQuery -split '/', 2)[0]
            $atIdx = $authority.LastIndexOf('@')
            $hostPort = if ($atIdx -ge 0) { $authority.Substring($atIdx + 1) } else { $authority }
        }
        return [PSCustomObject]@{
            Source   = $source
            Dialect  = $scheme
            IsSqlite = $false
            Display  = "Target: $scheme @ $hostPort"
        }
    }
}

Push-Location $EngineRoot
try {
    if (-not (Test-Path $Python)) {
        throw "Virtual environment Python not found at $Python"
    }

    if ($Mode -eq "Wave") {
        if ($Nodes.Count -eq 0) {
            throw "Wave mode requires -Nodes (example: -Nodes gr9_alg_006,gr9_alg_007)"
        }

        Invoke-Step "Pre-flight blueprint validator ($($Nodes -join ', '))" {
            & $Python scripts\validate_blueprint.py @Nodes
        }
        Invoke-Step "Blueprint linter (blueprints)" {
            & $Python scripts\lint_blueprint.py blueprints
        }
        foreach ($node in $Nodes) {
            Invoke-Step "200-seed verify_node.py ($node)" {
                & $Python scripts\verify_node.py $node --seeds 200
            }
        }
        Invoke-Step "Ruff lint (app scripts tests)" {
            if (-not (Test-Path $Ruff)) {
                throw "Virtual environment Ruff not found at $Ruff"
            }
            & $Ruff check app scripts tests
        }
        Invoke-Step "Backend pytest suite (-m 'not redteam_llm')" {
            & $Pytest -q -m "not redteam_llm"
        }
        if (Test-Path $FrontendPath) {
            Invoke-Step "Frontend TypeScript check (tsc --noEmit)" {
                Push-Location $FrontendPath
                try { npx tsc --noEmit } finally { Pop-Location }
            }
        }
        Write-Host "`n[GREEN] Wave dev loop passed." -ForegroundColor Green
    }
    elseif ($Mode -eq "Full") {
        Invoke-Step "Blueprint linter (blueprints)" {
            & $Python scripts\lint_blueprint.py blueprints
        }
        Invoke-Step "Compile curriculum_graph.json" {
            & $Python scripts\build_graph.py blueprints
        }
        Invoke-Step "Validate curriculum DAG (scripts\validate_curriculum_dag.py)" {
            & $Python scripts\validate_curriculum_dag.py
        }
        Invoke-Step "Ruff lint (app scripts tests)" {
            if (-not (Test-Path $Ruff)) {
                throw "Virtual environment Ruff not found at $Ruff"
            }
            & $Ruff check app scripts tests
        }
        Invoke-Step "Full backend pytest suite (-m 'not redteam_llm')" {
            & $Pytest -q -m "not redteam_llm"
        }
        if (-not $SkipSwarm) {
            if ($Nodes.Count -eq 0) {
                Write-Host "`n[INFO] Skipping qa_swarm.py because no -Nodes were passed (prevents accidental --all API spend)." -ForegroundColor Yellow
            }
            else {
                $swarmArgs = @("scripts\qa_swarm.py", "--nodes") + $Nodes
                if (-not [string]::IsNullOrWhiteSpace($Model)) {
                    $swarmArgs += @("--model", $Model.Trim())
                }
                if ($Concurrency -gt 0) {
                    $swarmArgs += @("--concurrency", [string]$Concurrency)
                }
                if ($Delay -gt 0) {
                    $swarmArgs += @("--delay", $Delay.ToString([System.Globalization.CultureInfo]::InvariantCulture))
                }
                Invoke-Step "5-Agent QA Swarm ($($Nodes -join ', '))" {
                    & $Python @swarmArgs
                }
            }
        }
        if (Test-Path $FrontendPath) {
            Invoke-Step "Frontend TypeScript check" {
                Push-Location $FrontendPath
                try { npx tsc --noEmit } finally { Pop-Location }
            }
            Invoke-Step "Frontend ESLint" {
                Push-Location $FrontendPath
                try { npm run lint } finally { Pop-Location }
            }
            Invoke-Step "Frontend Next.js webpack build" {
                Push-Location $FrontendPath
                try { npx next build --webpack } finally { Pop-Location }
            }
        }
        Write-Host "`n[GREEN] Full Ship Gate passed. Safe to commit and run -Mode Seed." -ForegroundColor Green
    }
    elseif ($Mode -eq "Seed") {
        $target = Resolve-DatabaseTarget -RootDir $EngineRoot
        Write-Host "`nDatabase source : $($target.Source)" -ForegroundColor Cyan
        Write-Host "Dialect         : $($target.Dialect)" -ForegroundColor Cyan
        Write-Host $target.Display -ForegroundColor $(if ($target.IsSqlite) { "Yellow" } else { "Green" })

        if ($target.IsSqlite) {
            Write-Host "`n[WARNING] Effective DATABASE_URL points to LOCAL SQLite, NOT live Neon PostgreSQL." -ForegroundColor Yellow
            Write-Host "          Live Neon PostgreSQL will NOT be seeded by this run." -ForegroundColor Yellow
            Write-Host "          Set `$env:DATABASE_URL to your Neon postgresql+asyncpg:// URL first to seed live Neon." -ForegroundColor Yellow
        }

        $confirm = Read-Host "`nSeed $($target.Dialect) from current verified blueprints? Type YES to continue"
        if ($confirm -cne "YES") {
            Write-Host "Seeding cancelled." -ForegroundColor Yellow
            exit 0
        }
        Invoke-Step "Seed $($target.Dialect) (scripts\seed_curriculum.py)" {
            & $Python scripts\seed_curriculum.py
        }
        Write-Host "`n[GREEN] $($target.Dialect) database seeded ($($target.Display))." -ForegroundColor Green
    }
}
finally {
    Pop-Location
}
