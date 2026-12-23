Set-Location $PSScriptRoot
if (!(Test-Path .env)) {
    "POSTGRES_PASSWORD=$([guid]::NewGuid().ToString('N'))" | Set-Content .env -Encoding ascii
}
docker compose build web
if ($LASTEXITCODE -ne 0) { exit 1 }
docker compose up -d --no-build --wait
