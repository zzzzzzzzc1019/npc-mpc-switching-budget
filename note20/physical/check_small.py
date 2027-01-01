"""Compare the min-plus updates with explicit legal words for short blocks."""
from blocks import np, product, time, nt, block
if not __debug__: raise RuntimeError('Enable assertions')
def altcheck():
    t0=time.perf_counter()
    n=0
    for H in [2,4,5]:
        states=np.array(list(product((-1,0,1),repeat=3)),dtype=np.int64)
        words=states[:,None,:]
        for _ in range(H-2):
            k,l=np.where(np.max(abs(words[:,-1,None,:]-states[None,:,:]),axis=2)<=1)
            words=np.concatenate([words[k],states[l,None,:]],axis=1)
        p=np.zeros((len(words),H,2),dtype=np.int64)
        p[:,1:,:]=np.cumsum(words[:,:,1:3]-words[:,:,:1],axis=1)
        bp=p.sum(axis=1)*(10**6//H)
        counts=abs(words[:,1:]-words[:,:-1]).sum(axis=(1,2))
        print('paths',H,len(words),int(counts.max()))
        for t in (0,161,333,752,999,1000,1666):
            for L in (7000,7440,7500,10000,13000):
                v=nt(t,H,L,[(1,0),(2,0)],10**6)
                vec=v[:,:,0][None,:,:]-10**6*p+bp[:,None,:]
                a,b=vec[:,:,0],vec[:,:,1]
                tot=(a*a+b*b-a*b).sum(axis=1)
                for p0 in (0,40000,80000,300000):
                    s0=int(np.min(tot+counts*(p0*10**6)))
                    test,flag=block(t,H,L,p0,13,.4)
                    assert test==s0,(H,t,L,p0,test,s0,flag)
                    n+=1
    assert n==420
    print('test count',n,round(time.perf_counter()-t0,3))
altcheck()
