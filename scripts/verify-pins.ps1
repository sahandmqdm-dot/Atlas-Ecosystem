$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$manifest = Get-Content (Join-Path $root 'ecosystem.lock.json') -Raw | ConvertFrom-Json
foreach ($entry in $manifest.repositories.PSObject.Properties) {
    $repo = $entry.Value
    $path = Join-Path $root $repo.path
    if (-not (Test-Path (Join-Path $path '.git'))) { throw "Missing submodule: $($repo.path). Run git submodule update --init --recursive." }
    $actual = (git -C $path rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0) { throw "Cannot read HEAD for $($repo.path)" }
    if ($actual -ne $repo.ref) { throw "Pin mismatch for $($repo.path): expected $($repo.ref), got $actual" }
    Write-Host "OK $($repo.repository) $actual"
}
Write-Host 'All ecosystem submodule pins verified.'
