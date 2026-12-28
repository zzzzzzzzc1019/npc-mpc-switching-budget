// Outer real-v necessary conditions, one integral q and one fixed plant per pass.
// Traversal includes all possible tie winners. It never accepts an unresolved branch.
using System;
using System.Linq;
using System.Collections.Generic;
using System.IO;
using System.Diagnostics;
using B = System.Numerics.BigInteger;

public static class TubeCheck {
    public const long N=10000000000000000L;
    static int current;static long visits;static B D,V,DD,lim,scale;
    static B[][] input;
    static int[][] levels;
    static B[] Parse(string line) => Array.ConvertAll(line.Split(' '), B.Parse);
    static B Floor(B val,int n)=>val.Sign<0?(val-n+1)/n:val/n;
    static B Sq(B x){if(B.Abs(x)>=lim)throw new Exception("norm");return x*x;}
    static B Grow(B b) => (1014*b+999)/1000+1000000;
    struct X {
        public B a,b,c,h;
        public X(B aa,B bb,B cc,B hh){a=aa;b=bb;c=cc;h=hh;}
        public X Step(int s,B[] e,int i,int ell=10000) {
            int[] w=levels[s];
            B pp=V+h,mm=h-V;
            B v0=w[0]==0?0:(w[0]>0?pp:mm),v1=w[1]==0?0:(w[1]>0?pp:mm),v2=w[2]==0?0:(w[2]>0?pp:mm);
            B z=5*(v0+v1+v2);
            int d=ell==10000 ? 41340 : 41340*ell;
            int t=ell==10000 ? 1 : 10000;
            return new X(a+Floor(t*(30*e[i]-3*a-15*v0+z),d),b+Floor(t*(30*e[i+1]-3*b-15*v1+z),d),
               c+Floor(t*(30*e[i+2]-3*c-15*v2+z),d),
               h-Floor((w[0]==0?a:0)+(w[1]==0?b:0)+(w[2]==0?c:0),44));
        }
        public B Cost(B[] e) => Sq(a-e[6])+Sq(b-e[7])+Sq(c-e[8]);
    }
    struct Node { public X x;public int s,k,acc; public long l,r; public B ss,hi;public bool risk; }
    struct Score{ public int s,m; public B left,right,z; }
    static long[] starts,ends;
    // Intersect with the convex hull of all overlapping pieces.
    static bool Intersect(ref long l,ref long r) {
        int a=Array.BinarySearch(ends,l); if(a<0)a=~a;
        int b=Array.BinarySearch(starts,r); if(b<0)b=~b-1;
        if(b<a)return false;
        l=Math.Max(l,starts[a]);r=Math.Min(r,ends[b]);return l<=r;
    }
    static void Write(StreamWriter file,long l,long r,int k,char why,int mw,B zv,B low,B up) {
        file.WriteLine($"{current},{l},{r},{k},{why},{mw},{zv*1000000000/D},{low/scale},{(up+scale-1)/scale}");
    }
    public static void Run(string source,string spans,string path,int q,int first,int last,int stride,string cost,long maxnodes){
        if(stride<1 || last>13000 || first<7000 || first>last)throw new Exception("domain");
        if(File.Exists(path) || File.Exists(path+".tmp"))throw new Exception("would overwrite");
        int ell=first;
        if(ell<7000 || ell>13000 || q<0 || maxnodes<1)throw new Exception("args");
        var lines=File.ReadAllLines(source);
        B[] z=Parse(lines[0]);D=z[0];V=z[1];DD=D*D;lim=100000*D;scale=6000*DD/1000000000000L;
        if(z.Length!=37 || D!=B.Pow(10,70))throw new Exception("seed");
        input=lines.Skip(1).Take(3970).Select(Parse).ToArray();
        levels=lines.Skip(3971).Select(t=>Array.ConvertAll(t.Split(' '),int.Parse)).ToArray();
        if(levels.Length!=27)throw new Exception("states");
        var clock=Stopwatch.StartNew();int runs=0;visits=0;
        using(var file=new StreamWriter(path+".tmp")){
        file.WriteLine("e4,lo16,hi16,k,reason,M,absDLo9,mseLo12,mseHi12");
        var steps=File.ReadAllLines(spans).Select(t=>Array.ConvertAll(t.Split(','),long.Parse)).ToArray();
        starts=steps.Select(a=>a[0]).ToArray();ends=steps.Select(a=>a[1]).ToArray();
        for(int h=0;h<starts.Length;h++)if(starts[h]<0 || starts[h]>ends[h] || ends[h]>90*N || (h>0 && ends[h-1]>=starts[h]))throw new Exception("invalid input ranges");
        B target=B.Parse(cost)*scale;
        var hist=new int[4001];
        for(int i=0;i<30;i++)hist[i+1]=hist[i]+(int)z[7+i];
        var root=new Node{x=new X(z[2],z[3],z[4],z[5]),s=(int)z[6],k=30,acc=hist[30],l=starts[0],r=ends.Last()};
        var st=new Stack<Node>();
        var rows=new Score[27];var err=new B[4000];var ve=new B[4000];var upper=new B[4000];
        B b=1;
        for(int k=30;k<=3999;k++){
            b=Grow(b);B u=Grow(b);if(10*u>=D)throw new Exception("precision");
            err[k]=5000000*u*D;ve[k]=10*u;
            upper[k]=1200*err[k]*(N+ends.Last());
        }
        long nodes=0,leaves=0,un=0,fail=0,ok=0;
        var timer=Stopwatch.StartNew();
        for(ell=first;ell<=last;ell+=stride){
            if(q==7423 && ell==7048)continue;
            current=ell;nodes=0;runs++;st.Push(root);
            while(st.Count>0) {
                var p=st.Pop();
                int k=p.k;hist[k]=p.acc;
                if(nodes>=maxnodes){Write(file,p.l,p.r,k,'?',0,0,0,0);un++;continue;}
                nodes++;
                if(nodes%1000000==0)Console.WriteLine($"{q} {ell} {nodes} {p.l} {p.r} {k} {timer.Elapsed.TotalSeconds:F1}s");
                var e=input[k-30]; X nom=p.x.Step(p.s,e,0),real=ell==10000?nom:p.x.Step(p.s,e,0,ell);
                if(k==30 && B.Abs(real.h)+ve[k]>8*D)throw new Exception("latched");
                var s=levels[p.s];int n=s[3];B tol=upper[k];
                int min=0;
                for(int i=0;i<n;i++){
                    int a=s[4+2*i],m=s[5+2*i];var u=nom.Step(a,e,3);
                    B iz=600*Sq(u.h),ii=600*u.Cost(e)+DD*q*m;
                    B left=ii*N+iz*p.l, right=left+iz*(p.r-p.l);
                    rows[i]=new Score{s=a,m=m,left=left,right=right,z=iz};
                    if(left<rows[min].left)min=i;
                }
                bool sole=true;
                for(int i=0;i<n;i++)if(i!=min && (rows[i].left-rows[min].left<=tol || rows[i].right-rows[min].right<=tol)){sole=false;break;}
                int retained=0;
                for(int a=0;a<n;a++){
                    if(sole && a!=min)continue;
                    long l=p.l,r=p.r;
                    ref var x=ref rows[a];
                    if(!sole)for(int j=0;j<n;j++){
                        if(j==a)continue;
                        ref var w=ref rows[j];
                        B dl=w.left-x.left+tol,dr=w.right-x.right+tol;
                        if(dl.Sign<0){
                            if(dr.Sign<0)goto skip;
                            l=Math.Max(l,p.l+(long)((-dl)/(w.z-x.z)));
                        }else if(dr.Sign<0){
                            r=Math.Min(r,p.r-(long)((-dr)/(x.z-w.z)));
                        }
                        if(l>r)goto skip;
                    }
                    if(!sole && !Intersect(ref l,ref r))goto skip;
                    retained++;
                    X measure=real.Step(x.s,e,3,ell);
                    B d=B.Max(0,B.Abs(measure.h)-ve[k]);
                    int tot=p.acc+x.m,mw=tot-hist[Math.Max(0,k+1-2000)];
                    B low=p.ss,up=p.hi;
                    bool risk=p.risk||B.Abs(measure.h)+ve[k]>8*D;
                    if(k>=2000){B actual=measure.Cost(e);low+=B.Max(0,actual-err[k]);up+=actual+err[k];}
                    char why=mw>1777?'M':d>8*D?'V':low>target?'R':'S';
                    if(why!='S' || k==3999){
                        if(why=='S' && (risk || up>target-scale))why='?';
                        Write(file,l,r,k,why,mw,d,low,up);leaves++;
                        if(why=='S')ok++;else fail++;
                    } else st.Push(new Node{x=real,s=x.s,k=k+1,acc=tot,l=l,r=r,ss=low,hi=up,risk=risk});
                    skip:;
                }
                if(retained==0)throw new Exception("missing child");
            }
        visits+=nodes;
        if(runs%25==0){file.Flush();Console.WriteLine($"ell {ell} runs={runs} cumulative={visits} seconds={clock.Elapsed.TotalSeconds:F2}");}
        }
        }
        File.Move(path+".tmp",path);
        Console.WriteLine($"FINISH {first}:{stride}:{last} n={runs} nodes={visits} seconds={clock.Elapsed.TotalSeconds:F2}");
    }
}
