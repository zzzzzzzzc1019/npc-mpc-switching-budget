"""Effect of a new incumbent on certificate count. Run after confirm and check.py."""
import argparse,sys,csv,json
from pathlib import Path
tree=Path(__file__).resolve().parent
base=tree.parent/'confirm'
sys.path.insert(0,str(base))
from cross import F,fixed,left,right,prefix,replay
from expand import l,r,a,d

def bound(T,other,exception):
    lower,upper=T
    z=F('7424.8')
    u0,_=replay(*left,7035,[(l,a),(r,a),(l,z),(r,z)])
    u1,_=replay(1050000,7424,7008,[(l,z),(r,z),(r,d),(l,d)])
    assert upper<min(u0[3],u1[3])
    k,m,v,h=prefix(exception,[left,(1046755,d)])
    assert k<4000 and m<=1777 and v<=8000000000 and max(other,h)<lower
    return dict(new_MSE12=T,lower_strip_MSE12=u0[3:5],upper_strip_MSE12=u1[3:5],
                gap12=u0[3]-upper,other_opposite_prefix_upper12=other,
                special_e4=exception,top_left_split_k=k,prefix_M=m,prefix_Dhi9=v,
                prefix_MSEhi12=h,R1_min_witnesses=1,R2_min_witnesses=2)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('v6',type=int,nargs='?',default=1063000)
    p.add_argument('q',type=int,nargs='?',default=7368)
    args=p.parse_args()
    dest=tree/f'v{args.v6}_q{args.q}'
    z=json.loads((dest/'summary.json').read_text())
    assert z['v6']==args.v6 and z['q']==args.q and z['status']=='pass'
    with (dest/'verified.csv').open() as f:vals=list(csv.DictReader(f))
    assert [int(t['e4']) for t in vals]==list(range(7000,13001))
    assert all(int(t['M'])<=1777 and int(t['Dhi12'])<=8000000000000 for t in vals)
    T=[max(int(t[k]) for t in vals) for k in ['MSElo12','MSEhi12']]
    assert T==z['peak_MSE12']
    with (base/'slow.csv').open() as f:slow={int(x['e4']):x for x in csv.DictReader(f) if x['pair']=='1'}
    with (base/'sweep.csv').open() as f:fast={int(x['e4']):x for x in csv.DictReader(f) if x['pair']=='1'}
    assert sorted(fast)==list(range(7000,13001))
    assert set(slow)=={e for e,x in fast.items() if x['status']=='check'}
    ub={}
    for e,x in fast.items():
        if e==7035:continue
        if e in slow:
            t=slow[e];assert int(t['maxM'])<=1777 and int(t['upperD9'])<=8000000000
            ub[e]=int(t['upperPrefix12'])
        else:
            assert x['status'] in ('same','split') and int(x['marginE14'])>1200000000
            assert int(x['open'])<=1777 and int(x['dAbsE13'])+200000<=8*10**13
            ub[e]=-(-int(x['ssE12'])//6000)+52000000
    out=bound(T,max(ub.values()),7035)
    out['other_peak_e4']=max(ub,key=ub.get)
    string=json.dumps(out,indent=2)
    (dest/'bridge.json').write_text(string+'\n',encoding='utf8');print(string)
if __name__=='__main__':main()
