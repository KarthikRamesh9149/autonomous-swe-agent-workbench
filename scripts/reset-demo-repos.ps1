$ErrorActionPreference = "Stop"

$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
Push-Location $Root
try {
  git restore --source=HEAD -- demo-repos
  git clean -fd -- demo-repos
  Write-Output "Demo repositories restored to the committed buggy baseline."
} finally {
  Pop-Location
}
