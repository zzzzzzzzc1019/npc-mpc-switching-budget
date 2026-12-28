"""Recompute D2 constant-weight certificates. Python 3.10+, PowerShell 7. Do not use -O."""
from fractions import Fraction as F
from pathlib import Path
import csv,json,sys,subprocess,tempfile,argparse
if not __debug__:raise SystemExit("Assertions must be enabled")
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'confirm'))
import dualcheck as d, cross
P=10**12
# v6, q12, q12 window to the right, G stride in millionths, optional separately certified plant
cases={
  'fraction':(1050000,7392300000000000,0,100,None),
  'old':(1050000,7423*P,0,10,None),
  'off':(1063000,7368*P,0,10,None),
  'plus44':(1063000,7412*P,0,10,None),
  'plus45':(1063000,7413*P,0,10,None),
  'plus46':(1063000,7414*P,0,10,None),
  'alpha':(1063000,7411875643913443,1,10,1274220),
  'beta':(1063000,7412119860084160,10,10,None),
  'plus45_large':(1063000,7413*P,0,1,None),
  'plus46_large':(1063000,7414*P,0,1,None),
  'plus47_large':(1063000,7415*P,0,1,None),
  'beta_large':(1063000,7412119860084160,10,1,1296323),
  'center':(1049945,7392*P,0,10,None),
  'center_large':(1049945,7392*P,0,1,None),
  'tenth_large':(1063000,7412200000000000,0,1,None),
  'plus54_large':(1063000,7422*P,0,1,None),
  'fine484':(1063000,7416400000000000,0,1,None),
  'omega_large':(1063000,7416378631685092,1,1,None),
  'old_large':(1050000,7423*P,0,1,None),
}
def advance(x,h,s,e,i):
    v,n=d.mat[s];k=41340*i;j=k-3*10**6
    y=[]
    for ((a,b),(r,t),((m,p),u)) in zip(x,e,v):
        g,l=d.prod(h,u)
        y.append(((a*j+(30*r+m+g)*10**6)//k,-((-b*j-(30*t+p+l)*10**6)//k)))
    return tuple(y),(h[0]+(-sum(x[a][1] for a in n)//44),h[1]-sum(x[a][0] for a in n)//44)
def precise(i,v,q,width):
    params=[d.center(v,F(a,P)) for a in sorted({q,q+width})]
    x,h,s=d.x0,d.h0,d.s0
    total=[0]
    for u in d.snap['on']:total.append(total[-1]+u)
    mmax=0;du=d.upper(F(d.snap['peak_prior']));dl=d.scaled(F(d.snap['peak_prior']));l=u=0
    for k,(f,g,r) in enumerate(d.sources(),30):
        row=d.cells(x,h,s,f,g,r)
        a,m,_,ic,_,z=d.select(row,params[0])
        for n,b,sw in params:
            assert all((L-ic)*n+(W-z)*b+(mm-m)*sw>0 for j,mm,L,_,W,_ in row if a!=j),(i,k,a,'not strictly separated')
        total.append(total[-1]+m//d.SS)
        if k>=1999:mmax=max(mmax,total[-1]-total[k-1999])
        x,h=advance(x,h,s,f,i);s=a
        y,t=advance(x,h,s,g,i)
        du=max(du,-(-max(map(abs,h+t))*P//d.S))
        dl=max(dl,max(h[0],-h[1],t[0],-t[1])*P//d.S)
        if k>=2000:
            xlo,xhi=d.norm(y,r);l+=xlo;u+=xhi
    assert len(total)==4001
    return (i,mmax,dl,du,l*P//(6000*d.SS),-(-u*P//(6000*d.SS)))
def fixed(z):
    assert z['status']=='same' and int(z['k'])==4000 and int(z['marginE14'])>1200000008
    i=int(z['e6']);m=int(z['open']);dv=int(z['dAbsE13']);s=int(z['ssE12'])
    low=max(d.scaled(F(d.snap['peak_prior'])),dv//10-20000)
    high=max(d.upper(F(d.snap['peak_prior'])),-(-dv//10)+20000)
    return (i,m,low,high,max(0,s//6000-52000000),-(-s//6000)+52000000)
def verify(case,path):
    v,q,width,stride,except_e=cases[case]
    assert 0<=width<=10 and q>=0 and q+width<=30000*P
    cross.export(path/'source.tmp')
    subprocess.run(['pwsh','-NoProfile','-File',str(ROOT/'compute.ps1'),str(path),str(v),str(q),str(stride)],check=True)
    a=[];todo=[]
    with (path/'screen.csv').open() as f:
        for index,row in enumerate(csv.DictReader(f)):
            i=int(row['e6'])
            assert i==700000+index*stride
            if i==except_e:continue
            z=None if row['status']=='check' else fixed(row)
            if z is None or z[1]>1777 or z[3]>8*P:todo.append((len(a),i))
            a.append(z)
    assert i==1300000 and len(a)==600000//stride+1-(except_e is not None)
    print('Precise fallback',len(todo),flush=True)
    done=set()
    for idx,(j,i) in enumerate(todo,1):
        a[j]=precise(i,v,q,width)
        done.add(i)
        if idx%100==0:print(idx,'through',i,flush=True)
    def ok(z):return z[1]<=1777 and z[3]<=8*P
    assert all(ok(z) or z[1]>1777 or z[2]>8*P for z in a)
    lower=max(z[4] for z in a if ok(z))
    for j,z in enumerate(a):
        if z[0] not in done and z[5]>=lower:
            t=precise(z[0],v,q,width)
            assert z[1]==t[1] and z[2]<=t[3] and z[3]>=t[2] and z[4]<=t[5] and z[5]>=t[4] and ok(t)
            a[j]=t;done.add(z[0])
    L=max(z[4] for z in a if ok(z));U=max(z[5] for z in a if ok(z))
    assert U-L<=1
    return dict(id=case,inputs=cases[case],n=len(a),maxM=max(z[1] for z in a),
        Dhi12=max(z[3] for z in a),bad_e6=[z[0] for z in a if not ok(z)],peaks_e6=[z[0] for z in a if ok(z) and z[5]>=L],
        MSE_passing12=[L,U],direct=len(done))
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('case',nargs='+',choices=sorted(cases))
    ap.add_argument('--new',action='store_true',help='save a new report only when it does not already exist')
    opt=ap.parse_args()
    for name in opt.case:
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            result=verify(name,Path(tmp))
        s=json.dumps(result,indent=2);print(s,flush=True)
        p=ROOT/(name+'.json')
        if opt.new:
            with p.open('x') as f:f.write(s+'\n')
        elif p.exists():assert s==p.read_text().strip(),name
if __name__=='__main__':main()
