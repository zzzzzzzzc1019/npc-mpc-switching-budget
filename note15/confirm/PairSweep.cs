// D2 independent full-grid screen. Compile in checked mode.
// State resolution 1e-13, predicted error resolution 1e-8,
// score units 1e-14. Rounding allowances are described in README.md.
using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;
public static class PairSweep {
    const long S=10000000000000L, SS=100000000000000L;
    const long G=1200000000L; // 1.2e-5 score units
    struct X {
        public long a,b,c,h;
        public X(long a0,long b0,long c0,long h0){a=a0;b=b0;c=c0;h=h0;}
    }
    struct Op {
        public int i,m,x,y,z;
        public long a,b,c;
    }
    static Op[] ops=new Op[27];
    static Op[][] next=new Op[27][];
    static long[][] ingress;
    static int lev(int s,int j){return (j==0?s/9:j==1?s/3:s)%3-1;}
    static void Build(long V){
        for(int j=0;j<27;j++){
            int x=lev(j,0),y=lev(j,1),z=lev(j,2);
            int u=x+y+z,p=Math.Abs(x)+Math.Abs(y)+Math.Abs(z);
            ops[j]=new Op{i=j,a=(u-3*x)*5*V,b=(u-3*y)*5*V,c=(u-3*z)*5*V,
                x=3*Math.Abs(x)-p,y=3*Math.Abs(y)-p,z=3*Math.Abs(z)-p};
        }
        for(int j=0;j<27;j++){
            List<Op> list=new List<Op>();
            foreach(Op a in ops){
                int n=0;
                for(int i=0;i<3;i++){
                    int d=Math.Abs(lev(j,i)-lev(a.i,i));
                    if(d>1){n=4;break;}
                    n+=d;
                }
                if(n<=3){Op b=a;b.m=n;list.Add(b);}
            }
            next[j]=list.ToArray();
        }
    }
    static long Delta(long n,int e){
        long d=41340L*e;return n/d*10000+(n%d)*10000/d;
    }
    static X Step(X s,Op o,long[] E,int i,int ell){
        long a=(30*E[i]-3*s.a)+o.a-5*s.h*o.x;
        long b=(30*E[i+1]-3*s.b)+o.b-5*s.h*o.y;
        long c=(30*E[i+2]-3*s.c)+o.c-5*s.h*o.z;
        long h=s.h+(s.a*o.x+s.b*o.y+s.c*o.z)/132;
        if(ell==10000)return new X(s.a+a/41340,s.b+b/41340,s.c+c/41340,h);
        return new X(s.a+Delta(a,ell),s.b+Delta(b,ell),s.c+Delta(c,ell),h);
    }
    static long ErrorSq(long i){
        if(Math.Abs(i)>25*S)throw new ArgumentOutOfRangeException("base current exceeds limit");
        long j=i/100000;return j*j/100;
    }
    static long Samp(long i){
        if(Math.Abs(i)>25*S)throw new ArgumentOutOfRangeException("real current exceeds limit");
        long j=i/10000000;return j*j;
    }
    static long Weight(long x,int v){return (x/1000000)*v+((x%1000000)*v)/1000000;}
    static long Charge(int x,int q){return x*q*(SS/600)+(x*q*(SS%600))/600;}
    struct Best{
        public long top,gap;
        public int action,m;
        public void Push(Op j,long cost){
            if(cost<top){gap=top-cost;top=cost;action=j.i;m=j.m;}
            else if(cost-top<gap)gap=cost-top;
        }
    }
    static string One(int ell,int kind,int baseV=1050000,int baseQ=7423){
        bool pair=kind==1 || kind==2;
        int v=pair?1046755:baseV,q=pair?7422:baseQ;
        long[] start=ingress[0];
        X s=new X(start[0],start[1],start[2],start[3]);
        int last=(int)start[5];
        int[] m=new int[4000];int peak=0,cnt=0;
        for(int k=0;k<30;k++){m[k]=(int)ingress[1][k];cnt+=m[k];}
        long zpeak=0,ss=0,marg=long.MaxValue;
        int t=30;string end="same";
        for(;t<4000;t++){
            long[] E=ingress[t-28];
            X pred=Step(s,ops[last],E,0,10000);
            Best a=new Best{top=long.MaxValue},b=new Best{top=long.MaxValue};
            foreach(Op op in next[last]){
                X z=Step(pred,op,E,3,10000);
                if(Math.Abs(z.h)>14*S)throw new ArgumentOutOfRangeException("predicted imbalance exceeds limit");
                long I=ErrorSq(z.a-E[6])+ErrorSq(z.b-E[7])+ErrorSq(z.c-E[8]);
                long Z=ErrorSq(z.h);
                a.Push(op,I+Weight(Z,v)+Charge(op.m,q));
                if(pair)b.Push(op,I+Weight(Z,kind==2?1046755:1050133)+Charge(op.m,7424));
            }
            marg=Math.Min(marg,pair?Math.Min(a.gap,b.gap):a.gap);
            if(marg<=G){end="check";break;}
            if(pair && a.action!=b.action){end="split";break;}
            s=Step(s,ops[last],E,0,ell);last=a.action;
            m[t]=a.m;cnt+=m[t]-(t>=2000?m[t-2000]:0);peak=Math.Max(peak,cnt);
            X r=Step(s,ops[last],E,3,ell);
            zpeak=Math.Max(zpeak,Math.Max(Math.Abs(s.h),Math.Abs(r.h)));
            if(t>=2000)ss+=Samp(r.a-E[6])+Samp(r.b-E[7])+Samp(r.c-E[8]);
            if(kind!=3 && (peak>1777 || zpeak>8*S-200000 || (kind!=2 && ss>=5131800000000L*6000))){
                end="check";break;
            }
        }
        return String.Join(",",new object[]{ell,kind,t,end,peak,zpeak,ss,marg});
    }
    static void Load(string dir){
        ingress=File.ReadAllLines(Path.Combine(dir,"source.tmp")).Select(y=>Array.ConvertAll(y.Split(' '),long.Parse)).ToArray();
        if(ingress.Length!=3972)throw new Exception();
        Build(ingress[0][4]);
    }
    public static void RunCandidate(string dir,int v,int q){
        if(v<0 || v>1500000 || q<0 || q>30000)throw new ArgumentOutOfRangeException();
        Load(dir);
        using(StreamWriter w=new StreamWriter(Path.Combine(dir,"fast.csv"))){
            w.WriteLine("e4,pair,k,status,open,dAbsE13,ssE12,marginE14,v6,q");
            for(int e=7000;e<=13000;e++){
                string rec;
                try{rec=One(e,3,v,q);}catch(ArithmeticException){rec=e+",3,30,check,0,0,0,0";}
                catch(ArgumentOutOfRangeException){rec=e+",3,30,check,0,0,0,0";}
                w.WriteLine(rec+","+v+","+q);
                if(e%1000==0){Console.WriteLine("v6="+v+" q="+q+" e4 through "+e);w.Flush();}
            }
        }
    }
    public static void Run(string dir){
        Load(dir);
        using(StreamWriter w=new StreamWriter(Path.Combine(dir,"sweep.csv"))){
            w.WriteLine("e4,pair,k,status,open,dAbsE13,ssE12,marginE14");
            foreach(int pair in new[]{1,0,2})for(int e=7000;e<=13000;e++){
                w.WriteLine(One(e,pair));
                if(e%500==0){Console.WriteLine("pair="+pair+" through "+e);w.Flush();}
            }
        }
    }
}
