param(
    [ValidateRange(1024, 65535)][int]$Port = 8766,
    [string]$ProjectDirectory,
    [string]$DatabasePath,
    [string]$PythonPath,
    [switch]$Check
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot

$pythonArgs = @()
if ($PythonPath) {
    if (-not (Test-Path -LiteralPath $PythonPath -PathType Leaf)) {
        throw 'PythonPath tidak ditemukan.'
    }
    $pythonCommand = $PythonPath
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $pythonCommand = (Get-Command py).Source
    $pythonArgs = @('-3')
} else {
    $bundledPython = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
    if (Test-Path -LiteralPath $bundledPython -PathType Leaf) {
        $pythonCommand = $bundledPython
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        $pythonCommand = (Get-Command python).Source
    } else {
        throw 'Python 3.10 atau lebih baru diperlukan.'
    }
}

if ($ProjectDirectory) {
    $env:UIPATH_PROJECT_DIR = (Resolve-Path -LiteralPath $ProjectDirectory).Path
}
if (-not $DatabasePath) {
    $DatabasePath = Join-Path $projectRoot '.runtime/uipath/clinic.sqlite3'
}
$env:AGENT_BACKEND = 'uipath'
$env:APP_HOST = '127.0.0.1'
$env:COOKIE_SECURE = 'false'

# Check paths only: no login, provider call, or cloud execution is triggered here.
$checkCode = @'
import sys
import uipath_adapter
try:
    uipath_adapter.configuration()
except uipath_adapter.AdapterError as exc:
    print(str(exc), file=sys.stderr)
    sys.exit(1)
print('Konfigurasi file UiPath ditemukan. Login CLI dan akses model diverifikasi saat eksekusi pertama.')
'@
& $pythonCommand @pythonArgs -c $checkCode
if ($LASTEXITCODE -ne 0) {
    throw 'Konfigurasi UiPath belum lengkap. Periksa pesan di atas.'
}
if ($Check) { return }

Write-Host "BeautyClinic UiPath: http://127.0.0.1:$Port"
Write-Host 'Data tersimpan pada database demo UiPath terpisah. Tekan Ctrl+C untuk berhenti.'
& $pythonCommand @pythonArgs (Join-Path $projectRoot 'server.py') --host '127.0.0.1' --port $Port --db $DatabasePath
exit $LASTEXITCODE
