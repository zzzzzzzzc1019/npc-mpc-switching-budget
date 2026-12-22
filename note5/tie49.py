import sys
from pathlib import Path
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
"""Same-cost tie, two enclosures of the action tree. All indices zero based."""
from transition import *

import npc4_physics as old
from npc2_certify import proof

pref=(11,11,11,11,11,14,11,11,10,1,11,11,14,11,11,10,11,14,23,11,11,11,10,11,14,11,11,10,14,11,11,10,11,14,23,11,11,11,10,11,14)
xs=tuple(map(F,['.00152','.0017','.0022']))
def delta(box):
    st=init()
    s=13
    for j,t in enumerate(pref):
        st=step(st,s,j,inv(box),True)
        s=t
    d={t:(m,ok,f,g) for t,m,ok,f,g in scores(st,s,41,True)}
    assert d[11][:2]==d[23][:2]==(1,2)
    # F23-F11 increasing in ell if decreasing in inverse ell
    df=sub(d[23][3],d[11][3])
    assert df[1]<0,df
    return sub(d[23][2],d[11][2]),df

def sign(e):
    (a,b),_=delta((e,e))
    assert a>0 or b<0
    return a>0

def oldrows(box):
    rows=[(old.signal(0),(0,0),13,0,417*old.H,'',())]
    for k in range(49):
        nxt=[]
        for i,d,s,l,r,w,p in rows:
            y,z=old.stepI(i,d,k,s,box)
            for m,t,x,v in old.children(i,d,s,k,l,r):
                nxt.append((y,z,t,x,v,w+str(m),p+(t,)))
        rows=nxt
        assert rows
        yield [(l,r,w,p) for i,d,s,l,r,w,p in rows]

def verify(row,scale0,t):
    lose=34-t
    rr=[(x,y,w,p) for x,y,w,p in row if not(p[:41]==pref and p[41]==lose)]
    cs=runs((w for x,y,w,p in rr),43)
    assert cs==(1 if t==11 else 2)
    for u,v in zip(xs,[44 if t==11 else 42,44,35]):
        assert {sum(map(int,w)) for x,y,w,p in rr if x<=u*scale0<=y}=={v}
    return cs

if __name__=='__main__':
    assert __debug__ and len(pref)==41
    a,b=F('1.24515'),F('1.2452')
    assert not sign(a) and sign(b)
    for _ in range(38):
        mid=(a+b)/2
        if sign(mid): b=mid
        else: a=mid
    print('gamma',a,b,dec(a),dec(b),flush=True)
    cuts=[F(124494+j,100000) for j in range(30)]
    res=[]
    for l,r in pairwise(cuts):
        box=l,r
        df=delta(box)[1]
        rows=list(oldrows(box))
        new=list(tree(box,49))[-1]
        pairs=scores3(box)
        lo=(min(v[0] for v,_ in pairs)-1)*10000*old.H//S
        hi=(max(v[1] for v,_ in pairs)+1)*10000*old.H//S
        for n in range(20,49):
            row=rows[n-1]
            B=1777*n//2000
            if n>=47:
                assert runs((w for x,y,w,p in row),B)==1
                assert {sum(map(int,w))<=B for x,y,w,p in row if y==417*old.H}=={True}
                assert all(sum(map(int,w))>B for x,y,w,p in row if x<=hi)
                continue
            for x,y,w,p in row:
                good=sum(map(int,w))<=B
                if x<=lo: assert not good
                if y>=hi: assert good
                if x<=hi and y>=lo:
                    assert p[:21] in [q[:n] for q in paths] and good==(p[16]==10)
        for t in ([23] if r<=a else [11] if l>=b else [11,23]):
            assert verify(new,S,t)==verify(rows[-1],10000*old.H,t)
            res.append((l,r,t,df[1],len(new),len(rows[-1])))
    print('crosscheck',len(cuts)-1,'boxes; cases',len(res),'max d/dy',max(t[3] for t in res)/S)
    with Path(__file__).with_name('tie49.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow('ell_lo ell_hi winner d_upper new_rows old_rows'.split())
        out.writerows(res)
    for e in [F('1.245'),F('1.24522')]:
        counts=[]
        for x in xs:
            v=proof(x,[(e,e)]*49,F(1,10**9))
            assert v
            counts.append(sum(v[1]))
        print(e,counts)
        assert counts==[42 if e<a else 44,44,35]
