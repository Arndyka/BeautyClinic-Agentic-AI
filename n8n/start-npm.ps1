param(
    [ValidateSet('start','import-simulation','import-ai','publish-simulation','publish-ai')]
    [string]$Action = 'start',
    [string]$PackageRoot = (Join-Path $env:USERPROFILE '.cache/beautyclinic-n8n'),
    [string]$NodePath = ''
)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent $PSScriptRoot
$envFile=Join-Path $projectRoot '.env'
if (-not (Test-Path -LiteralPath $envFile)) { throw 'Jalankan python n8n/setup.py --runtime npm terlebih dahulu.' }
$cli=Join-Path $PackageRoot 'node_modules/n8n/bin/n8n'
if (-not (Test-Path -LiteralPath $cli)) { throw 'Paket n8n belum terpasang pada PackageRoot. Ikuti README bagian npm.' }
if (-not $NodePath) { $NodePath=(Get-Command node -ErrorAction Stop).Source }
foreach ($line in (Get-Content -LiteralPath $envFile)) {
    if ($line -match '^N8N_ENCRYPTION_KEY=(.+)$') { $env:N8N_ENCRYPTION_KEY=$Matches[1].Trim() }
}
if (-not $env:N8N_ENCRYPTION_KEY) { throw 'N8N_ENCRYPTION_KEY belum dikonfigurasi.' }
$env:N8N_USER_FOLDER=Join-Path $projectRoot '.runtime/n8n'
$env:N8N_LISTEN_ADDRESS='127.0.0.1'
$env:N8N_HOST='localhost'
$env:N8N_PORT='5678'
$env:N8N_PROTOCOL='http'
$env:N8N_SECURE_COOKIE='false'
$env:GENERIC_TIMEZONE='Asia/Jakarta'
$env:TZ='Asia/Jakarta'
$env:N8N_DIAGNOSTICS_ENABLED='false'
$env:N8N_VERSION_NOTIFICATIONS_ENABLED='false'
$env:N8N_BLOCK_ENV_ACCESS_IN_NODE='true'
$env:EXECUTIONS_DATA_SAVE_ON_SUCCESS='none'
$env:EXECUTIONS_DATA_SAVE_ON_ERROR='none'
$env:EXECUTIONS_DATA_SAVE_MANUAL_EXECUTIONS='false'
New-Item -ItemType Directory -Force -Path $env:N8N_USER_FOLDER | Out-Null
if ($Action -eq 'start') { & $NodePath $cli start }
elseif ($Action -like 'import-*') {
    $kind=$Action.Substring(7)
    $workflow=Join-Path $projectRoot ".runtime/workflows/workflow-$kind.json"
    if (-not (Test-Path -LiteralPath $workflow)) { throw 'Jalankan python n8n/setup.py --runtime npm agar salinan workflow tersedia.' }
    & $NodePath $cli 'import:workflow' "--input=$workflow"
} else {
    $kind=$Action.Substring(8)
    & $NodePath $cli 'publish:workflow' "--id=beautyclinic-$kind"
}
exit $LASTEXITCODE
