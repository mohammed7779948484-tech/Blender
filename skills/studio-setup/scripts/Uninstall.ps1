[CmdletBinding()]
param(
  [ValidateSet('Codex','Claude','Both')][string]$Agent='Codex',
  [string]$Blender,
  [switch]$DryRun,
  [switch]$SkipMcp
)
$ErrorActionPreference='Stop'
$actionName = [IO.Path]::GetFileNameWithoutExtension($PSCommandPath)
$argvList = @((Join-Path $PSScriptRoot 'manage.py'), $actionName, '--agent', $Agent)
if ($Blender) { $argvList += @('--blender', $Blender) }
if ($DryRun) { $argvList += '--dry-run' }
if ($SkipMcp) { $argvList += '--skip-mcp' }
if (Get-Command py -ErrorAction SilentlyContinue) { & py -3 @argvList }
elseif (Get-Command python -ErrorAction SilentlyContinue) { & python @argvList }
else { throw 'Install Python 3.12 first' }
if ($LASTEXITCODE -ne 0) { throw "Studio $actionName failed ($LASTEXITCODE)" }
