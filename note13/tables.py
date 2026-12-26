"""Pack the three unaltered grids, or recheck any packed rows with Note 12."""
from pathlib import Path
import sys,gzip,csv,io,time
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'note12'))
if not __debug__:raise RuntimeError('Assertions required')
header='v100 q ell10000 R k fail M_sofar peakHi_nV mseLo_e12 mseHi_e12'.split()
def write(path,records):
    stream=io.StringIO()
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(header)
    w.writerows(records)
    path.write_bytes(gzip.compress(stream.getvalue().encode('ascii'),mtime=0))
def load(path):
    with gzip.open(path,'rt',encoding='ascii') as f:
        c=csv.reader(f)
        assert next(c)==header
        for z in c:
            assert len(z)==10
            yield tuple(x if not x or k==5 else int(x) for k,x in enumerate(z))
def pack(folder):
    def collect():
        for n in range(30,151,5):
            for e,tag in [(7000,'p70_'),(10000,'v'),(13000,'p130_')]:
                path=folder/f'{tag}{n}_4000_7800.csv'
                start=4000
                with path.open() as f:
                    for z in csv.DictReader(f):
                        assert int(z['left'])==start
                        yield [n,start,e,z['right'],z['k'],z['fail'],z['M_sofar'],z['peakHi_nV'],z['mseLo_e12'],z['mseHi_e12']]
                        start=int(z['right'])+1
                assert start==7801
    write(root/'base.csv.gz',collect())
def replay(path,start=0,stride=1):
    from physical import trace,F
    t=time.monotonic();num=0
    for i,z in enumerate(load(path)):
        if i<start or (i-start)%stride:continue
        n,q,e,r,*_=z
        row=trace(F(n,100),F(e,100),q,7800)
        assert row[:7]==z[3:],(i,z,row)
        num+=1
        if num%300==0:print('checked',i,num,'seconds',round(time.monotonic()-t),flush=True)
    print('passed',path.name,num)
if __name__=='__main__':
    if sys.argv[1]=='pack':pack(Path(sys.argv[2]) if len(sys.argv)>2 else root.parent/'note12')
    else:replay(root/sys.argv[1],*map(int,sys.argv[2:]))
