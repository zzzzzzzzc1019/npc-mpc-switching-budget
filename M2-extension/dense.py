"""Generate replayable outer leaf records for the 6001-grid experiment.
Syntax: python -B dense.py NEW_DIRECTORY [start [stride]]
Disjoint shards can write to the same directory. Resume only unmodified runs.
The CSVs in the destination are checkpoints, not reference inputs.
"""
from band import csv,sys,time,Path,F,cover,head
def run(dst,start=7000,stride=1):
    assert 7000<=start<=13000 and stride>=1
    dst.mkdir(exist_ok=True,parents=True)
    stamp=time.monotonic()
    for chunk in range(start,13001,20*stride):
        out=dst/f'rows_{chunk}_{stride}.csv'
        if out.exists():continue
        rows=[]
        for e in range(chunk,min(13001,chunk+20*stride),stride):
            for z in cover(F(e,10),7423,v100=105,radius=F(1,10**6)):
                rows.append((e,*z[1:]))
        part=out.with_suffix('.part')
        with part.open('w',encoding='ascii',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(['ellE4',*head[1:]])
            w.writerows(rows)
        part.replace(out)
        print(chunk,e,'leaves',len(rows),'M',max(z[6] for z in rows),'D',max(z[7] for z in rows),
              'mseHi',max(z[-1] for z in rows),'elapsed',round(time.monotonic()-stamp,1),flush=True)
if __name__=='__main__':run(Path(sys.argv[1]),*map(int,sys.argv[2:]))
