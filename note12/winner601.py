"""Verify all 601 fixed-inductance outcomes independently with interval arithmetic."""
from cross12 import repeat,root,F
import csv,math
def main():
    rows=[]
    for e in range(700,1301):
        m,d,a,b=repeat(90,7054,F(e,10))
        assert m<=1777 and d<8
        rows.append((90,7054,e,m,d,a,b))
        if e%50==0:print(e,'verified',flush=True)
    assert max(row[-1] for row in rows)==4926677988149
    print(max(z[3] for z in rows),max(z[4] for z in rows))
    with (root/'winner601.csv').open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('v100 q ell1000 maxM peakHiApprox mseLo_e12 mseHi_e12'.split());w.writerows(rows)
if __name__=='__main__':main()
