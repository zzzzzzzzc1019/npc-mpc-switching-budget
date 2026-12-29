"""Check geometry and coverage before reusing a paired model elimination."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,re
HOME=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError()
NANO=2285272063
alpha=(6000*NANO*NANO+10**13-1)//10**13
def geom(cells,live,v0):
    p=(HOME/cells)
    a=p.read_text().splitlines()
    assert len(a)==live and live>0
    maxv=0;minv=v0+1;lo=F(v0,10000);hi=F(v0+1,10000)
    for row in a:
        s,b,c,d,e,n,m,*xy=map(int,row.split())
        assert len(xy)==(n+m)*2 and n*m>0 and c>0 and e>0
        l=F(b,c);h=F(d,e)
        assert lo<=l<=h<=hi and 0<=s<=alpha
        minv=min(minv,10000*l);maxv=max(maxv,10000*h)
        p1=list(zip(xy[::2],xy[1::2]))
        for x in (l,h):
            ylo=max(r+t*x for r,t in p1[:n])
            yhi=-max(r+t*x for r,t in p1[n:])
            assert 0<=ylo<=yhi<=51000000
    sha=hashlib.sha256(p.read_bytes()).hexdigest().upper()
    return dict(cells=p.name,cellsha=sha,n_cells=live,vlo=str(minv),vhi=str(maxv))
def check(v0=7):
    assert v0 in (6,7)
    f=HOME/f'uv_{v0}_{v0+1}_0_51000_B1777_D8_U2285272063_windows_3999.txt'
    name='transfer.json' if v0==7 else 'transfer6.json'
    out=[]
    for seq,ratio in enumerate((10,7,13)):
        if seq:
            f=HOME/('ell'+str(ratio)+'_U'+str(NANO)+'_'+f.stem+'.txt')
        if not f.exists():break
        lines=f.read_text().splitlines()
        h=dict(v.split('=',1) for v in lines[0].split() if '=' in v)
        assert int(h['threshold'])==alpha and int(h['U_nA'])==NANO and h['mode']=='0'
        if seq:assert h['cellsha']==out[-1]['cellsha'] and h['box']==f.stem
        else:assert h['box']==f'{v0}_{v0+1}_0_51000_B1777_D8_U2285272063_windows'
        done=lines[-1].startswith('EXCLUDED')
        if done:
            assert lines[-1]=='EXCLUDED box='+h['box']
            last=lines[-2]
        else:
            if lines[-1]!='UNRESOLVED':break
            last=lines[-3]
        y=dict(v.split('=',1) for v in last.split(' ') if '=' in v)
        assert 'k' in y and 0<=int(y['k'])<=3999
        log=dict(ell=ratio/10,file=f.name,k=int(y['k']),live=int(y['live']),
                visits=int(y['visits']),budget=int(y['budget']),voltage=int(y['voltage']),sse=int(y['sse']),
                threshold=alpha,U_nA=NANO,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        if done:assert log['live']==0
        else:
            if log['k']!=3999 or not (HOME/(f.name+'.cells')).exists():break
            assert log['live']>0
            log.update(geom(f.name+'.cells',log['live'],v0))
        out.append(log)
        if done:break
    if out:(HOME/name).write_text(json.dumps(out,indent=2)+'\n')
    return out
if __name__=='__main__':
    for v in (7,6):
        data=check(v)
        print(v,[(d['ell'],d['k'],d['live']) for d in data], 'excluded' if data and data[-1]['live']==0 else 'not established')
