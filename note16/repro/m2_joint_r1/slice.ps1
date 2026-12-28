# Extra cut inside [H,Top] x [Milli/1000,+inf) in the same normalized coordinates.
param([ValidateRange(1,1000000)][int]$H=1,[ValidateRange(1,1000000)][int]$Top=5000,
   [ValidateRange(0,10000000)][int]$Milli=100,[int]$Limit=14000,
   [ValidateRange(1,12)][int]$Workers=3)
$ErrorActionPreference="Stop"
if($H -gt $Top){throw 'inconsistent v range'}
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
$src=Get-Content -LiteralPath (Join-Path $PSScriptRoot "Recheck.cs") -Encoding utf8 -Raw
function Set-UniqueFragment([string]$fragment,[string]$replacement){
  if($script:src.IndexOf($fragment) -lt 0 -or $script:src.IndexOf($fragment) -ne $script:src.LastIndexOf($fragment)){throw 'Code signature mismatch'}
  $script:src=$script:src.Replace($fragment,$replacement)
}
Set-UniqueFragment 'l=new Fr(0,1),h=new Fr(10000,H),pos=new[]{new Line(0,0)}' "l=new Fr(10000,$Top),h=new Fr(10000,H),pos=new[]{new Line(0,1000000L*$Milli)}"
Set-UniqueFragment 'tail_{H}_{mode}_{end}.txt' "slab_{H}_$($Top)_$($Milli).txt"
Set-UniqueFragment 'EXCLUDED v>={H}' "EXCLUDED {H}<=v<=$Top w>=$Milli/1000"
Set-UniqueFragment 'H={H} mode={mode}' "H={H} Top=$Top w>=$Milli/1000 mode={mode}"
Add-Type -TypeDefinition $src -CompilerOptions '/optimize','/checked+'
[Recheck]::Run($PSScriptRoot,$H,$Workers,$Limit,3999,2)
