# Native Windows bootstrap. Run with your normal user account.
$ErrorActionPreference = 'Stop'
$python = Get-Command python.exe -ErrorAction SilentlyContinue
$prefix = @()
if (-not $python) { $python = Get-Command py.exe -ErrorAction SilentlyContinue; $prefix = @('-3') }
if (-not $python) { throw 'Install Python 3.10+ from python.org (or winget), then rerun.' }
& $python.Source @prefix -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.10+ required' }
$root = $PSScriptRoot
$stage = $null
try {
    if (-not (Test-Path (Join-Path $root 'scripts/install.py')) -or -not (Test-Path (Join-Path $root 'bureau.py'))) {
        if (-not (Get-Command git.exe -ErrorAction SilentlyContinue)) { throw 'Install Git for Windows first.' }
        $stage = Join-Path $env:TEMP ('bureau-' + [guid]::NewGuid().ToString())
        New-Item -ItemType Directory -Path $stage | Out-Null
        Write-Host '[ NEXUS ] Downloading current source...' -ForegroundColor Cyan
        $root = Join-Path $stage 'source'
        git clone --quiet --depth 1 --branch main https://github.com/federiconassi15/bureau-replicate.git $root
        if ($LASTEXITCODE -ne 0) { throw 'Git clone failed' }
    }
    & $python.Source @prefix (Join-Path $root 'scripts/install.py')
    if ($LASTEXITCODE -ne 0) { throw 'Bureau install failed' }
    $bin = Join-Path $env:LOCALAPPDATA 'BureauReplicate\bin'
    $current = [string][Environment]::GetEnvironmentVariable('Path','User')
    if (($current -split ';') -notcontains $bin) {
        [Environment]::SetEnvironmentVariable('Path', (($current.TrimEnd(';') + ';' + $bin).TrimStart(';')), 'User')
    }
    Write-Host 'Open a new terminal, then run bureau-replicate --onboard.' -ForegroundColor Green
    Write-Host 'Native Windows supports plain mode; optional windows-curses enables the TUI. WSL is recommended for the Codex bridge.'
} finally {
    if ($stage -and (Test-Path $stage)) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
