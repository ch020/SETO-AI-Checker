param(
    [ValidateSet("up","down","logs","rebuild")]
    [string]$cmd = "up"
)

$composeDir = "infra"
Push-Location $composeDir

switch ($cmd) {
    "up" {
        docker compose up -d
        Write-Host "`nAPI: http://localhost:8000 (try /healthz)`n" -ForegroundColor Green
    }
    "down" {
        docker compose down
    }
    "logs" {
        docker compose logs -f
    }
    "rebuild" {
        docker compose build --no-cache
        docker compose up -d
    }
}

Pop-Location
