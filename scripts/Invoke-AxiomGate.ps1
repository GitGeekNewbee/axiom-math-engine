param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("Wave", "Full", "Seed")]
    [string]$Mode,

    [string[]]$Nodes = @(),
    [switch]$SkipSwarm,
    [string]$FrontendPath = "C:\Users\Hagan\Desktop\axiom-frontend"
)

$ErrorActionPreference = "Stop"
$Nodes = @($Nodes | ForEach-Object { $_ -split '[,\s]+' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$EngineRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Python = Join-Path $EngineRoot ".venv\Scripts\python.exe"
$Pytest = Join-Path $EngineRoot ".venv\Scripts\pytest.exe"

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
                & $Python scripts\verify_node.py $node
            }
        }
        Invoke-Step "Backend pytest suite" {
            & $Pytest -q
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
        Invoke-Step "Full backend pytest suite" {
            & $Pytest -q
        }
        if (-not $SkipSwarm) {
            if ($Nodes.Count -eq 0) {
                Write-Host "`n[INFO] Skipping qa_swarm.py because no -Nodes were passed (prevents accidental --all API spend)." -ForegroundColor Yellow
            } else {
                Invoke-Step "5-Agent QA Swarm ($($Nodes -join ', '))" {
                    & $Python scripts\qa_swarm.py --nodes @Nodes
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
        $confirm = Read-Host "Seed PostgreSQL from current verified blueprints? Type YES to continue"
        if ($confirm -ne "YES") {
            Write-Host "Seeding cancelled." -ForegroundColor Yellow
            exit 0
        }
        Invoke-Step "Seed PostgreSQL (scripts\seed_curriculum.py)" {
            & $Python scripts\seed_curriculum.py
        }
        Write-Host "`n[GREEN] PostgreSQL database seeded." -ForegroundColor Green
    }
}
finally {
    Pop-Location
}