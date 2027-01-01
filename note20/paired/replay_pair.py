"""Review the six archived T1/D2 pilot runs without starting MATLAB.

Uses Python 3.10+ standard library. From this folder run python -B replay_pair.py
or pass the directory containing W_T1_v1 and E_T1_v1 as the first argument.
Reads trusted MATLAB v7, little-endian numeric structs of this project only.
Writes derived CSVs beside this script. Requires the six original .mat files and
both pilot.csv files. These are offline calculations, not a new closed-loop run.
"""
from pathlib import Path
from itertools import product
from math import cos, sin, pi, sqrt, fsum, isclose
import hashlib, zlib, csv, struct, sys

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parents[1]/'outputs'/'NPC_D2_pair'
if not __debug__:
    raise RuntimeError('Please enable assertions')


def parts(buf):
    pos=0
    while pos<len(buf):
        a,n=struct.unpack_from('<II',buf,pos)
        if a>>16:
            yield a&65535,buf[pos+4:pos+4+(a>>16)]
            pos+=8
        else:
            raw=buf[pos+8:pos+8+n]
            assert len(raw)==n
            yield a,raw
            pos+=8+(n if a==15 else 8*((n+7)//8))


def unpack(a):
    if a[0][1][0]==2:
        w=int.from_bytes(a[3][1],'little')
        keys=[a[4][1][i:i+w].rstrip(b'\0').decode() for i in range(0,len(a[4][1]),w)]
        assert len(keys)==len(a)-5
        return {k:unpack(list(parts(z))) for k,(_,z) in zip(keys,a[5:])}
    r,c=struct.unpack('<ii',a[1][1])
    tag,raw=a[3]
    dtype={1:'b',2:'B',3:'h',4:'H',5:'i',6:'I',7:'f',9:'d',12:'q',13:'Q'}[tag]
    seq=tuple(map(float,struct.unpack(f'<{r*c}{dtype}',raw)))
    return seq if c==1 else tuple(zip(*(seq[j*r:(j+1)*r] for j in range(c))))


def read(path):
    raw=path.read_bytes()
    assert raw[126:128]==b'IM'
    for tag,z in parts(raw[128:]):
        if tag==15:
            tag,z=next(parts(zlib.decompress(z)))
        assert tag==14
        a=list(parts(z))
        if a[2][1]==b'D':
            return unpack(a),hashlib.sha256(raw).hexdigest()
    raise ValueError('No data struct D')


def save(name,headers,rows):
    with (HERE/name).open('w',newline='',encoding='utf8') as f:
        c=csv.writer(f)
        c.writerow(headers.split())
        c.writerows(rows)


def measure(tag):
    prefix=tag[0]
    base=SRC/(prefix+'_T1_v1')
    with (base/'pilot.csv').open(encoding='utf-8-sig') as f:
        meta=list(csv.DictReader(f))[int(tag[1:])-1]
    d,sha=read(base/(tag+'.mat'))
    assert d['t']==tuple(k*1e-5 for k in range(4003))
    v=float(meta['lambda_v'])
    p=float(meta['lambda_sw' if prefix=='W' else 'epsilon'])
    assert set(d['lambda_v'])=={v} and set(d['lambda_sw'])=={p}
    gates=d['gNPC'][:4001]
    code={(1,1,0,0):1,(0,1,1,0):0,(0,0,1,1):-1}
    states=[tuple(code[g[j:j+4]] for j in (0,4,8)) for g in gates]
    assert tuple(states[:-1])==d['D2_sold'][:4000]
    assert tuple(states[1:])==d['D2_snext'][:4000]
    cum=[[0]*12]
    for k,(g,h) in enumerate(zip(gates,gates[1:])):
        rises=[b>a for a,b in zip(g,h)]
        dist=[abs(a-b) for a,b in zip(states[k],states[k+1])]
        assert max(dist)<=1 and sum(rises)==sum(dist)
        cum.append([c+r for c,r in zip(cum[-1],rises)])
    windows=[[b-a for a,b in zip(x,y)] for x,y in zip(cum,cum[2000:])]
    assert len(windows)==2001
    totals=list(map(sum,windows))
    M=max(totals)
    peak=max(map(max,windows))
    diff=[abs(a-b) for a,b in zip(d['D2_Vup'][2:4002],d['D2_Vdown'][2:4002])]
    D=max(diff)
    R=sqrt(fsum((i-u)**2 for a,b in zip(d['iabc'][2002:4002],d['iref'][2002:4002])
                  for i,u in zip(a,b))/6000)
    total=sum(cum[-1])
    passed=int(M<=1777 and D<=8)
    calc={'maxM':M,'windowStart':totals.index(M),'peakV':D,'peakK':diff.index(D)+2,
          'rmseA':R,'totalOn':total,'avgKHz':total/480,'hardOK':passed,
          'overBudget':sum(m>1777 for m in totals),'over8V':sum(x>8 for x in diff)}
    for key,value in calc.items():
        assert isclose(value,float(meta[key]),abs_tol=1e-11,rel_tol=1e-13),(tag,key)
    row=[tag,v,p if prefix=='W' else '',p if prefix=='E' else '',total,total/480,
         M,totals.index(M)/100,peak,D,R,passed,int(passed and peak<=148),sha]
    return row,totals,d


def scores(d,k):
    # Same D2 prediction as A8_core.txt and E3_core.txt. Use the logged current
    # and reference at the single common sample and check BOTH logged decisions.
    def center(x):
        return [a-sum(x)/3 for a in x]
    def rotation(x,b):
        return [cos(b)*x[i]+sin(b)/sqrt(3)*(x[(i-1)%3]-x[(i+1)%3]) for i in range(3)]
    def step(i,e,u,l,s):
        pole=center([u*(a==1)-l*(a==-1) for a in s])
        x=[a+1e-5/.01378*(b-.1*a-c) for a,b,c in zip(i,e,pole)]
        y=u-l-(1e-5/440e-6)*sum(a for a,t in zip(i,s) if t==0)
        return x,y
    s=d['D2_sold'][k]
    u,l=d['D2_Vup'][k],d['D2_Vdown'][k]
    w=1e-5*2*pi*50
    e=center(d['D2_eabc'][k])
    ref=rotation(center(d['iref'][k]),2*w)
    x1,d1=step(center(d['iabc'][k]),e,u,l,s)
    up,dn=(u+l+d1)/2,(u+l-d1)/2
    out={}
    for a in product((-1,0,1),repeat=3):
        dist=[abs(i-j) for i,j in zip(s,a)]
        if max(dist)>1:
            continue
        m=int(sum(dist))
        x2,_=step(x1,rotation(e,w),up,dn,a)
        d2=d1-(1e-5/440e-6)*sum(b for b,t in zip(x1,a) if t==0)
        Ji=sum((b-c)**2 for b,c in zip(x2,ref))/1e4
        Jv=(d2/100)**2
        F=Ji+d['lambda_v'][k]*Jv
        out[m]=min(out.get(m,(float('inf'),)),(F,a,Ji,Jv))
    return out


def decision(W,E):
    k=next(i for i in range(4000) if W['D2_snext'][i]!=E['D2_snext'][i])
    assert k==21 and W['D2_sold'][k]==(0,-1,1)
    for key in ('D2_sold','D2_eabc','D2_Vup','D2_Vdown','iref','iabc','lambda_v'):
        assert W[key][k]==E[key][k]
    zz=scores(W,k)
    f=[zz[m][0] for m in range(4)]
    w=W['lambda_sw'][k]
    eps=E['lambda_sw'][k]
    j=[a+w*m/6 for m,a in enumerate(f)]
    mw=j.index(min(j))
    me=next(m for m,x in enumerate(f) if x-min(f)<=eps)
    assert (mw,me)==(0,1)
    for d,m,g in [(W,mw,j[mw]),(E,me,f[me])]:
        assert d['D2_snext'][k]==zz[m][1]
        assert abs(d['Jmin'][k]-g)<1e-13
    assert 6*(f[1]-f[2])>6*(f[0]-f[1])
    print('W02/E02 first split',k,'required w >=',6*(f[1]-f[2]),'and <=',6*(f[0]-f[1]))
    save('decision.csv','k time_ms m Sa Sb Sc Ji Jv F F_x1000 J_x1000 gap_x1000 allowedE pickW pickE',
         ([k,k/100,m,*zz[m][1],*zz[m][2:],f[m],1000*f[m],1000*j[m],1000*(f[m]-min(f)),
           int(f[m]-min(f)<=eps),int(m==mw),int(m==me)] for m in range(4)))


def main():
    data={f'{a}{j:02}':measure(f'{a}{j:02}') for j in (1,2,3) for a in 'WE'}
    save('summary.csv','case lambda_v lambda_sw epsilon totalOn mean_kHz M peakWindowStart_ms peakPerGate D_V RMSE_A passBase passWith148 MATsha256',
         (a for a,_,_ in data.values()))
    _,a,x=data['W02']
    _,b,y=data['E02']
    save('windows.csv','start_ms W02 E02',((k/100,a[k],b[k]) for k in range(2001)))
    # Publish the derived window counts and the first split only.
    decision(x,y)
    print('PASS: six cases, 12,006 windows, pilot metrics and recorded first split')


if __name__=='__main__':
    main()
