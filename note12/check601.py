"""Second kernel. Read all rows, compare window peaks, d ceiling and MSE bounds."""
from cross12 import root,repeat,F
import csv,math
def main():
    with (root/'witness601.csv').open() as f:
        rows=list(csv.reader(f))[1:]
    assert len(rows)==601
    for e,row in enumerate(rows,700):
        n,q,x,m,d,a,b=map(int,row)
        assert (n,q,x)==(105,7521,e)
        mu,du,left,right=repeat(n,q,F(e,10))
        assert mu==m<=1777 and math.ceil(du*1e9)==d<=8000000000 and a==left and b==right
        if e%50==0:print(e,'OK',flush=True)
if __name__=='__main__':main()
