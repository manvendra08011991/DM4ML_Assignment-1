param(
    [int]$Port = 8282,
    [int]$TimeoutSec = 120
)

# Helper to start docker compose Prefect stack, wait for the server, then run the flow.
# Usage: .\scripts\start_prefect_stack.ps1 -Port 8282

Set-Location -Path (Split-Path -Parent $MyInvocation.MyCommand.Definition)
# go to repo root
Set-Location -Path '..\'

Write-Host "Starting docker-compose stack (Postgres + Prefect) on port $Port..."

# Start stack
docker compose up -d
if ($LASTEXITCODE -ne 0) {
    Write-Error "docker compose up -d failed. Make sure Docker is installed and running."
    exit 1
}

# Wait for the port to be accepting connections
$start = Get-Date
$end = $start.AddSeconds($TimeoutSec)
$ready = $false
while ((Get-Date) -lt $end) {
    try {
        $res = Test-NetConnection -ComputerName 127.0.0.1 -Port $Port -WarningAction SilentlyContinue
        if ($res.TcpTestSucceeded) {
            $ready = $true
            break
        }
    } catch {
        # ignore
    }
    Start-Sleep -Seconds 2
}

if (-not $ready) {
    Write-Error "Prefect server did not become available on 127.0.0.1:$Port within $TimeoutSec seconds. Showing recent logs:"
    docker compose logs --tail 200 prefect
    exit 2
}

Write-Host "Prefect server is up on 127.0.0.1:$Port" -ForegroundColor Green

# Activate venv if exists
$venvActivate = Join-Path -Path $PWD -ChildPath ".venv\Scripts\Activate.ps1"
if (Test-Path $venvActivate) {
    Write-Host "Activating venv..."
    . $venvActivate
} else {
    Write-Warning ".venv not found in project root. Make sure you have a venv or adjust the commands manually."
}

# Run the flow helper which will check PREFECT_ORION_API_URL
Write-Host "Running flow helper against port $Port..."
python .\scripts\run_local.py --port $Port

$exitCode = $LASTEXITCODE
if ($exitCode -ne 0) {
    Write-Error "Flow helper exited with code $exitCode"
    exit $exitCode
}

Write-Host "Flow completed successfully." -ForegroundColor Green
