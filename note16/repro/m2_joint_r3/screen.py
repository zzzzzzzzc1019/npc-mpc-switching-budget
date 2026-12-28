"""Necessary filters only. Specify p=10^6*lambda_v and q=10^6*lambda_sw as nonnegative integer codes.
No argument uses six demonstration points. This is tied to the exact model in the report.
This utility does not certify a survivor, does not run MATLAB, and must not prune a different system."""
from fractions import Fraction as F
from pathlib import Path
import json,math,sys
here=Path(__file__).resolve().parent
def read(x):return json.loads(x.read_text(encoding='utf-8'))
scale=10**6
first=read(here/'firstmove.json')
edge=read(here.parent/'m2_joint_r2'/'edge.json')
extent=read(here/'maximal.json')['band']['integer']
maps=[read(p) for p in sorted((here/'edgeaudit').glob('lower_*.json'))]
def grid(t,closed):
    return math.ceil(scale*t) if closed else math.floor(scale*t)+1
def start_code(q):
    candidates=[(297,'138 across all w')]
    for data in maps:
        if data['lo']<=q<=data['hi']:
            e=data['events']
            j=next(i for i,t in enumerate(e) if q<=F(t['q']))
            if F(e[j]['q'])==q:
                y,closed=e[j]['actual'];L=F(y)
            else:
                a,b,closed=e[j-1]['right'];L=F(a)+q*F(b)
            candidates.append((grid(L,closed),'h='+str(data['h'])))
    if extent[0]<=q<=extent[1]:
        candidates.append((grid(F(edge['v_coeff'])+q*F(edge['code_coeff']),False),'h=35..180'))
    return max(candidates,key=lambda d:(d[0],d[1].endswith('180')))
def query(p,q):
    if not (isinstance(p,int) and isinstance(q,int) and min(p,q)>=0):raise ValueError('nonnegative integer codes required')
    v=F(p,scale);w=F(q,scale)
    hard=[];domain=[]
    lo,source=start_code(q)
    if p<lo:hard.append('prefix D violated')
    if p<=80*scale:
        part=next(r for r in first if F(r['v_bounds'][0])<=v<=F(r['v_bounds'][1]))
        a,b=map(F,part['cap']);cap=a+b*v
        if w>cap:hard.append('no forced departure before D violation')
        top=math.floor(cap*scale)
    else:top=None
    if p>=80*scale or q>=90000:domain.append('outside competitive box')
    return dict(p=p,q=q,lower_filter_code=lo,source=source,first_move_upper=top,
        status=('HARD_EXCLUDED' if hard else 'NONCOMPETITIVE_OR_INFEASIBLE' if domain else 'UNDECIDED'),
        reason=hard+domain)
if __name__=='__main__':
    pairs=[(563852,8531),(563853,8531),(1777360,8531),(1777360,90000),(60000000,90000),(80000000,8531)]
    if len(sys.argv)>1:
        if len(sys.argv)!=3:raise SystemExit('python screen.py p q')
        pairs=[tuple(map(int,sys.argv[1:]))]
    for p,q in pairs:print(json.dumps(query(p,q)))
