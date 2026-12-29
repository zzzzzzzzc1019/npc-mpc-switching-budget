# Recheck the complete remainder of a nominal outer tree at a second, fixed inductance.
# Every surviving weight cell transfers. Electrical state, gate history and error start afresh.
param([ValidateSet(7,10,13)][int]$E10=7, [string]$Cells='uv_7_8_0_51000_B1777_D8_U2285272063_windows_3999.txt.cells',
      [long]$Cap=2285272063,[int]$Threads=2,[int]$MaxSeconds=1200,[switch]$TestPoint)
$ErrorActionPreference='Stop'
if($Cells -notmatch '^[a-z0-9_]+\.txt\.cells$'){throw 'invalid cells file name'}
if($TestPoint){$Cells='probe.txt.cells'}
$tag="ell$($E10)_U$($Cap)_$($Cells.Split('.')[0])"
. (Join-Path $PSScriptRoot 'prove_box.ps1') -NoRun -Capture -Nano $Cap -Workers $Threads -Seconds $MaxSeconds
$inputCells=Join-Path $PSScriptRoot $Cells
if($TestPoint){
    # v=999765/1e6, w=7326/1e6 with 0<=X=v/1e4 and Y=w*1e9
    [IO.File]::WriteAllText($inputCells,"0 999765 10000000000 999765 10000000000 1 1 7326000 0 -7326000 0"+[Environment]::NewLine)
}else{
    $lines=Get-Content -LiteralPath ($inputCells -replace '\.cells$','')
    if($lines[-1] -ne 'UNRESOLVED' -or $lines[-3] -notmatch '^k=3999 live=(\d+) '){throw 'incomplete source'}
    $saved=[int]$Matches[1]
    if(([IO.File]::ReadAllLines($inputCells)).Length -ne $saved){throw 'cell count'}
    if($lines[0] -notmatch 'U_nA=(\d+)' -or [long]$Matches[1] -lt $Cap){throw 'insufficient source threshold'}
}
$sha=(Get-FileHash -LiteralPath $inputCells -Algorithm SHA256).Hash
Set-EnvelopePart "uv_$($box)_{end}.txt" "$($tag).txt"
Set-EnvelopePart "box=$box mode={mode}" "box=$tag mode={mode} cellsha=$sha"
Set-EnvelopePart "EXCLUDED box=$box" "EXCLUDED box=$tag"
Set-EnvelopePart 'public X Next(int a,int k){' 'public X Next(int a,int k,int ratio=10){'
Set-EnvelopePart '(db+(db<0?-20670:20670))/41340' '(10*db+(db<0?-20670L:20670L)*ratio)/(41340L*ratio)'
Set-EnvelopePart '(dc+(dc<0?-20670:20670))/41340' '(10*dc+(dc<0?-20670L:20670L)*ratio)/(41340L*ratio)'
$start=@'
   const int physical=E10VALUE;
   var live=new List<Node>();
   foreach(var line in File.ReadLines(Path.Combine(dir,"TRANSFER_CELLS"))){
      var u=Array.ConvertAll(line.Split(' '),long.Parse);
      if(u[2]<=0||u[4]<=0||u[1]<0||u[5]<1||u[6]<1||u.Length!=7+2*(u[5]+u[6]))throw new Exception("format");
      if(u[0]>threshold)continue; // a valid nominal SSE lower bound at the original leaf
      var c=new Cell{l=new Fr(u[1],u[2]),h=new Fr(u[3],u[4]),pos=new Line[u[5]],neg=new Line[u[6]]};
      if(c.h.Less(c.l))throw new Exception("empty slice");
      int off=7;
      for(int j=0;j<c.pos.Length;j++)c.pos[j]=new Line(u[off++],u[off++]);
      for(int j=0;j<c.neg.Length;j++)c.neg[j]=new Line(u[off++],u[off++]);
      live.Add(new Node{forced=init,last=22,cell=c});
   }
'@
Set-EnvelopePart 'var live=new List<Node>{root};' ($start.Replace('TRANSFER_CELLS',$Cells).Replace('E10VALUE',"$E10"))
Set-EnvelopePart 'var moves=options[parent.last];' 'var moves=options[parent.last];var predicted=parent.forced.Next(parent.last,k);var plant=parent.forced.Next(parent.last,k,physical);'
Set-EnvelopePart 'parent.forced.Next(step.index,k+1)' 'predicted.Next(step.index,k+1)'
Set-EnvelopePart 'if(Math.Abs(f.x.d)>' 'var y=new Score(plant.Next(f.id,k+1,physical),k+2,f.id,f.m); if(Math.Abs(y.x.d)>'
Set-EnvelopePart 'Math.Max(0,f.i-f.ei)' 'Math.Max(0,y.i-y.ei)'
Set-EnvelopePart 'last=f.id,forced=f.x,cell=cell' 'last=f.id,forced=plant,cell=cell'
Add-Type -TypeDefinition $src -CompilerOptions '/optimize','/checked+'
[Recheck]::Run($PSScriptRoot,1,$Workers,$Limit,$Last,0)
