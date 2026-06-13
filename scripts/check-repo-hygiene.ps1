$ErrorActionPreference = "Stop"

$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$forbidden = @("Supabase", "Railway", "Render", "Fly.io", "Terraform", "Kubernetes")
$allowedFiles = @("README.md", "docs/github-publishing.md", "scripts/check-repo-hygiene.ps1")
$hits = @()

Get-ChildItem -Path $Root -Recurse -File |
  Where-Object {
    $_.FullName -notmatch "\\.git\\" -and
    $_.FullName -notmatch "\\.mypy_cache\\" -and
    $_.FullName -notmatch "\\.pytest_cache\\" -and
    $_.FullName -notmatch "\\.ruff_cache\\" -and
    $_.FullName -notmatch "__pycache__" -and
    $_.FullName -notmatch "node_modules" -and
    $_.Extension -notin @(".pyc", ".db", ".sqlite3") -and
    $_.Name -ne ".env" -and
    $_.FullName -notmatch "\\.next\\"
  } |
  ForEach-Object {
    $relative = $_.FullName.Substring($Root.Path.Length).TrimStart("\", "/").Replace("\", "/")
    $text = Get-Content -Raw -ErrorAction SilentlyContinue $_.FullName
    if ($null -eq $text) {
      return
    }
    foreach ($word in $forbidden) {
      if ($text -cmatch [regex]::Escape($word) -and $allowedFiles -notcontains $relative) {
        $hits += "$relative contains $word"
      }
    }
    if ($text -match "sk-[A-Za-z0-9_-]{20,}") {
      $hits += "$relative contains OpenAI-key-like text"
    }
  }

if ($hits.Count -gt 0) {
  $hits | ForEach-Object { Write-Error $_ }
  exit 1
}

Write-Output "Repository hygiene check passed."
