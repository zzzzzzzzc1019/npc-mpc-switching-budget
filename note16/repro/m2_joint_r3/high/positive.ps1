$ErrorActionPreference="Stop"
Add-Type -Path (Join-Path $PSScriptRoot 'Proof.cs') -CompilerOptions '/optimize','/checked+'
$inputfile=(Resolve-Path (Join-Path $PSScriptRoot '../../m2_joint_r1/input.txt')).Path
$private=[System.Reflection.BindingFlags]'Static,NonPublic'
function PrivateField([string]$Name){
    return [Proof].GetField($Name,$private)
}
function SetLong([string]$Name,[long]$Value){
    (PrivateField $Name).SetValue($null,$Value)
}
foreach($mode in @($false,$true)){
  [Proof]::Tight=$mode
  [Proof].GetMethod('Prepare',$private).Invoke($null,@($inputfile))
  SetLong v0 1; SetLong v1 2; SetLong q0 14; SetLong q1 15
  $seq=(PrivateField seq).GetValue($null)
  $xx=(PrivateField x).GetValue($null)
  $d=(PrivateField drift).GetValue($null)
  $energy=(PrivateField energy).GetValue($null)
  $h=0; $done=0
  foreach($line in (Get-Content -LiteralPath (Join-Path $PSScriptRoot 'positive.txt'))){
    $r=[int[]]($line -split ' ')
    $a=2002+16*$h
    $h++
    if($r[0] -gt 440){continue}
    (PrivateField baseT).SetValue($null,$a)
    $sum=$xx[0]; $ss=[long]0
    $root=[long][Math]::Ceiling([Math]::Sqrt(1e8*$r[0]))
    SetLong E (($root+3840)*($root+3840))
    for($i=0;$i -lt 15;$i++){
      $b=$r[$i+1]
      $seq[$i]=$b
      $xx[$i+1]=$xx[$i]+$d[($a+$i),$b]
      $sum=$sum+$xx[$i+1]
      $ss+=$xx[$i+1].sq
      $j=$i+1
      $v=$root+[long][Math]::Ceiling([Math]::Sqrt(3600*$j*($j+1)*(2*$j+1)/6))
      $energy[$j]=$v*$v
      (PrivateField n).SetValue($null,($j+1))
      $ok=[Proof].GetMethod('dfs',$private).Invoke($null,@($j,$sum,$ss))
      if(-not $ok){throw "Witness rejected at $a prefix $j"}
    }
    $done++
  }
  Write-Output "Tight=$mode positive: $done / $h applicable blocks accepted"
}
