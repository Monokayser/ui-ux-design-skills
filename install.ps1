<#
.SYNOPSIS
  Installs the skills in this repository for Claude Code.
.EXAMPLE
  .\install.ps1                      # everything
  .\install.ps1 -Category gsap       # one category (partial name is fine)
  .\install.ps1 -Force               # replace existing copies (old ones are backed up)
#>
param(
  [string]$Category = '',
  [string]$Destination = (Join-Path $HOME '.claude\skills'),
  [switch]$Force
)
$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'skills'
$backup = Join-Path (Split-Path $Destination -Parent) ('skills-backup-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
$groups = @(Get-ChildItem -LiteralPath $source -Directory | Where-Object { $_.Name -like "*$Category*" })
if ($groups.Count -eq 0) { throw "No category matches '$Category'." }
New-Item -ItemType Directory -Force -Path $Destination | Out-Null
$installed = 0; $skipped = 0
foreach ($group in $groups) {
  foreach ($skill in Get-ChildItem -LiteralPath $group.FullName -Directory) {
    $target = Join-Path $Destination $skill.Name
    if (Test-Path -LiteralPath $target) {
      if (-not $Force) { Write-Host "skip     $($skill.Name) (already installed)"; $skipped++; continue }
      New-Item -ItemType Directory -Force -Path $backup | Out-Null
      Move-Item -LiteralPath $target -Destination $backup
    }
    Copy-Item -LiteralPath $skill.FullName -Destination $target -Recurse
    Write-Host "install  $($skill.Name)"; $installed++
  }
}
Write-Host "Done: $installed installed, $skipped skipped, in $Destination"
if (Test-Path -LiteralPath $backup) { Write-Host "Previous copies: $backup" }
