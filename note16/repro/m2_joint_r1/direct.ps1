# Physical coordinates X=v/10000, Y=6*10^5*kappa*w=10^9*w, inclusive axes.
param([ValidateRange(0,1000000000000)][long]$Vmin=0,[ValidateRange(0,1000000000000)][long]$Vmax=10000,
  [ValidateRange(0,1000000000)][long]$Wmin=0,[ValidateRange(-1,1000000000)][long]$Wmax=-1,
  [int]$Limit=30000,[ValidateRange(1,12)][int]$Workers=2,[int]$Last=3999)
$ErrorActionPreference="Stop"
if($Vmax -lt $Vmin -or ($Wmax -ge 0 -and $Wmin -gt $Wmax)){throw "empty interval"}
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass="BelowNormal"
$src=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'Recheck.cs') -Encoding utf8 -Raw
function Set-VerifiedFragment([string]$fragment,[string]$replacement){
 if($script:src.IndexOf($fragment) -lt 0 -or $script:src.IndexOf($fragment) -ne $script:src.LastIndexOf($fragment)){throw 'unexpected code'}
 $script:src=$script:src.Replace($fragment,$replacement)
}
$neg=if($Wmax -ge 0){"new[]{new Line(-1000L*$Wmax,0)}"}else{"Array.Empty<Line>()"}
Set-VerifiedFragment 'l=new Fr(0,1),h=new Fr(10000,H),pos=new[]{new Line(0,0)},neg=Array.Empty<Line>()' "l=new Fr($Vmin,10000000000L),h=new Fr($Vmax,10000000000L),pos=new[]{new Line(1000L*$Wmin,0)},neg=$neg"
Set-VerifiedFragment 'if(a==0)return false;' '/* X=0 is a valid finite v */'
Set-VerifiedFragment 'cell.Append(dz,g.i+g.ei-f.i+f.ei,f.m-g.m)' 'cell.Append(g.i+g.ei-f.i+f.ei,dz,f.m-g.m)'
$box="$($Vmin)_$($Vmax)_$($Wmin)_$($Wmax)"
Set-VerifiedFragment 'tail_{H}_{mode}_{end}.txt' "direct_$($box)_{end}.txt"
Set-VerifiedFragment 'EXCLUDED v>={H}' "EXCLUDED microBox=$box"
Set-VerifiedFragment 'H={H} mode={mode}' "microBox=$box mode={mode}"
Add-Type -TypeDefinition $src -CompilerOptions '/optimize','/checked+'
[Recheck]::Run($PSScriptRoot,1,$Workers,$Limit,$Last,2)
