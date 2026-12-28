param([string]$Python='python')
$ErrorActionPreference='Stop'
$src=Join-Path $PSScriptRoot "source.tmp"
if(Test-Path $src){throw "Pending input file exists"}
$old=[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass
try {
  [System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
  & $Python -B (Join-Path $PSScriptRoot "cross.py") export
  if($LASTEXITCODE -ne 0){throw "Source export did not finish"}
  Add-Type -Path (Join-Path $PSScriptRoot "PairSweep.cs") -CompilerOptions '/checked+','/optimize+'
  [PairSweep]::Run($PSScriptRoot)
}finally{
  if(Test-Path -LiteralPath $src){Remove-Item -LiteralPath $src}
  [System.Diagnostics.Process]::GetCurrentProcess().PriorityClass=$old
}
