# P1. Use identical initial-state relaxation, dynamics, D limit, time blocks, energy tests.
# Remove only the necessary comparisons that the applied action must win.
$ErrorActionPreference='Stop'
$src=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'high/Proof.cs')
if(([regex]::Matches($src,'if\(j>0\)\{')).Count -ne 1){throw "Unexpected source"}
$both=$src
$both=$both.Replace('Tight=false;'+[char]10+'   if(length','Tight=false; nodes=0;'+[char]10+'   if(length')
$both=$both.Replace('Tight=false;'+[char]13+[char]10+'   if(length','Tight=false; nodes=0;'+[char]13+[char]10+'   if(length')
if(-not $both.Contains('Tight=false; nodes=0;')){throw 'Unverified statistics reset'}
$both=$both.Replace('public static bool Tight=false;', 'public static bool Tight=false; public static bool Compare=true;').Replace('if(j>0){','if(Compare && j>0){')
Add-Type -TypeDefinition $both -CompilerOptions '/optimize','/checked+'
$inputFile=Join-Path $PSScriptRoot 'tails/input.txt'
$t=[System.IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot 'ablation')).FullName
foreach ($compare in @($false,$true)) {
    [Proof]::Compare=$compare
    $log=[Proof]::Run($inputFile,16,90,100,225,250,20,16,$false,$t)
    "Compare=$compare $log" | Tee-Object -FilePath (Join-Path $t "base_$compare.txt")
    if(-not $compare){
       foreach ($rates in @('20,16,12,8','20,18,16,14,12,10,8','19,17,15,13,11,9,7')){
         [Proof]::Tight=($rates -ne '20,16,12,8')
         $log=[Proof]::Certify($inputFile,16,0,10,200,250,[int[]]$rates.Split(','),$t)
         "Compare=$compare $log" | Tee-Object -FilePath (Join-Path $t ("nocost_"+$rates.Replace(',','_')+".txt"))
       }
    }
}
