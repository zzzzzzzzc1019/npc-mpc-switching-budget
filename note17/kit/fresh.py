"""M2, compute from the prescribed plant without a results database.
Python 3.9+ standard library. No MATLAB launch and no file writes.
   python fresh.py 1777 8
   python fresh.py 1700 8 --all42
   python fresh.py 1777 8 --v .999765 --w .007326 --ell .7 1 1.3 .7006 .7104 1.2879
"""
import argparse,math,itertools,hashlib,json
from fractions import Fraction as F
from pathlib import Path
import query
T=10**32
S=list(itertools.product((-1,0,1),repeat=3))
ZC={0,13,26}
A=[[(j,sum(abs(x-y) for x,y in zip(s,b))) for j,b in enumerate(S)
    if max(abs(x-y) for x,y in zip(s,b))<=1] for s in S]
X=[tuple(90000*T*(sum(s)-3*t) for t in s) for s in S]
Z=[tuple(5*(sum(map(abs,s))-3*abs(t)) for t in s) for s in S]
O=[tuple(i for i,t in enumerate(s) if not t) for s in S]
def reference():
    f=Path(__file__).resolve()
    path=f.parent/'evidence/input.txt'
    if not path.exists():path=f.parents[1]/'m2_joint_r3/tails/input.txt'
    lines=path.read_bytes().splitlines()
    digest=hashlib.sha256(b'\r\n'.join(lines)+b'\r\n').hexdigest()
    if digest!='23c501a4cab3c18498d9bee29534ae8a9bc9109c3a0109f6e7ebdec9dd5d8ebf':
        raise ValueError('different reference input')
    # Row zero is metadata and does not enter the calculation.
    r=[tuple(int(i)*(T//10**8) for i in x.split()) for x in lines[1:]]
    if len(r)!=4002 or any(len(x)!=3 or sum(x) for x in r):raise ValueError()
    return r
R=reference()
def ceil(x,y):return -((-x)//y)
def step(y,j,k,e):
    # e is the fixed inductance ratio in units of 0.0001. e=10000 for predictions.
    I,d,ei,ed=y
    den=3*1378*e
    I1=tuple(v+(3000*r-3*v+x+z*d)*1000//den for v,r,x,z in zip(I,R[k],X[j],Z[j]))
    d1=d-sum(I[t] for t in O[j])//44
    return I1,d1,ei+ceil(10000*ed,den)+1,ed+ceil(len(O[j])*ei,44)+1
def sq(y,k):
    i,d,ei,ed=y
    a,b,c=(v-r for v,r in zip(i,R[k]))
    return a*a+b*b+c*c,ei*(2*(abs(a)+abs(b)+abs(c))+3*ei),d*d,ed*(2*abs(d)+ed)
def run(p,q,e):
    y=R[0],0,0,0
    s=22;prefix=[0];peak=lo=ss=de=turns=0;left=0;right=None
    C=10000*T*T
    for k in range(4000):
        buf=step(y,s,k,10000)
        scores=[]
        for j,m in A[s]:
            i,ei,z,ez=sq(step(buf,j,k+1,10000),k+2)
            scores.append((6000000*i+6*p*z+C*q*m,j,m,6000000*ei+6*p*ez))
        a,b,f,rad=min(scores)
        for value,j,m,width in scores:
            if j==b:continue
            if j in ZC and b in ZC:
                # Three common-mode states have identical physical costs by zero sum.
                if (q*f,b)>=(q*m,j):raise ArithmeticError(('zero-vector check',p,q,e,k))
                if f>m:right=0
                if f<m and b>j:left=max(left,1)
                continue
            margin=value-a-rad-width
            if margin<=0:raise ArithmeticError(('unresolved winner',p,q,e,k,b,j))
            if m>f:left=max(left,q-(margin-1)//(C*(m-f)))
            if m<f:
                h=q+(margin-1)//(C*(f-m))
                right=h if right is None else min(right,h)
        if left>q or (right is not None and right<q):raise ArithmeticError('empty command interval')
        prefix.append(prefix[-1]+f)
        turns=max(turns,prefix[-1]-prefix[max(0,k-1999)])
        y=step(y,s,k,e);s=b
        future=step(y,s,k+1,e)
        peak=max(peak,abs(future[1])+future[3])
        lo=max(lo,abs(future[1])-future[3])
        if k>=2000:
            i,ei,_,_=sq(future,k+2);ss+=i;de+=ei
    return (turns,lo*10**9//T,ceil(peak*10**9,T),
            math.isqrt(max(0,ss-de)*10**18//(6000*T*T)),math.isqrt((ss+de)*10**18//(6000*T*T))+1,left,right)
def assess(b,d,r,p,q,grid):
    a=[]
    for e in grid:a.append(run(p,q,e))
    m,dl,dh,l,h,left=[max(t[i] for t in a) for i in range(6)]
    right=min((t[6] for t in a if t[6] is not None),default=None)
    failed=m>b or dl>10**9*d or (r is not None and l>10**9*r)
    yes=m<=b and dh<=10**9*d and (r is None or h<=10**9*r)
    return dict(p=p,q=q,M=m,Dlo_nV=dl,Dhi_nV=dh,Rlo_nA=l,Rhi_nA=h,
                q_keep=[left,right],status='pass' if yes else 'fail' if failed else 'uncertain')
def code(v,n):
    a=F(str(v))*n
    if a<0 or a.denominator!=1:raise ValueError('nonnegative code required, step=1/'+str(n))
    return int(a)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('B',type=int);ap.add_argument('D',type=F);ap.add_argument('R',type=F,nargs='?')
    ap.add_argument('--v');ap.add_argument('--w');ap.add_argument('--all42',action='store_true')
    ap.add_argument('--ell',nargs='+',default=['0.7','1','1.3'])
    z=ap.parse_args()
    if z.B<0 or z.D<0 or z.R is not None and z.R<0:ap.error('require nonnegative design limits')
    grid=sorted(set(code(x,10000) for x in z.ell))
    if not 7000<=min(grid)<=max(grid)<=13000:ap.error('require 0.7 <= ell <= 1.3')
    if z.v is not None or z.w is not None:
        if z.v is None or z.w is None or z.all42:ap.error('specify --v and --w together without --all42')
        trials=[[z.v,z.w]]
    else:
        if not z.B or not z.D:ap.error('for zero limits, supply an explicit pair')
        trials=query.trials(z.B,z.D) if z.all42 else [query.scale(z.B,z.D)]
    print('Fixed inductance grid, in units of 1/10000:',grid)
    result=[]
    for v,w in trials:
        p=code(v,10**6);q=code(w,10**6)
        try:row=assess(z.B,z.D,z.R,p,q,grid)
        except ArithmeticError as err:
            row=dict(p=p,q=q,status='uncertain',detail=str(err),Rlo_nA=0)
        print(json.dumps(row),flush=True);result.append(row)
    good=[t for t in result if t['status']=='pass']
    if good:
        best=min(t['Rhi_nA'] for t in good)
        print('Best observed upper RMSE in amperes:',best/10**9)
        print('Possible winners (p,q), including unresolved cases:',
              [(x['p'],x['q']) for x in result if x['status']!='fail' and x['Rlo_nA']<=best])
    else:print('No verified candidate in this test.')
    print('Number of unresolved codes:',sum(t['status']=='uncertain' for t in result))
