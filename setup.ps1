param([string]$Python = '3.11')
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if ($Python -notmatch '^3\.11(\.\d+)?$') { throw 'Use -Python 3.11 or a specific 3.11 patch version. The pinned runtime requires CPython 3.11 x64.' }
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { throw 'uv is required for this development setup.' }
    if ((Test-Path -LiteralPath '.venv') -and -not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) { throw 'Existing .venv is incomplete. Preserve or rename it before setup; it will not be replaced automatically.' }
    if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) {
        & uv venv .venv --python $Python --cache-dir .cache\uv
        if ($LASTEXITCODE -ne 0) { throw 'Python environment creation failed.' }
    }
    & .venv\Scripts\python.exe tools/check_python_runtime.py --requested $Python
    if ($LASTEXITCODE -ne 0) { throw 'Python runtime requirements were not met; dependencies and models were not changed.' }
    & uv pip sync --python .venv\Scripts\python.exe --cache-dir .cache\uv requirements.lock.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
    & .venv\Scripts\python.exe -c "from tanakacap.models import prepare_licenses; prepare_licenses()"
    if ($LASTEXITCODE -ne 0) { throw 'Model license preparation failed.' }
    & .venv\Scripts\python.exe -m tanakacap fetch rtmw-l-384 dwpose-l-384 yolox-m-human rtmw3d-x-384
    if ($LASTEXITCODE -ne 0) { throw 'Model download failed.' }
} finally { Pop-Location }
