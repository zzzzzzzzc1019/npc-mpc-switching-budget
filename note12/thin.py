"""Minimum number of additional records for the fixed lower threshold
from the supplied pool, treating the three base tables as already known.
"""
from frontier import values,cases,csv,root,inf
def choose():
    t=4926677988149
    with (root/'sparse601.csv').open() as f:
        reader=csv.reader(f);head=next(reader);pool=list(reader)
    out=[];required=0;gaps=[]
    for n in range(30,151,5):
        X=list(map(max,zip(*(values(f) for f in cases(n)))))
        pending=[4000+i for i,y in enumerate(X) if y<t+2]
        required+=len(pending)
        def allowed(z):
            return int(z[0])==n and (z[5] or int(z[8])>t or z[:4]==['90','7054','704','7060'])
        rows=[row for row in pool if allowed(row)]
        while pending:
            q=pending[0]
            j=max((z for z in rows if int(z[1])<=q<=int(z[3])),key=lambda z:int(z[3]))
            out.append(j);gaps.append((n,q))
            pending=[a for a in pending if a>int(j[3])]
        for z in rows:
            assert sum(int(z[1])<=x<=int(z[3]) for v,x in gaps if v==n)<=1
    print('required',required,'additional',len(out),'pool',len(pool))
    assert len(out)==len(gaps)
    with (root/'cover601.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(out)
if __name__=='__main__':choose()
