"""Second interval arithmetic implementation. Audit one minimax witness at 61 points."""
from cross12 import repeat,root
import csv
def main():
    result=[]
    for ell in range(70,131):
        m,d,a,b=repeat(80,6811,ell)
        assert m<=1777 and d<8
        result.append((ell,m,d,a,b))
    assert max(z[-1] for z in result)==4734062414966
    with (root/'verify61.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('ell100 M peakHiApprox mseLo_e12 mseHi_e12'.split())
        w.writerows(result)
    print(max(r[1] for r in result),max(r[2] for r in result))
if __name__=='__main__':main()
