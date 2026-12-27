"""Whole static write-error curve from end lengths of adjacent active codes.
No relation to a disturbance resampled at every step.
"""
from slice2 import loadcells,evalblock,math
from itertools import groupby
def values(tab,idx):
    points=sorted((rec[idx],n,q) for n,v in tab.items() for q,rec in enumerate(v) if not rec[5])
    end={n:[0]*(len(v)+2) for n,v in tab.items()}
    opt=[]
    for h,n,q in points:
        a=end[n]
        l=a[q];r=a[q+2]
        size=l+1+r
        a[q+1-l]=a[q+1+r]=size
        while 2*len(opt)+1<=size:
            center=q-l+len(opt)
            opt.append((h,n,center))
    return opt
def check():
    data=loadcells()
    w,e=[(values(data[m],8),values(data[m],9)) for m in 'WE']
    for m,(lo,hi) in zip('WE',(w,e)):
        assert len(lo)==len(hi) and all(x[0]<=y[0]<=x[0]+1 for x,y in zip(lo,hi))
        for r in [0,1,5,10,20,50,100,len(lo)-1]:
            h,n,k=hi[r];assert evalblock(data[m],r)[2]==h
            assert max(y[9] for y in data[m][n][k-r:k+r+1])==h
        print(m,'last radius',len(lo)-1,hi[-1])
    D=[]
    for i in range(max(len(w[0]),len(e[0]))):
        if i>=len(w[0]):D.append('only E')
        elif i>=len(e[0]):D.append('only W')
        elif w[1][i][0]<e[0][i][0]:D.append('W')
        elif e[1][i][0]<w[0][i][0]:D.append('E')
        else:D.append('?')
    groups=[(v,len(list(g))) for v,g in groupby(D)]
    print('groups',len(groups))
    assert groups==[('W',6),('E',2349),('only E',2205)]
    k=0
    for v,n in groups:
        if k<=200 or k+n==len(D):print(k,k+n-1,v)
        k+=n
    for f,g in ((1,3),(1,1),(3,1),(6,1)):
        cmp=[]
        for i in range(len(w[0])):
            j=(i*f+g-1)//g
            if j>=len(e[0]):break
            if w[1][i][0]<e[0][j][0]:cmp.append('W')
            elif e[1][j][0]<w[0][i][0]:cmp.append('E')
            else:raise ArithmeticError('inconclusive comparison')
        print('r_E = ceil(r_W *',f,'/',g,')',[(v,len(list(b))) for v,b in groupby(cmp)])
    for r in range(0,12):
        print(r,*[(math.sqrt(t[1][r][0]/1e12),*t[1][r][1:]) for t in [w,e]])
if __name__=='__main__':check()
