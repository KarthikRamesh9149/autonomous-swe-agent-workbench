$ErrorActionPreference = "Stop"

$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$forbidden = @("Supabase", "Railway", "Render", "Fly.io", "Terraform", "Kubernetes")
$allowedFiles = @("README.md", "docs/github-publishing.md")
$hits = @()

Get-ChildItem -Path $Root -Recurse -File |
  Where-Object {
    $_.FullName -notmatch "\\.git\\" -and
    $_.FullName -notmatch "node_modules" -and
    $_.Name -ne ".env" -and
    $_.FullName -notmatch "\\.next\\"
  } |
  ForEach-Object {
    $relative = Resolve-Path -Relative $_.FullName
    $text = Get-Content -Raw -ErrorAction SilentlyContinue $_.FullName
    foreach ($word in $forbidden) {
      if ($text -match [regex]::Escape($word) -and $allowedFiles -notcontains $relative.TrimStart(".\")) {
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
