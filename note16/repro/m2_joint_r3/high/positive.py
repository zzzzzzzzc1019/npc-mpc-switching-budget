"""Independent positive witness and necessary-condition implementation check."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(root.parent.parent/'m2_datafree_r1'))
import window as w
s=22
y=(w.r[0],0,0,0)
rows=[]
for k in range(4000):
    j,rad=w.select(y,s,k,1777360,8531)
    y=w.step(y,s,k,7)
    y2=w.step(y,j,k+1,7)
    assert abs(y2[1])+y2[3]<=8*w.T
    if k>=2000:
        I,eI,_,_=w.err(y2,k+2)
        rows.append((I-eI,I+eI,j))
    s=j
assert len(rows)==2000
E=[sum(a[1] for a in rows[i:i+16]) for i in range(0,2000,16)]
assert sum(E)*10**18<=6000*2328749103**2*w.T**2
# State t corresponds to k=t-2. Applied action s_t was selected at k+1.
(root/'positive.txt').write_text(''.join(str(w.ceildiv(E[i],w.T**2))+' '+' '.join(str(t[2]) for t in rows[16*i+1:16*i+16])+'\n' for i in range(125)))
print("Witness blocks with energy <=440",sum(x<=440*w.T**2 for x in E))
