// Independent nominal necessary-condition verifier. All C# arithmetic checked.
// m=0: baseline, m=1: shadow (including every baseline node), m=2: cut early, m=3: first-score frame only.
using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using System.Threading.Tasks;
using W=System.Int128;

public static class Recheck{
 const long Q=10_000_000_000_000, V=18000*Q;
 static long[,] R=new long[4002,3];
 static long U,threshold;
 static int lastScore;
 static string log;
 static void Print(string line){File.AppendAllText(log,line+"\n");Console.WriteLine(line);}
 static long Floor(W a,long d){return (long)(a>=0?a/d:-((-a+d-1)/d));}

 // Axes: a,b,c,a-b,b-c,c-a and their negatives
 static long[,] bound=new long[2003,12];
 static long Project(long a,long b,long c,int j){
   long value=(j%6) switch{0=>a,1=>b,2=>c,3=>a-b,4=>b-c,_=>c-a};
   return j<6?value:-value;
 }
 static long Ref(int n,int j){return Project(R[n,0],R[n,1],R[n,2],j);}
 static bool Impossible(long y,int j,long peak){
   // y in units Q, from frame 2002. Lower state rounding. No trajectory lookup.
   // For any given signed axis use only its own one-sided excesses.
   long rem=(long)(((W)U*U*(j%6<3?4000:12000)+9999)/10000); // tick = 1e-14
   for(int t=2002;t<=lastScore;t++){
     long e=(y-Ref(t,j))/(Q/10_000_000);
     if(e>0){if((W)e*e>rem)return true;rem-=e*e;}
     if(t==lastScore)break;
     y=Floor((W)13779*y+1000*Ref(t,j)-(W)10*peak,13780);
   }
   return false;
 }
 static void MakeBounds(){
   for(int j=0;j<12;j++){
     long peak=j%6<3?12000*Q:18000*Q;
     int l=-600000,h=600000;
     if(!Impossible(h*(Q/1000),j,peak))throw new Exception("need a larger upper bracket");
     while(h-l>1){
       int z=l+(h-l)/2;
       if(Impossible(z*(Q/1000),j,peak))h=z;else l=z;
     }
     bound[2002,j]=h*(Q/1000);
     for(int t=2001;t>=2;t--){
       W z=(W)13780*bound[t+1,j]-1000*Ref(t,j)+(W)10*peak;
       bound[t,j]=-Floor(-z,13779);
     }
     Print($"axis={j} strict_upper_2002_mA={h}");
   }
 }
 static bool Bad(long b,long c,int t){
   long a=-b-c;
   for(int j=0;j<12;j++)if(Project(a,b,c,j)>bound[t,j]+(j%6<3?20000:40000))return true;
   return false;
 }
 // Reciprocal coordinate X=10000/v, Y=6*1e9*(1e4/6)*w/v.
 // Exact rational interval endpoints. All closed for outer comparisons except X=0.
 readonly struct Fr{
   public readonly long n,d;
   public Fr(long a,long b){n=a;d=b;}
   public bool Less(Fr y)=>(W)n*y.d<(W)y.n*d;
 }
 readonly struct Line{
   public readonly long a,b;
   public Line(long u,long v){a=u;b=v;}
   public bool Le(Line y,Fr t)=>(W)(a-y.a)*t.d+(W)(b-y.b)*t.n<=0;
 }
 struct Cell{
   public Fr l,h;
   // Store f<=Y and g<=-Y, so same-polarity envelopes are maxima.
   public Line[] pos,neg;
   bool Slice(long a,long b){
     if(a<0){
       if(b<=0)return false;
       var x=new Fr(-a,b); if(h.Less(x))return false;
       if(l.Less(x))l=x;
     }else if(b<0){
       if(a==0)return false;
       var x=new Fr(a,-b);if(x.Less(l))return false;
       if(x.Less(h))h=x;
     }
     return true;
   }
   public bool Append(long z,long i,int dm){
     // dm*Y <= 6*(z+iX)
     if(dm==0)return Slice(z,i);
     long f=-6/Math.Abs(dm);
     Line line=new Line(z*f,i*f);
     var opp=dm<0?neg:pos;
     foreach(var g in opp)if(!Slice(-g.a-line.a,-g.b-line.b))return false;
     var same=dm<0?pos:neg;
     int add=1;
     foreach(var g in same){
       if(line.Le(g,l)&&line.Le(g,h))return true;
       if(!g.Le(line,l)||!g.Le(line,h))add++;
     }
     Line[] keep=new Line[add];keep[0]=line;
     if(add>1){int at=1;foreach(var g in same)if(!g.Le(line,l)||!g.Le(line,h))keep[at++]=g;}
     if(dm<0)pos=keep;else neg=keep;
     return true;
   }
 }
 static readonly int[,] sw=new int[27,3];
 static readonly int[] masks=new int[27],bc=new int[27],cc=new int[27];
 static readonly long[] bv=new long[27],cv=new long[27];
 static (int index,int cost)[][] options=new (int,int)[27][];
 static void Prepare(){
   for(int j=0;j<27;j++){
     int a=sw[j,0]=j/9-1,b=sw[j,1]=(j/3)%3-1,c=sw[j,2]=j%3-1;
     int sa=Math.Abs(a),sb=Math.Abs(b),sc=Math.Abs(c);
     masks[j]=(1-sa)+2*(1-sb)+4*(1-sc);if(masks[j]==7)masks[j]=0;
     bv[j]=5*(a+c-2*b)*V;cv[j]=5*(a+b-2*c)*V;
     bc[j]=5*(sa+sc-2*sb);cc[j]=5*(sa+sb-2*sc);
   }
   for(int j=0;j<27;j++){
     var list=new List<(int,int)>();
     for(int i=26;i>=0;i--){
       int m=0;
       for(int p=0;p<3;p++){
         int d=Math.Abs(sw[i,p]-sw[j,p]);
         if(d>1){m=10;break;}m+=d;
       }
       if(m<4)list.Add((i,m));
     }
     options[j]=list.ToArray();
   }
 }
 struct X{
   public long b,c,d;
   public X Next(int a,int k){
     int mask=masks[a];
     long neutral=((mask&1)!=0?-b-c:0)+((mask&2)!=0?b:0)+((mask&4)!=0?c:0);
     W db=(W)3000*R[k,1]-3*b+bv[a]+bc[a]*d;
     W dc=(W)3000*R[k,2]-3*c+cv[a]+cc[a]*d;
     return new X{b=b+(long)((db+(db<0?-20670:20670))/41340),
       c=c+(long)((dc+(dc<0?-20670:20670))/41340),
       d=d-(neutral+(neutral<0?-22:22))/44};
   }
 }
 struct Score{
   public long i,z,ei,ez;
   public int m,id;
   public X x;
   public Score(X p,int k,int j,int m0){
     x=p;m=m0;id=j;
     long b=x.b-R[k,1],c=x.c-R[k,2],a=-b-c;
     long d=Math.Abs(x.d);
     if(Math.Max(Math.Abs(a),Math.Max(Math.Abs(b),Math.Abs(c)))>50000*Q||d>2000*Q)throw new Exception("guard");
     W q2=(W)Q*Q;
     i=(long)(((W)a*a+(W)b*b+(W)c*c+q2/200000)/(q2/100000));
     z=(long)(((W)d*d+q2/2000000000)/(q2/1000000000));
     ei=2+(Math.Abs(a)+Math.Abs(b)+Math.Abs(c))/(2000*Q);
     ez=2+30*(d/Q+1);
   }
 }
 struct Node{public Cell cell;public X forced;public long sum;public int last,spent;public bool shadow;}
 public static void Run(string dir,int H,int jobs,int limit,int end,int mode){
   if(end>3999||end<0||H<1||jobs<1||jobs>12||limit<1||limit>5000000||mode<0||mode>3)
     throw new ArgumentException("unsupported run configuration");
   log=Path.Combine(dir,$"tail_{H}_{mode}_{end}.txt");
   File.WriteAllText(log,"");
   byte[] raw=File.ReadAllBytes(Path.Combine(dir,"input.txt"));
   string text=System.Text.Encoding.ASCII.GetString(raw).Replace("\r\n","\n");
   string digest=Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(
                         System.Text.Encoding.ASCII.GetBytes(text.Replace("\n","\r\n"))));
   if(digest!="23C501A4CAB3C18498D9BEE29534AE8A9BC9109C3A0109F6E7EBDEC9DD5D8EBF")
     throw new Exception("reference or upper changed");
   string[] input=text.TrimEnd('\n').Split('\n');
   U=long.Parse(input[0]);
   if(input.Length!=4003||U!=2328749103)throw new Exception("upper/input");
   threshold=(long)(((W)U*U*6000+9999999999999L)/10000000000000L);
   for(int n=0;n<=4001;n++){
     var a=input[n+1].Split(' ');long s=0;
     for(int j=0;j<3;j++){R[n,j]=long.Parse(a[j])*(Q/100000000);s+=R[n,j];}
     if(a.Length!=3||s!=0)throw new Exception("reference");
   }
   var watch=System.Diagnostics.Stopwatch.StartNew();
   lastScore=mode==3?2002:4001;
   Prepare();if(mode>0)MakeBounds();
   var init=new X{b=R[0,1],c=R[0,2],d=0};
   var root=new Node{forced=init.Next(22,0),last=22,
      cell=new Cell{l=new Fr(0,1),h=new Fr(10000,H),pos=new[]{new Line(0,0)},neg=Array.Empty<Line>()}};
   var live=new List<Node>{root};
   Print($"H={H} mode={mode} jobs={jobs} threshold={threshold} U_nA={U}");
   long visits=0,shadowVisits=0,voltage=0,budget=0,sse=0,early=0;
   int first=-1,peak=0,shadowPeak=0,shadow=1;
   for(int k=0;k<=end;k++){
     visits+=live.Count;shadowVisits+=shadow;
     int count=live.Count<256?1:jobs;
     var outp=new List<Node>[count];
     var stats=new long[count,5];
     void Process(int slot){
       int l=slot*live.Count/count,h=(slot+1)*live.Count/count;
       var list=outp[slot]=new List<Node>(h-l+64);
       Score[] scores=new Score[27];
       long d=0,b=0,e=0,a=0,alive=0;
       for(int n=l;n<h;n++){
         var parent=live[n];
         var moves=options[parent.last];
         for(int i=0;i<moves.Length;i++){
           var step=moves[i];
           scores[i]=new Score(parent.forced.Next(step.index,k+1),k+2,step.index,step.cost);
         }
         for(int i=0;i<moves.Length;i++){
           ref var f=ref scores[i];
           var cell=parent.cell;
           for(int j=0;j<moves.Length;j++){
             if(i==j)continue;
             ref var g=ref scores[j];
             long dz=masks[f.id]==masks[g.id]?0:g.z+g.ez-f.z+f.ez;
             if(!cell.Append(dz,g.i+g.ei-f.i+f.ei,f.m-g.m))goto Drop;
           }
           if(Math.Abs(f.x.d)>8*Q+150000){d++;continue;}
           int spent=parent.spent+f.m;
           if(k<2000&&spent>1777){b++;continue;}
           long sum=parent.sum+(k<2000?0:Math.Max(0,f.i-f.ei));
           if(sum>threshold){e++;continue;}
           bool gone=parent.shadow;
           if(!gone&&mode!=0&&k<2000&&Bad(f.x.b,f.x.c,k+2)){
             a++;gone=true;if(mode>=2)continue;
           }
           if(!gone)alive++;
           list.Add(new Node{last=f.id,forced=f.x,cell=cell,spent=spent,sum=sum,shadow=gone});
           Drop:;
         }
       }
       stats[slot,0]=d;stats[slot,1]=b;stats[slot,2]=e;stats[slot,3]=a;stats[slot,4]=alive;
     }
     if(count==1){Process(0);live=outp[0];}
     else{Parallel.For(0,count,Process);live.Clear();foreach(var ls in outp)live.AddRange(ls);}
     shadow=0;
     for(int a=0;a<count;a++){
       voltage+=stats[a,0];budget+=stats[a,1];sse+=stats[a,2];early+=stats[a,3];shadow+=(int)stats[a,4];
     }
     bool found=first<0&&early>0;
     if(found)first=k;
     peak=Math.Max(peak,live.Count);shadowPeak=Math.Max(shadowPeak,shadow);
     if(k%100==0||found||k==1999||k==end||live.Count==0||live.Count>limit)
       Print($"k={k} live={live.Count} shadow={shadow} visits={visits} shadowVisits={shadowVisits} peak={peak} shadowPeak={shadowPeak} voltage={voltage} budget={budget} sse={sse} early={early} first={first} seconds={watch.Elapsed.TotalSeconds:F3}");
     if(live.Count==0){Print($"EXCLUDED v>={H}");return;}
     if(live.Count>limit)break;
   }
   Print("UNRESOLVED");
 }
}
