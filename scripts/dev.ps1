param(
    [ValidateSet("up","down","logs","rebuild","rebuild-all")]
    [string]$cmd = "up"
)

$composeDir = "infra"
Push-Location $composeDir

switch ($cmd) {
    "up" {
        docker compose up -d --remove-orphans
        Write-Host "`nAPI: http://localhost:8000 (try /healthz)`n" -ForegroundColor Green
    }
    "down" {
        docker compose down --remove-orphans
    }
    "logs" {
        docker compose logs -f
    }
    "rebuild" {
        docker compose build
        docker compose up -d
    }
    "rebuild-all" {
        docker compose build --no-cache
        docker compose up -d --remove-orphans
    }
}

Pop-Location
