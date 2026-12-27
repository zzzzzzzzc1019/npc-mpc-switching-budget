"""Compare the two models only on an explicitly paired 4 x 6 table.
Use the published forward-error recurrence, with no simulations or raw MAT.
"""
from pathlib import Path
from decimal import Decimal as D
from fractions import Fraction as F
import sys,csv
from replay import read
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'note12'))
from physical import trace

def run():
    with (root/'note13'/'D2.csv').open(encoding='ascii') as f:
        data={r['source']:r for r in csv.DictReader(f)}
    data.update({int(r['id']):r for r in read('runs.csv')})
    E=(7000,10000,12900,12915,12925,13000)
    specs=[(80,6811,('S08','S03','S18',16,36,'S13')),
           (80,6822,(42,40,61,17,37,44)),
           (105,7423,(43,41,62,19,39,45)),
           (105,7521,('S10','S05','S20',18,38,'S15'))]
    reduced={};full={}
    for v,q,refs in specs:
        X=[];Y=[]
        for e,key in zip(E,refs):
            r=data[key]
            assert int(r['code'])==q and D(r['lambda_v'])*100==v and D(r['ell'])*10000==e
            u=trace(F(v,100),F(e,100),q,q)
            assert u[1]==3999 and not u[2] and u[3]<=1777 and u[4]<=8000000000
            X.append((u[3],u[4],u[5],u[6]))
            Y.append((int(r['maxM']),D(r['peakV']),D(r['rmseA'])))
            print(q,e,key,u[3],r['maxM'],u[6],r['rmseA'])
        mx=tuple(map(max,zip(*X)));my=tuple(map(max,zip(*Y)))
        reduced[q]=mx
        if my[0]<=1777 and my[1]<=8:full[q]=my
        print('maxima',q,mx,my,'D2 failures',sum(m>1777 or d>8 for m,d,_ in Y))
    assert reduced[6811][3]<min(r[2] for q,r in reduced.items() if q!=6811)
    assert reduced[7521][3]<reduced[7423][2]
    assert set(full)=={7423,7521} and full[7423][2]<full[7521][2]
    print('different choices: reduced 6811, D2 7423')
if __name__=='__main__':run()
