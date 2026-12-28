// Necessary comparisons for v >= H, nominal inductance only.
// Closed outward relaxation, also keeps non-integer q. No symmetry/tie pruning.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using B=System.Numerics.BigInteger;
public static class ProjectedTail {
    static B D,V,DD,H,lim;
    static string logfile;
    static void Log(string line){Console.WriteLine(line); File.AppendAllText(logfile,line+Environment.NewLine);}
    static B[][] grid;
    static int[][] states;
    static B[] Read(string t) => Array.ConvertAll(t.Split(' '), B.Parse);
    static B Div(B a,int n) => a.Sign<0 ? (a-n+1)/n : a/n;
    struct X {
        public B a,b,c,h;
        public X(B A,B C,B E,B d) {a=A;b=C;c=E;h=d;}
        public X Next(int j, B[] e,int l) {
            var u=states[j];
            B p=V+h,n=h-V;
            B v0=u[0]==0?0:(u[0]>0?p:n),v1=u[1]==0?0:(u[1]>0?p:n),v2=u[2]==0?0:(u[2]>0?p:n);
            B z=5*(v0+v1+v2);
            return new X(a+Div(30*e[l]-3*a+z-15*v0,41340),
                         b+Div(30*e[l+1]-3*b+z-15*v1,41340),
                         c+Div(30*e[l+2]-3*c+z-15*v2,41340),
                         h-Div((u[0]==0?a:0)+(u[1]==0?b:0)+(u[2]==0?c:0),44));
        }
    }
    struct Node {
        public X x;
        public int s, count;
        public Range r;
        public B ss;
    }
    // t=Sigma/v>0, Y=6*Sigma*DD*q/(600v). Endpoints of the outer t interval are integers.
    static readonly B Sigma=B.Pow(10,36);
    struct Line {
        public B a,b;
        public Line(B c,B d){a=c;b=d;}
        public B At(B x){return a+b*x;}
    }
    struct Range {
        public B lo,hi;
        public Line[] lower,upper;
        // a + bx >= 0. Outward division, excluding t=0 only if hi=0.
        public bool Bound(B a,B b) {
            if(b.Sign==0)return a.Sign>=0;
            if(b.Sign<0){
                if(a.Sign<0 || a < -b*lo)return false;
                if(a < -b*hi)hi=(a-b-1)/(-b);
            } else if(a.Sign<0) {
                if(-a>b*hi)return false;
                if(-a>b*lo)lo=(-a)/b;
            }
            return hi.Sign>0 && lo<=hi;
        }
        // Add a lower or upper bound to Y after eliminating Y against the opposite side.
        public bool Add(Line line,bool up){
            var same=up?upper:lower;var other=up?lower:upper;
            foreach(var t in other){
                bool ok=up?Bound(line.a-t.a,line.b-t.b):Bound(t.a-line.a,t.b-line.b);
                if(!ok)return false;
            }
            int n=0,idx=0;ulong bits=0;
            if(same.Length>=63)throw new Exception("envelope size");
            B il=line.At(lo),ih=line.At(hi);
            foreach(var t in same){
                int l=t.At(lo).CompareTo(il),h=t.At(hi).CompareTo(ih);
                if(!up){l=-l;h=-h;}
                if(l<=0 && h<=0)return true;
                if(l<0 || h<0){n++;bits|=(1UL<<idx);}
                idx++;
            }
            Line[] dst=new Line[n+1];idx=0;
            for(int i=0;i<same.Length;i++)if((bits&(1UL<<i))!=0)dst[idx++]=same[i];
            dst[n]=line;
            if(up)upper=dst;else lower=dst;
            return true;
        }
        public bool Insert(B dz,B di,int dm){
            if(dm==0)return Bound(dz*Sigma,di);
            int mul=6/dm;
            if(mul*dm!=6)throw new Exception("cost");
            return Add(new Line(mul*dz*Sigma,mul*di),dm>0);
        }
    }
    struct Row {
        public B i,z,d;
        public int m,j,mask;
    }
    static B Sq(B a) {if(B.Abs(a)>=lim) throw new Exception("large");return a*a;}
    static B Grow(B b) => (1014*b+999)/1000+1000000;
    public static void Run(string path,string bound,int maxlive,int end,string log){
        logfile=log;
        File.WriteAllText(logfile,"v>="+bound+"; RMSE<=2.27; lock=False"+Environment.NewLine);
        var reader=File.ReadAllLines(path);
        var r=Read(reader[0]); D=r[0]; V=r[1];DD=D*D;H=B.Parse(bound);lim=D*100000;
        if(H<=0)throw new Exception("domain");
        grid=reader.Skip(1).Take(3970).Select(Read).ToArray();
        states=reader.Skip(3971).Select(row=>Array.ConvertAll(row.Split(' '),int.Parse)).ToArray();
        var start=new Node{x=new X(r[2],r[3],r[4],r[5]),s=(int)r[6],count=(int)r[7],
          r=new Range {lo=0,hi=(Sigma+H-1)/H,lower=new[]{new Line(0,0)},upper=new Line[0]}};
        if(end>3999 || end<30 || D!=B.Pow(10,70))throw new Exception("domain");
        var active=new List<Node>{start};
        B b=1, target=(DD/10000)*6000*51529;
        var list=new Row[27];long visits=0,M=0,R=0,vol=0;
        var timer=System.Diagnostics.Stopwatch.StartNew();
        for(int k=30;k<=end;++k){
            var e=grid[k-30];b=Grow(b);B t=Grow(b),tol=t*5000000;
            if(10*t>=D)throw new Exception("precision");
            B err=tol*D;
            var fresh=new List<Node>(active.Count+16);
            foreach(var p in active) {
                visits++;
                var s=states[p.s];var x=p.x.Next(p.s,e,0);
                int n=s[4];
                for(int a=0;a<n;a++){
                    int j=s[5+2*a],m=s[6+2*a];
                    var u=x.Next(j,e,3);
                    list[a]=new Row{j=j,m=m,mask=states[j][3],d=u.h,
                        i=Sq(u.a-e[6])+Sq(u.b-e[7])+Sq(u.c-e[8]),z=Sq(u.h)};
                    if(k==30 && m==0 && B.Abs(u.h)<=8*D+10*t)throw new Exception("hold");
                }
                for(int a=0;a<n;a++){
                    ref var i=ref list[a];
                    var g=p;
                    for(int c=0;c<n;c++) {
                        if(a==c) continue;
                        ref var j=ref list[c];
                        int dm=i.m-j.m;
                        B di=j.i-i.i+2*err;
                        B dz=i.mask==j.mask?0:j.z-i.z+2*err;
                        if(!g.r.Insert(dz,di,dm))goto next;
                    }
                    if(B.Abs(i.d)>8*D+10*t){vol++;goto next;}
                    g.count+=i.m;
                    if(k<=1999 && g.count>1777){M++;goto next;}
                    if(k>=2000)g.ss+=B.Max(0,i.i-err);
                    if(g.ss>target){R++;goto next;}
                    g.x=x;g.s=i.j;
                    fresh.Add(g);
                    next:;
                }
            }
            active=fresh;
            if(k%100==0||k==30||k==1999||k==end||active.Count==0||active.Count>maxlive)
                Log($"k={k} visits={visits} alive={active.Count} V={vol} M={M} R={R} lock=0 time={timer.Elapsed.TotalSeconds:F2}");
            if(active.Count==0){Log("ALL EXCLUDED v>="+H);return;}
            if(active.Count>maxlive)break;
        }
        Log("UNRESOLVED");
    }
}
