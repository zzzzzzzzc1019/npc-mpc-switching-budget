param([Parameter(Mandatory=$true)][string]$Source,
      [Parameter(Mandatory=$true)][string]$Dir,
      [int]$First=7000,[int]$Last=13000,[int]$Batch=500,[string]$Prefix='band',
      [int]$LowerQ=7392,[int]$WidthMilli=705)
$ErrorActionPreference='Stop'
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
$txt=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot '../tube/TubeCheck.cs')
function Replace-ComparisonExpression([string]$Old,[string]$New) {
    if($script:txt.IndexOf($Old) -lt 0 -or $script:txt.IndexOf($Old) -ne $script:txt.LastIndexOf($Old)){throw "Expected one match for $Old"}
    $script:txt=$script:txt.Replace($Old,$New)
}
Replace-ComparisonExpression 'if(q==7423 && ell==7048)continue;' 'if(ell==7013 || ell==7041)continue;'
Replace-ComparisonExpression 'long nodes=0' "B dq=(DD/1000)*N*$WidthMilli; long nodes=0"
Replace-ComparisonExpression 'rows[i].left-rows[min].left<=tol || rows[i].right-rows[min].right<=tol' 'rows[i].left-rows[min].left<=tol+Math.Max(0,rows[min].m-rows[i].m)*dq || rows[i].right-rows[min].right<=tol+Math.Max(0,rows[min].m-rows[i].m)*dq'
Replace-ComparisonExpression 'B dl=w.left-x.left+tol,dr=w.right-x.right+tol;' 'B relax=tol+Math.Max(0,w.m-x.m)*dq;B dl=w.left-x.left+relax,dr=w.right-x.right+relax;'
if($WidthMilli -ne 705 -or $LowerQ -ne 7392 -or $Batch -lt 1){throw 'invalid parameters'}
Add-Type -TypeDefinition $txt -CompilerOptions '/checked+','/optimize+'
foreach($k in 0..([math]::Floor(($Last-$First)/$Batch))){
    $f=$First+$Batch*$k
    $t=[math]::Min([int]($f+$Batch-1),[int]$Last)
    [TubeCheck]::Run($Source,(Join-Path $Dir 'domain.csv'),(Join-Path $Dir "$Prefix$f.csv"),$LowerQ,$f,$t,1,"5131853413635",250000)
}
