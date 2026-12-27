"""Off-grid check with the outward interval kernel. No early termination."""
from tables import root,csv,sys
from cross12 import repeat,F
from components import probes
def full(n,q,items):
    for e in items:
        M,peak,a,b=repeat(n,q,F(e,100))
        assert M!='unknown' and a+1==b
        yield e,M,round(peak,9),a,b
if __name__=='__main__':
    for row in full(90,7054,probes):
        print(*row,flush=True)
