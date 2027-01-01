import numpy as np
import gzip,csv,itertools
from pathlib import Path
from statistics import median
root=Path('../../note14')
def M(z):
 c=np.cumsum(np.r_[np.int64(0),z],dtype=np.int64)
 return int((c[2000:]-c[:-2000]).max())
def calc(G,B):
 H=np.minimum.accumulate(G,axis=1)[:,:3]
 T=np.unique(H)
 l=-1;r=len(T)-1
 while r-l>1:
  t=(r+l)//2
  if M((H>T[t]).sum(1))<=B:r=t
  else:l=t
 x=T[r]
 assert x>0 and (G==x).sum()==1
 ok=G<=x
 n=ok.argmax(1)
 me=M(n)
 high=M((H>=x).sum(1))-1
 assert me<=B<=high
 P=[]
 for a in range(3):
  y=np.maximum.reduce([np.where(ok[:,b],(G[:,a]-G[:,b])*(6//(b-a)),-1) for b in range(a+1,4)])
  if (n>a).any():P.append(y[n>a].min())
 p=min(P);assert p>6 and 6*int(G.max())+3*int(p)<2**63-25
 score=G*6+np.arange(4)*p
 pool=(score<=score.min(1)[:,None]+24)&ok
 assert pool.any(1).all()
 A=pool.argmax(1);Z=3-pool[:,::-1].argmax(1)
 lo=M(A);hi=M(Z)
 # direct constructive inner witness at p - 7
 y=G*6+np.arange(4)*(p-7)
 alt=y<=y.min(1)[:,None]+6
 assert not (alt & ~ok).any()
 assert lo<=M(3-alt[:,::-1].argmax(1))
 return [int(x),me,high,int(p),lo,hi,M(3-alt[:,::-1].argmax(1)),int((A!=Z).sum())]
out=[]
for file in ['original','confirmation']:
 st={z['id']:z for z in csv.DictReader(open(root/(file+'_stats.csv')))}
 with gzip.open(root/(file+'.csv.gz'),'rt') as f:
  r=csv.reader(f);next(r)
  for k,rows in itertools.groupby(r,lambda x:x[0]):
   G=np.array([row[4:] for row in rows],dtype=np.int64)
   for B in (1600,1700,1777,1800,1900):
    z=calc(G,B)
    if B==1777:
     assert int(st[k]['epsFloor'])==z[0]
     assert int(st[k]['Me'])==z[1]
    out.append([file,k,B]+z)
 for b in (1600,1700,1777,1800,1900):
  r=[z for z in out if z[0]==file and z[2]==b]
  dd=[z[7]-b for z in r]
  print(file,b,len(r),min(dd),median(dd),max(dd),'uncertain',sum(z[7]!=z[8] for z in r),'witness mismatch',sum(z[7]!=z[9] for z in r),'multi',sum(z[10] for z in r),'strict',sum(x>0 for x in dd))
 if file=='original':
  print([z for z in out if z[1]=='E02'])
 for a in ('realLo','wRealLo'):
  print(a,median(int(z[a])/int(z['epsFloor']) for z in st.values()))
with open('dual.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('family record B x Me Bhi p lower upper construct multi'.split());w.writerows(out)
