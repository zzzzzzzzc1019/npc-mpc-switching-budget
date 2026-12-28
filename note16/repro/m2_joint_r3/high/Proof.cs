// Independent-window exclusion certificate. All integers checked via /checked+.
// One fixed ell=.7 and clock-indexed reference from the prescribed synthetic model.
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
public static class Proof {
 const long Q=10000,delta=60;
 struct V{
   public long a,b,c;
   public V(long x,long y,long z){a=x;b=y;c=z;}
   public static V operator+(V x,V y)=>new V(x.a+y.a,x.b+y.b,x.c+y.c);
   public static V operator-(V x,V y)=>new V(x.a-y.a,x.b-y.b,x.c-y.c);
   public static V operator*(long s,V y)=>new V(s*y.a,s*y.b,s*y.c);
   public static V operator/(V y,long s)=>new V(y.a/s,y.b/s,y.c/s);
   public long Dot(V o)=>a*o.a+b*o.b+c*o.c;
   public long sq=>Dot(this);
   public long norm=>Root(sq);
 }
 static long Root(long z){
   if(z==0)return 0;
   long x=(long)Math.Sqrt(z);
   if(x*x<z)x++;
   if(x*x<z||(x-1)*(x-1)>=z)throw new Exception("sqrt");
   return x;
 }
 static long Low(long num,long den)=>num>=0?num/den:-((-num+den-1)/den);
 static long Up(long num,long den)=>-Low(-num,den);
 static V[] r=new V[4002],F=new V[27],h=new V[27],Us=new V[27],x=new V[30];
 static V[,] drift=new V[4001,27],nhat=new V[4001,27],prev=new V[4001,27];
 static int[,] m=new int[27,27];
 static int[][] leg=new int[27][];
 static int[] seq=new int[30];
 static long[,] dn=new long[27,27],sn=new long[27,27],du=new long[27,27],ds=new long[27,27];
 static V[,] uv=new V[27,27];
 static long E,v0,v1,q0,q1;
 static int n,baseT;
 static long nodes;
 public static bool Tight=false;
 static long[] energy=new long[30];
 static long sNorm(V x)=>Tight?Root(x.sq*10000):100*x.norm;
 static bool ok(int t,V mean,long rad){
    long L=-8*Q,U=8*Q,D=0; V H=new V();
    for(int j=0;j<t;j++){
      int z=baseT+j,p=j==0?0:seq[j-1],b=seq[j];
      V y=x[j]-mean,i=y+r[z];
      long er=delta*j;
      if(j>0){
        var ihat=i-prev[z,p];
        var ghat=h[b].Dot(ihat)/132;
        var yhat=y+nhat[z,b]-prev[z,p];
        long err=rad+er+(Tight?80:300);
        long ymag=yhat.norm;
        V H2=2*H+h[b];
        foreach(int k in leg[p]){
          if(k==b)continue;
          int dm=m[p,b]-m[p,k];
          V u=uv[b,k];
          long inc=2*yhat.Dot(u)+ds[b,k]+2*err*du[b,k]+140*(ymag+err+du[b,k]+100);
          long req=dm*(dm>0?q0:q1)*Q*Q-inc;
          long gk=h[k].Dot(ihat)/132;
          long P=ghat-gk,spread=Up(dn[b,k]*err,13200)+2;
          long pp=P+spread,mm=P-spread;
          long bias=2*D+ghat+gk;
          long limit=Up(sNorm(H2+h[k])*rad+sn[b,k]*(er+(Tight?80:300)),13200)+Up(4*j*(er+10),100)+2*j+2;
          if(req>0){
            bool pl=pp>0&&v1*pp*(2*U-bias+limit)>=req;
            bool mi=mm<0&&v1*mm*(2*L-bias-limit)>=req;
            if(!pl&&!mi)return false;
            if(!mi)L=Math.Max(L,Low(bias-limit+Low(req,pp*v1),2));
            if(!pl)U=Math.Min(U,Up(bias+limit-Low(req,-mm*v1),2));
          }else if(v0>0){
            if(mm>0)L=Math.Max(L,Low(bias-limit+Low(req,mm*v0),2));
            else if(pp<0)U=Math.Min(U,Up(bias+limit-Low(req,-pp*v0),2));
          }
          if(L>U)return false;
        }
      }
      D+=h[b].Dot(i)/132;H=H+h[b];
      long eta=Up(sNorm(H)*rad,13200)+Up(2*(er+10)*(j+1),100)+j+1;
      L=Math.Max(L,D-8*Q-eta);U=Math.Min(U,D+8*Q+eta);
      if(L>U)return false;
    }
    return true;
 }
 static bool dfs(int t,V sum,long ss){
   nodes++;
   V mean=sum/(t+1);
   long rem=(Tight?energy[t]:E)-ss+Up(sum.sq,t+1);
   if(rem<0)return false;
   long rad=Root(Up(rem,t+1))+2;
   if(!ok(t,mean,rad))return false;
   if(t==n-1)return true;
   foreach(int j in leg[t==0?13:seq[t-1]]){
     x[t+1]=x[t]+drift[baseT+t,j]; seq[t]=j;
     if(dfs(t+1,sum+x[t+1],ss+x[t+1].sq))return true;
   }
   return false;
 }
 static void Prepare(string file){
   var text=File.ReadAllLines(file);
   V[] raw=new V[4002];
   for(int t=0;t<4002;t++){
     var z=text[t+1].Split(' ').Select(long.Parse).ToArray();
     raw[t]=new V(z[0],z[1],z[2]);r[t]=raw[t]/10000;
     if(z.Sum()!=0||z.Any(w=>Math.Abs(w)>8200000000L))throw new Exception("input");
     if(t>0&&(raw[t]-raw[t-1]).norm>31500000)throw new Exception("reference");
   }
   for(int j=0;j<27;j++){
     int aa=j/9-1,bb=j/3%3-1,cc=j%3-1;
     var s=new V(aa,bb,cc);
     var o=new V(1-Math.Abs(aa),1-Math.Abs(bb),1-Math.Abs(cc));
     F[j]=3*s-(s.a+s.b+s.c)*new V(1,1,1);
     Us[j]=(3000*Q)*F[j]/1378;
     h[j]=3*o-(o.a+o.b+o.c)*new V(1,1,1);
     for(int t=2002;t<=4000;t++){
       drift[t,j]=(9646*(raw[t]-raw[t+1])+999*raw[t]-30000L*100000000*F[j])/(9646*10000L);
       nhat[t,j]=(13780*(raw[t]-raw[t+1])+999*raw[t]-30000L*100000000*F[j])/(13780*10000L);
       if(t>2002)prev[t,j]=(3*(drift[t-1,j]+r[t]-r[t-1]))/10;
     }
     var list=new List<int>();
     for(int k=0;k<27;k++){
       int x=Math.Abs(aa-(k/9-1)),y=Math.Abs(bb-(k/3%3-1)),z=Math.Abs(cc-(k%3-1));
       m[j,k]=x+y+z;
       if(Math.Max(x,Math.Max(y,z))<=1)list.Add(k);
     }
     leg[j]=list.OrderBy(k=>m[j,k]).ToArray();
   }
   for(int j=0;j<27;j++)for(int k=0;k<27;k++){
      dn[j,k]=sNorm(h[j]-h[k]);sn[j,k]=sNorm(h[j]+h[k]);
      uv[j,k]=Us[j]-Us[k];du[j,k]=uv[j,k].norm;ds[j,k]=uv[j,k].sq;
   }
 }
 public static string Certify(string file,int length,int vmin,int vmax,int wmin,int wmax,int[] rates,string folder){
   if(length<2||length>20||vmin<0||vmin>vmax||wmin<0||wmin>wmax)throw new Exception("configuration");
   n=length;
   v0=vmin;v1=vmax;q0=wmin;q1=wmax;
   Prepare(file);nodes=0;
   var timer=System.Diagnostics.Stopwatch.StartNew();
   long total=0;var energies=new List<int>();
   for(int t=2002;t<=4002-n;t+=n){
      baseT=t;
      int best=0;
      foreach(int rate in rates){
          if(rate<1||length*rate>440)throw new Exception("energy");
          long root=Root(n*rate*Q*Q)+delta*n*Root(n*Q*Q)/Q+1;
          E=root*root;
          for(int j=0;j<n;j++){
             long r=Root(n*rate*Q*Q)+Root(delta*delta*j*(j+1)*(2*j+1)/6);
             energy[j]=r*r;
          }
          if(!dfs(0,new V(),0)){best=n*rate;break;}
      }
      energies.Add(best);total+=best;
   }
   string res=$"length={n} rates={string.Join(",",rates)} v={vmin}..{vmax} q={wmin}..{wmax} nodes={nodes} sum={total}";
   File.WriteAllLines(Path.Combine(folder,$"{(Tight?"tight":"cert")}_{n}_{vmin}_{vmax}_{wmin}_{wmax}.txt"),new[]{res,string.Join(" ",energies)});
   return res+$" seconds={timer.Elapsed.TotalSeconds:F3}";
 }
 public static string Run(string file,int length,int vmin,int vmax,int wmin,int wmax,int rate,int gap,bool save,string folder){
   Tight=false;
   if(length<2||length>20||rate<1||length*rate>440||gap<1||vmin<0||vmin>vmax||wmin<0||wmin>wmax)throw new Exception("configuration");
   n=length;
   long root=Root(n*rate*Q*Q)+delta*n*Root(n*Q*Q)/Q+1;
   E=root*root;
   v0=vmin;v1=vmax;q0=wmin;q1=wmax;
   Prepare(file);
   var timer=System.Diagnostics.Stopwatch.StartNew();
   int possible=0,total=0;
   var signs=new List<int>();
   for(int t=2002;t<=4002-n;t+=gap){
      total++;baseT=t;
      bool sol=dfs(0,new V(),0);
      if(sol)possible++;else signs.Add(t);
   }
   var res=$"n={n} rate={rate} {vmin}..{vmax} {wmin}..{wmax} count={possible}/{total}, nodes={nodes}, seconds={timer.Elapsed.TotalSeconds:F3}, sum={(total-possible)*n*rate}";
   if(save&&gap==n)File.WriteAllLines(Path.Combine(folder,$"block_{n}_{rate}_{vmin}_{vmax}_{wmin}_{wmax}.txt"),new[]{res,string.Join(" ",signs)});
   nodes=0;
   return res;
 }
}
