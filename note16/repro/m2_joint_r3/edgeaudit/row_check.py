"""One-dimensional exact cross-check independent of homogeneous vertex clipping.
Works with rational q including isolated event values. Enumeration is restricted to a horizontal slice.
"""
from pathlib import Path
from fractions import Fraction as F
import json,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'m2_joint_r2'/'independent'))
from endpoint_replay import next_x,Y,S,leg,r,index,lru_cache
if not __debug__:raise RuntimeError()
@lru_cache(maxsize=65536)
def scores(X,p,k):
    y=next_x(X,S[p],k,10)
    z={}
    for j in leg[p]:
        x,d,n=next_x(y,S[j],k+1,10)
        m=sum(abs(S[p][t]-S[j][t]) for t in index)
        e=sum((x[t]-r[k+2][t]*(n//10**8))**2 for t in index)
        z[j]=(600*e,600*d*d,n*n*m)
    return z
def choose(tab,q,part):
    a,b,x,y=part
    D=q.denominator
    scaled={j:(val*D+q.numerator*k,z*D) for j,(val,z,k) in tab.items()}
    def key(j):return (scaled[j][0]*a.denominator+scaled[j][1]*a.numerator,j)
    pivot=min(scaled,key=key)
    c,d=scaled[pivot]
    for j,(u,v) in scaled.items():
        if (u-c)*a.denominator+(v-d)*a.numerator>0 and (u-c)*b.denominator+(v-d)*b.numerator>0:continue
        l,h,L,H=part
        for s,(i,t) in scaled.items():
            if j==s:continue
            m=t-v;f=i-u
            if m==0:
                if f<0 or (f==0 and s<j):break
            elif m>0:
                z=m*l.numerator+f*l.denominator
                if z<0:l,L=F(-f,m),s>j
                if z==0 and s<j:L=False
            else:
                z=m*h.numerator+f*h.denominator
                if z<0:h,H=F(-f,m),s>j
                if z==0 and s<j:H=False
            if l>h or (l==h and not(L and H)):break
        else:yield j,(l,h,L,H)
def squash(parts):
    out=[]
    for l,h,x,y in sorted(parts,key=lambda r:(r[0],not r[2],r[1])):
        if not out or out[-1][1]<l or (out[-1][1]==l and not(out[-1][3] or x)):
            out.append((l,h,x,y));continue
        a,b,u,v=out[-1]
        if h>b:out[-1]=(a,h,u,y)
        if b==h:out[-1]=(a,b,u,v or y)
    return out
def spans(n,q,T,ell):
    live=[((F(0),T,True,True),Y,22)]
    for k in range(n):
        nxt=[]
        for a,X,p in live:
            y=next_x(X,S[p],k,ell)
            for j,u in choose(scores(X,p,k),q,a):
                _,h,d=next_x(y,S[j],k+1,ell)
                if abs(h)<=8*d:nxt.append((u,y,j))
        live=nxt
    return squash([e[0] for e in live])
def joint(aa,bb):
    ans=[]
    for a,b,x,y in aa:
        for c,d,z,t in bb:
            l,h=max(a,c),min(b,d)
            L=(l>a or x) and (l>c or z)
            H=(h<b or y) and (h<d or t)
            if l<h or (l==h and L and H):ans.append((l,h,L,H))
    return squash(ans)
def row(n,q,T):
    allrows=[spans(n,q,T,p) for p in (7,10,13)]
    aa=joint(joint(allrows[0],allrows[1]),allrows[2])
    return aa,allrows
def test(path):
    dat=json.loads(path.read_text());events=dat['events'];h=dat['h'];T=F(dat['V'])
    def check(q,a,closed):
        z,_=row(h,q,T)
        assert z and z[0][0]==a and z[0][2]==closed,(q,z,a,closed)
    for j,e in enumerate(events):
        q=F(e['q']);check(q,F(e['actual'][0]),e['actual'][1])
        if j+1<len(events):
            v,b,x=e['right']
            q1=F(events[j+1]['q'])
            for t in [F(1,3),F(2,3)]:
                s=q+(q1-q)*t
                check(s,F(v)+F(b)*s,x)
    print(path.name,'n tests',3*len(events)-2,flush=True)
    return 3*len(events)-2
def serial(e):
    return dict(lo=float(e[0]),hi=float(e[1]),l=e[2],r=e[3],first=(F(e[0])*10**6).__ceil__() if e[2] else (F(e[0])*10**6).__floor__()+1)
def examples(name):
    z=json.loads((here/name).read_text())
    out=[]
    for ev in z['events']:
        if ev['kind']!='jump':continue
        q0=F(ev['q'])
        for q in [F(q0.__floor__()),q0,q0+F(1,100000),F(q0.__ceil__())]:
            c,sep=row(z['h'],q,F(z['V']))
            common=[serial(s) for s in c]
            data=dict(q=str(q),at=float(q),joint=common,plant=[[serial(s) for s in w] for w in sep])
            data['lattice_contains_first']=F(common[0]['first'],10**6)<c[0][1] or (F(common[0]['first'],10**6)==c[0][1] and c[0][3])
            out.append(data)
            print(float(q),common[:2],data['lattice_contains_first'],flush=True)
    return out
if __name__=='__main__':
    result={};stats={}
    for name in ['lower_6500_7700_26.json','lower_6500_9400_35.json','lower_6720_6810_96.json','lower_6800_7100_96.json']:
        stats[name]=test(here/name)
        result[name]=examples(name)
    (here/'row_check.json').write_text(json.dumps(dict(tests=stats,slices=result),indent=2))
