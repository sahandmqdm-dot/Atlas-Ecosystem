$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$manifest = Get-Content (Join-Path $root 'public-core.lock.json') -Raw | ConvertFrom-Json
foreach ($entry in $manifest.repositories.PSObject.Properties) {
    $repo = $entry.Value
    $path = Join-Path $root $repo.path
    if (-not (Test-Path (Join-Path $path '.git'))) {
        git -C $root submodule update --init --depth 1 -- $repo.path
        if ($LASTEXITCODE -ne 0) { throw "Failed to initialize $($repo.path)" }
    }
}
& (Join-Path $PSScriptRoot 'verify-public-core.ps1')
