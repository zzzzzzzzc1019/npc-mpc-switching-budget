# Adapted from ../h7_bound_audit/run.ps1. No physical suffix table, no early-axis pruning.
param([int]$Vlo=30,[int]$Vhi=35,[int]$Qlo=0,[int]$Qhi=66000,[int]$Workers=2,[int]$Limit=235000,
      [int]$Budget=1777,[int]$Vmax=8,[long]$Nano=2328749103,[int]$Seconds=2200,[switch]$Capture,[switch]$NoRun)
$ErrorActionPreference='Stop'
$Last=3999
if($Vlo -lt 0 -or $Vhi -lt $Vlo -or $Qlo -lt 0 -or $Qhi -lt $Qlo -or $Budget -lt 0 -or $Nano -lt 1 -or $Vmax -lt 1){throw "invalid box"}
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass="BelowNormal"
$base=Join-Path $PSScriptRoot "../m2_joint_r3/tails"
if(Test-Path -LiteralPath (Join-Path $PSScriptRoot 'Recheck.cs')){$base=$PSScriptRoot}
$src=Get-Content (Join-Path $base "Recheck.cs") -Raw
function Set-EnvelopePart([string]$f,[string]$g){
 if($script:src.IndexOf($f) -lt 0 -or $script:src.IndexOf($f) -ne $script:src.LastIndexOf($f)){throw $f}
 $script:src=$script:src.Replace($f,$g)
}
$stem="B$($Budget)_D$($Vmax)_U$($Nano)"
$box="$($Vlo)_$($Vhi)_$($Qlo)_$($Qhi)_$stem"
if ($true) {
    $box += "_windows"
    if($Last -gt 3999){throw "history supports 4000 commands only"}
    $class=@'
 sealed class History {
   public int count;
   public byte[] data=new byte[500];
   public int Read(int n){return (data[n>>2]>>(2*(n&3)))&3;}
   public History Add(int k,int m) {
     if(k>=2000||m<0||m>3||count<k||count>k+1)throw new Exception("unexpected prefix");
     History result=this;
     // At k<2000 there is exactly one parent per history. First surviving child
     // extends it in place, all surviving siblings copy and overwrite that slot.
     if(count>k){
        result=new History();
        Array.Copy(data,result.data,(k>>2)+1);
     }
     int i=k>>2, p=(k&3)*2;
     result.data[i]=(byte)((result.data[i]&~(3<<p))|(m<<p));
     result.count=k+1;
     return result;
   }
 }
 struct Node{ public History hist;
'@
    Set-EnvelopePart 'struct Node{' $class
    Set-EnvelopePart 'if(k<2000&&spent>1777){b++;continue;}' 'if(k>=2000)spent-=parent.hist.Read(k-2000); if(spent>budgetCap){b++;continue;}'
    Set-EnvelopePart 'last=f.id,forced=f.x,cell=cell,spent=spent,sum=sum,shadow=gone' 'last=f.id,forced=f.x,cell=cell,spent=spent,sum=sum,shadow=gone,hist=(k<2000?(parent.hist??new History()).Add(k,f.m):parent.hist)'
}
Set-EnvelopePart 'l=new Fr(0,1),h=new Fr(10000,H),pos=new[]{new Line(0,0)},neg=Array.Empty<Line>()' "l=new Fr($Vlo,10000L),h=new Fr($Vhi,10000L),pos=new[]{new Line(1000L*$Qlo,0)},neg=new[]{new Line(-1000L*$Qhi,0)}"
Set-EnvelopePart 'if(a==0)return false;' '/* both endpoints retained */'
Set-EnvelopePart 'cell.Append(dz,g.i+g.ei-f.i+f.ei,f.m-g.m)' 'cell.Append(g.i+g.ei-f.i+f.ei,dz,f.m-g.m)'
Set-EnvelopePart 'tail_{H}_{mode}_{end}.txt' "uv_$($box)_{end}.txt"
Set-EnvelopePart 'EXCLUDED v>={H}' "EXCLUDED box=$box"
Set-EnvelopePart 'H={H} mode={mode}' "box=$box mode={mode}"


if($base -eq $PSScriptRoot){
    Set-EnvelopePart 'Path.Combine(dir,"input.txt")' 'Path.Combine(dir,"../input.txt")'
}else{
    Set-EnvelopePart 'Path.Combine(dir,"input.txt")' 'Path.Combine(dir,"../m2_joint_r3/tails/input.txt")'
}

Set-EnvelopePart 'string log;' "string log;const int budgetCap=$Budget;"
Set-EnvelopePart 'threshold=(long)' "U=$($Nano)L; threshold=(long)"
Set-EnvelopePart '8*Q+150000' "$Vmax*Q+150000"
Set-EnvelopePart 'if(live.Count>limit)break;' "if(live.Count>limit||watch.Elapsed.TotalSeconds>$Seconds)break;"
Set-EnvelopePart 'Print("UNRESOLVED");' 'Print("alive_sse_lower="+live.Min(t=>t.sum));Print("UNRESOLVED");'
if($Capture){
    $writePatches=@'
if(live.Count<=100000){
    using(var f = new StreamWriter(log+".cells")){
       foreach(var u in live){
          var c=u.cell;
          f.Write($"{u.sum} {c.l.n} {c.l.d} {c.h.n} {c.h.d} {c.pos.Length} {c.neg.Length}");
          foreach(var v in c.pos)f.Write($" {v.a} {v.b}");
          foreach(var v in c.neg)f.Write($" {v.a} {v.b}");
          f.WriteLine();
       }
    }
}
Print("UNRESOLVED");
'@
    Set-EnvelopePart 'Print("UNRESOLVED");' $writePatches
}
if(!$NoRun){
    Add-Type -TypeDefinition $src -CompilerOptions '/optimize','/checked+'
    [Recheck]::Run($PSScriptRoot,1,$Workers,$Limit,$Last,0)
}
