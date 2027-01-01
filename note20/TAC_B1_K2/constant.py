from tree import Fr, time, math, kids, DD, D, R, Q, past, x0
def calc(top='.3',pause=.9):
    assert Fr(top)<=Fr('.5')
    radix=int(Fr(top)*DD)
    T=2000
    old=[sum(past)]
    for i in past:old.append(old[-1]-i)
    tick=t0=time.perf_counter()
    # upper endpoint open except the final query. Store intervals for both endpoints.
    todo=[(x0,15,0,(0,0),(radix,radix),0,0,0,0,0)]
    leaves=[];N=0
    while todo:
        x,j,k,l,u,e,n,mb,pk,el=todo.pop()
        N+=1
        if pause and N%1600==0:
            time.sleep(pause*(time.perf_counter()-tick))
            tick=time.perf_counter()
        vals=kids(x,j,k,radix)
        for p,(g0,g1,i,m,y,a,b) in enumerate(vals):
            if p+1==len(vals):v=(radix,radix)
            else:v=vals[p+1][:2]
            w=(g0,g1)
            # all cut pairs either separate strictly or are the original endpoints
            if w[0]>u[1] or v[1]<l[0]:continue
            assert w[1]<u[0] and v[0]>l[1]
            L=max(l,w);U=min(u,v)
            assert L[1]<U[0]
            M=max(mb,n+m+old[k]);P=max(pk,abs(y[2]))
            if k+1<T:
                todo.append((y,i,k+1,L,U,e+b,n+m,M,P,el+a))
            else:
                leaves.append((L,U,e+b,M,n+m,P,el+a))
    leaves.sort()
    assert leaves[0][0]==(0,0) and leaves[-1][1]==(radix,radix) and all(a[1]==b[0]for a,b in zip(leaves,leaves[1:]))
    print('constant domain',top,len(leaves),N,round(time.perf_counter()-t0,3))
    def show(a):return (a[0][0]/DD,a[0][1]/DD,a[1][0]/DD,a[1][1]/DD,math.sqrt(a[2]/D/6000),a[3],a[4],a[5]/Q)
    bad=[a for a in leaves if a[3]>1777 or a[5]+R>8*Q or a[2]*625>1296*6000*D]
    if bad:print('first fail',len(bad),show(bad[0]));assert bad[0][3]>1777 or bad[0][5]-R>8*Q or bad[0][6]*625>1296*6000*D
    for z in ('.1','.11','.12','.14','.15','.2','.3','.4','.41','.5'):
        if Fr(z)>Fr(top):continue
        sub=[i for i in leaves if i[0][0]<=Fr(z)*DD]
        assert sub[-1][0][1]<Fr(z)*DD
        print('subset',z,len(sub),'minmaxR',math.sqrt(min(a[6]for a in sub)/6000/D),math.sqrt(max(a[2]for a in sub)/6000/D),'maxM',max(a[3]for a in sub),max(a[4]for a in sub),'maxD',(max(a[5] for a in sub)+R)/Q)
        if z=='.1':
            for q in sub:print('cell',show(q))
calc('.5',pause=0)
