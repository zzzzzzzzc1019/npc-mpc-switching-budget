"""Reproduce selected extrema and counterexamples to guide future paired complete-model runs.
Run next to fresh.py. This only solves the prescribed reduced model.
"""
from pathlib import Path
from fresh import run
import csv
HOME=Path(__file__).resolve().parent
TESTS=[(7000,'G3'),(10000,'G3'),(13000,'G3'),(7006,'A_R'),(7104,'A_D'),(12879,'A_H_M'),
       (7011,'H_R'),(7187,'H_D_max'),(7248,'H_D'),(7598,'H_D'),(7691,'H_D'),(7752,'H_D')]
PAIRS=[(999765,7326),(888680,7166),(1110850,7678),(1333020,7678),(888680,7678)]
def go():
    output=[]
    for p,q in PAIRS:
        part=[]
        for e,why in TESTS:
            M,l,h,a,b,q1,q2=run(p,q,e)
            assert l<=h and a<=b and q1<=q and (q2 is None or q<=q2)
            result='pass' if M<=1777 and h<=8*10**9 else 'fail' if M>1777 or l>8*10**9 else 'undecided'
            part.append(dict(p=p,q=q,ell10000=e,selection=why,M=M,Dlo_nV=l,Dhi_nV=h,Rlo_nA=a,Rhi_nA=b,
                      q_keep_low=q1,q_keep_high=q2,h8_limits=result))
        output+=part
        print(p,q,max(x['M'] for x in part),max(x['Dhi_nV'] for x in part),max(x['Rhi_nA'] for x in part),
             [x['ell10000'] for x in part if x['h8_limits']!='pass'])
    with (HOME/'pair_review.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(output[0]));w.writeheader();w.writerows(output)
if __name__=='__main__':go()
