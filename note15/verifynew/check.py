"""One constant weight pair on the 6001-point D2 grid, using confirm's checked kernels."""
import argparse,subprocess,sys,os,json,csv
from pathlib import Path
tree=Path(__file__).resolve().parent
sys.path.insert(0,str(tree.parent/'confirm'))
import cross as c
from dualcheck import F,snap
S=10**12
def screening(v,q,target):
    tmp=target/'source.tmp'
    c.export(tmp)
    try:
        subprocess.run(['pwsh','-NoLogo','-NoProfile','-File',str(tree/'screen.ps1'),str(v),str(q)],check=True)
    finally:
        tmp.unlink(missing_ok=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('v6',type=int)
    ap.add_argument('q',type=int)
    ap.add_argument('--reuse',action='store_true',help='skip C# sweep and trust a previously generated fast.csv')
    args=ap.parse_args();v,q=args.v6,args.q
    assert 0<=v<=1500000 and 0<=q<=30000
    target=tree/f'v{v}_q{q}'
    target.mkdir(exist_ok=True)
    if not args.reuse:screening(v,q,target)
    from verify import finish
    finish(v,q,target)
