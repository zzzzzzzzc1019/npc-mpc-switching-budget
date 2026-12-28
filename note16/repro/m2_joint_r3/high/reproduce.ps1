param([string] $InputTable="", [switch] $Smoke, [int] $Index=0)
$ErrorActionPreference="Stop"
if([string]::IsNullOrWhiteSpace($InputTable)){
  $InputTable = Join-Path $PSScriptRoot 'input.txt'
  if(-not(Test-Path -LiteralPath $InputTable)){
    $InputTable = Join-Path $PSScriptRoot '../../m2_joint_r1/input.txt'
  }
}
$InputTable=(Resolve-Path -LiteralPath $InputTable).Path
if((Get-Content -LiteralPath $InputTable -TotalCount 1) -ne "2328749103"){throw "Unexpected incumbent"}
$rows=@(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'short_certificate.json') -Raw | ConvertFrom-Json)
if ($rows.Count -ne 33) {throw "Expected 33 rectangles"}
Add-Type -Path (Join-Path $PSScriptRoot 'Proof.cs') -CompilerOptions '/optimize','/checked+'
$folder=New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot 'rerun')
$ids=1..33
if($Smoke){$ids=@(1,13,24)}
if($Index -gt 0 -and $Index -le 33){$ids=@($Index)}
foreach ($id in $ids){
  $row=$rows[$id-1]; [Proof]::Tight=[bool]$row.tight
  $msg=[Proof]::Certify($InputTable,16,$row.v0,$row.v1,$row.q0,$row.q1,[int[]]$row.rates,$folder.FullName)
  $prefix=if ($row.tight) {'tight'} else {'cert'}
  $path=Join-Path $folder.FullName ("{0}_16_{1}_{2}_{3}_{4}.txt" -f $prefix,$row.v0,$row.v1,$row.q0,$row.q1)
  $out=Get-Content -LiteralPath $path
  if(($out[1] -ne ($row.blocks -join " ")) -or $msg -notlike "* nodes=$($row.nodes) sum=$($row.sse) *"){
    throw "Mismatch at rectangle $id"
  }
  Write-Output "Verified rectangle $id/33 $msg"
}
