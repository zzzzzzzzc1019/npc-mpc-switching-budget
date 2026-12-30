param(
    [ValidateSet('kernel','all')][string]$Mode='kernel',
    [string]$LeanBin='',
    [string]$Python=''
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$prevPath=$env:Path
$prevThreads=$env:LEAN_NUM_THREADS
Push-Location -LiteralPath $PSScriptRoot
try {
    if($LeanBin){$env:Path=(Resolve-Path -LiteralPath $LeanBin).Path+[IO.Path]::PathSeparator+$env:Path}
    $env:LEAN_NUM_THREADS='3'
    $v=& lean --version
    if($LASTEXITCODE -ne 0 -or ($v -notmatch 'version 4\.19\.0\b')){throw "Expected Lean 4.19.0, got $v"}
    Write-Output $v
    if($Python){
        & $Python -B scripts/export_data.py --check
        if($LASTEXITCODE -ne 0){throw 'Input export mismatch'}
        & $Python -B scripts/export_grid.py
        if($LASTEXITCODE -ne 0){throw 'Grid export mismatch'}
        & $Python -B scripts/export_peak.py --check
        if($LASTEXITCODE -ne 0){throw 'Peak export mismatch'}
    }
    $files=@('Npc.lean') + @(Get-ChildItem -LiteralPath Npc -Filter '*.lean' -File -Recurse | ForEach-Object FullName)
    if(Select-String -LiteralPath $files -Pattern '\b(sorry|admit|axiom|native_decide|ofReduceBool)\b' -Quiet){
        throw 'Inspect declarations before using this source.'
    }
    & lake build
    if($LASTEXITCODE -ne 0){throw 'Lean build failed'}
    $proof=& lake env lean scripts/Inspect.lean
    if($LASTEXITCODE -ne 0){$proof;throw 'Inspection failed'}
    $reports=@($proof | Where-Object {$_ -match 'depends on axioms:|does not depend on any axioms'})
    $want=@(Select-String -LiteralPath 'scripts/Inspect.lean' -Pattern '^#print axioms ').Count
    if($reports.Count -ne $want -or $want -eq 0){throw 'Incomplete dependency report'}
    foreach($line in $reports){
        if($line -match 'does not depend on any axioms'){continue}
        if($line -notmatch 'depends on axioms: \[([^\]]+)\]$'){throw $line}
        foreach($item in ($Matches[1] -split ', ')){
            if($item -notin @('propext','Classical.choice','Quot.sound')){throw $line}
        }
    }
    Write-Output "PASS kernel project and $want dependency checks. Global optimality is conditional on Audit."
    if($Mode -eq 'all'){
        & lake env lean --run scripts/Replay.lean data/direct
        if($LASTEXITCODE -ne 0){throw 'Archived commands failed the gate replay'}
        & lake env lean --run scripts/ReplayPhysical.lean
        if($LASTEXITCODE -ne 0){throw 'Numerical witness replay failed'}
        Write-Output 'PASS runtime checks. They do not discharge the remaining Audit hypotheses.'
    }
} finally {
    $env:Path=$prevPath
    $env:LEAN_NUM_THREADS=$prevThreads
    Pop-Location
}
