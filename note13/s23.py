"""Re-evaluate the S23 claims on a table of derived action groups.
The ranking and interval arithmetic upstream of this table require the private D2 log.
"""
from pathlib import Path
import csv,gzip
from itertools import accumulate
if not __debug__:raise RuntimeError("Keep assertions enabled.")
def windows(m):
    p=[0,*accumulate(m)]
    assert len(p)==4001
    return [p[k+2000]-p[k] for k in range(2001)]
def changed(z,q):
    return [k for k,row in enumerate(z) if not row[3]<=q<=row[4]]
def main():
    with gzip.open(Path(__file__).with_name('s23.csv.gz'),'rt') as f:
        data=list(csv.reader(f))
    z=[list(map(int,row)) for row in data[1:]]
    assert [r[0] for r in z]==list(range(4000))
    assert all(0<=a<27 and 0<=m<=3 and 4000<=l<=6811<=h<=7800 for k,a,m,l,h,*_ in z)
    ms=[r[2] for r in z]
    w=windows(ms)
    bad=[k for k,v in enumerate(w) if v>1777]
    assert bad==[777,789,791,792,796,802,803,804]
    assert (w[0],w[-1],max(w),sum(ms[:777]),sum(ms[2000:2777]))==(1765,1766,1778,682,695)
    end=bad[0]+1999
    assert end==2776
    assert max(r[3] for r in z[:end+1])==6801 and min(r[4] for r in z[:end+1])==6821
    assert changed(z,6800)==[2117,3118] and changed(z,6801)==[3118]
    assert changed(z,6821)==[] and changed(z,6822)==[1910]
    assert z[1910][1:3]==[2,1] and z[1910][7:9]==[1,0]
    assert all(s<=1910<s+2000 for s in bad)
    for q,column in [(6800,5),(6822,7)]:
        assert changed(z,q)==[k for k,r in enumerate(z) if r[column]!=r[1]]
        assert all(r[column+1]==r[2] for r in z if r[column]==r[1])
    corrected=ms.copy();corrected[1910]-=1
    assert max(windows(corrected))==1777
    assert [r[8] for r in z]==corrected
    print('S23 starts',bad,'joint decisions',max(bad),end,'first loss',end)
    print('M on measured decisions',max(w),'M under frozen re-scoring',max(windows(corrected)))
if __name__=='__main__':main()
