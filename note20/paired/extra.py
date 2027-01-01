import numpy as np
import gzip,csv,itertools
from statistics import median
from pathlib import Path
root=Path('../../note14')
def M(z):
 c=np.cumsum(np.r_[np.int64(0),z],dtype=np.int64)
 s=c[2000:]-c[:-2000]
 return int(s.max()),int(s.argmax())
c=list(csv.DictReader(open('dual.csv')))
for file in ['original','confirmation']:
 st={z['id']:z for z in csv.DictReader(open(root/(file+'_stats.csv')))}
 with gzip.open(root/(file+'.csv.gz'),'rt') as f:
  r=csv.reader(f);next(r)
  for k,rows in itertools.groupby(r,lambda x:x[0]):
   G=np.array([row[4:] for row in rows],dtype=np.int64)
   P=np.arange(4)
   def supported(d):
    z=np.zeros_like(G,dtype=bool)
    for m in range(4):
     low=np.maximum.reduce([np.zeros(len(G),dtype=np.int64)]+[(G[:,m]-G[:,j]+d)*(6//(j-m)) for j in range(m+1,4)])
     upp=np.minimum.reduce([np.full(len(G),2**62,dtype=np.int64)]+[(G[:,j]-G[:,m]-d)*(6//(m-j)) for j in range(m)])
     z[:,m]=low<upp if d>0 else low<=upp
    return z
   inner=supported(1);outer=supported(-1)
   for z in [z for z in c if z['family']==file and z['record']==k]:
    ok=G<=int(z['x'])
    a=(inner&ok);b=(outer&ok)
    assert a.any(axis=1).all() and b.any(axis=1).all()
    B,K=M(a.argmax(axis=1));assert B==M(b.argmax(axis=1))[0]
    n=ok.argmax(axis=1)
    W=(G*6+(int(z['p'])-7)*P).argmin(1)
    F,KF=M(W)
    assert F==int(z['lower'])==int(z['construct'])==int(z['upper']) and M(n)[0]==int(z['Me'])<=B<=F
    for name,y in zip(['E','A','F'],[n,a.argmax(1),W]):
     z[name],z['k'+name]=M(y)
    z['d1']=B-int(z['Me']);z['d2']=F-B;z['d']=F-int(z['B'])
    z['wi']=sum(W!=a.argmax(1));z['aij']=sum(a.argmax(1)!=n)
    z['a_on_F']=int(a.argmax(1)[KF:KF+2000].sum())
    z['e_on_F']=int(n[KF:KF+2000].sum())
    z['e_on_A']=int(n[K:K+2000].sum())
    if k=='E02' and int(z['B'])==1777:print(z)
 for budget in [1600,1700,1777,1800,1900]:
  R=[z for z in c if z['family']==file and int(z['B'])==budget]
  print(file,budget,[(key,min(z[key] for z in R),median(z[key] for z in R),max(z[key] for z in R)) for key in ('E','A','F','d1','d2','d')])
  print(sum(z['A']>budget for z in R),sum(z['d2']>z['d1'] for z in R))
with open('out.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=c[0].keys());w.writeheader();w.writerows(c)
