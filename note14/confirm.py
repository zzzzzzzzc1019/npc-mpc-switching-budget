"""Independent checks on derived D2 confirmation rows and the reduced-model transfer.
No original waveforms or solver files. Prefix equality of measured signals and
actual commanded IDs are reported diagnostics from the local MAT-file check.
"""
from variable import rows as choices,opts
from contest import *
from collections import defaultdict
def compact(label):
    tabs=defaultdict(list)
    with gzip.open(here/(label+'.csv.gz'),'rt') as f:
        z=csv.reader(f);next(z)
        for tag,v,q,m,*g in z:tabs[tag].append((int(v),int(q),int(m),*map(int,g)))
    return tabs
def compare():
    data=compact('confirmation')
    prev=compact('original')
    with (here/'confirm.csv').open() as f:rows=list(csv.DictReader(f))
    assert len(rows)==33 and list(data)==[r['source'] for r in rows]==[f'C{i:02d}' for i in range(1,34)]
    hard=[];red={}
    for idx,r in enumerate(rows,1):
        tag=r['source'];trace=data[tag];base=int(r['baseID'])
        assert len(trace)==4000 and all(t[0]==round(float(r['lambda_v'])*100) for t in trace)
        price=[int(r['code'])]*4000
        if idx in (3,4) or idx>=24:
            price[764:928]=[7051]*164;price[928:1143]=[7056]*215
        if 8<=idx<=10:price[1901+idx]=6822
        if idx==11:price[1910:]=[6822]*2090
        assert price==[v[1] for v in trace]
        assert int(r['updates'])==sum(a!=b for a,b in zip(price,price[1:]))
        c=[0]
        for t in trace:c.append(c[-1]+t[2])
        w=[b-a for a,b in zip(c,c[2000:])]
        assert len(w)==2001 and max(w)==int(r['maxM']) and c[-1]==int(r['totalOn'])
        assert w.index(max(w))==int(r['windowStart']) and sum(v>1777 for v in w)==int(r['overBudget'])
        assert int(r['firstLossK'])==next((j+1999 for j,v in enumerate(w) if v>1777),-1)
        assert int(r['conditionOK'])==1
        assert (max(w)<=1777 and float(r['peakV'])<=8)==bool(int(r['hardOK']))==bool(int(r['validPass']))
        if int(r['hardOK']):hard.append(idx)
        if base:
            assert r['eventOK']==r['prefixExact']=='1'
            k=int(r['expectedK']);assert int(r['firstDiffK'])==k
            original=prev[f'S{base:02d}']
            take=4000 if k==-1 else k
            assert all(a[2:]==b[2:] for a,b in zip(trace[:take],original[:take]))
            assert k<0 or trace[k][3:]==original[k][3:]
            assert int(r['sameAll'])==int(k==-1)
        if 12<=idx<=23:
            p=run('W',trace[0][0],price[0],1000*F(r['ell']),stop=False)
            red[idx]=(p[6],p[7]/1e9,math.sqrt(p[9]/1e12))
            if idx<=17:
                assert all(abs(x-float(r[key]))<2e-9 for x,key in zip(red[idx],['redM','redPeakV','redRMSE']))
    for family in [(5,6,8,10),(7,9,11)]:
        blocks=[[x[2:] for x in data[f'C{idx:02d}']] for idx in family]
        assert all(t==blocks[0] for t in blocks)
    print('confirmed hard passes',len(hard),'fail IDs',sorted(set(range(1,34))-set(hard)))
    print('unmodified by joint schedule',sum(int(a['sameAll']) for a in rows[23:]))
    for i in (18,20,22):
        a,b=rows[i-1:i+1]
        print('ell',a['ell'],'7423/7339 reduced, full',red[i][2],red[i+1][2],a['rmseA'],b['rmseA'])
        assert float(a['rmseA'])<float(b['rmseA']) and float(a['peakV'])>float(b['peakV'])
    tape=data['C04'];k=2789
    assert sum(z[2] for z in tape[k-1999:k])==1775 and int(rows[3]['firstLossK'])>k
    tag,i,n,s,*xy=next(z for z in choices('confirmation') if z[:2]==['C04',k])
    assert (n,s)==(90,12)
    b={j:(m,x,y) for (j,m),x,y in zip(opts[s],xy[::2],xy[1::2])}
    assert [b[j][0] for j in (12,21,24,25)]==[0,1,2,3]
    for c in (1,2):assert b[21][c]+b[25][c]+2<2*b[24][c]
    vals={j:600*x+540*y for j,(m,x,y) in b.items()}
    base=min(vals.values())
    for j,v in vals.items():assert abs(v-base-1800*10**12)>1140
    assert min((b[j][0],v,j) for j,v in vals.items() if v-base<=1800*10**12)[2]==24
    for q,mx,best in [(7054,3,12),(2000,3,21),(0,2,24)]:
        assert all(vals[j]-vals[best]+(m-b[best][0])*q*10**12>1140
                   for j,(m,x,y) in b.items() if j!=best and m<=mx)
    print('C04 k=2789:',[(j,b[j][0],(vals[j]-base)/1e12) for j in (12,21,24,25)])
if __name__=='__main__':compare()
