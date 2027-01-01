"""A local constant-tolerance orbit. This is separate from the constructed K=2 transient."""
from local import au, Q, D, ZS, NN, Vv, u, xc, exactphi, scale, I3, pd, pi, sub, mul, tr, cm, boundtest, G0, R
boundtest()
assert pd(pi)
cm(u)
m,t=exactphi(u)
aa=sub(scale(I3,-t),m)
assert pd(sub(scale(mul(tr(aa),aa),4),scale(I3,t*t)))
x=xc
prev=18
total=energy=peak=0
lower=0
upper=gap=1000*ZS
assert au.R*10**8==Q
for k,j in enumerate(u):
    opts=au.options(x,prev,k)
    f={a:(z[0]*NN+Vv*z[2], z[1]*NN+Vv*z[3]) for a,(w,y,z) in opts.items()}
    cost0,cost1=f[j]
    turns,x,z=opts[j]
    total+=turns
    peak=max(peak,abs(x[2])+au.R)
    energy+=z[1]
    lower=max(lower,cost1-min(a for a,b in f.values()))
    upper=min([upper]+[f[a][0]-min(b for c,b in f.values()) for a in f if opts[a][0]<turns])
    gap=min([gap]+[f[a][0]-cost1 for a in f if opts[a][0]==turns and a!=j])
    prev=j
assert prev==8 and sum(abs(a+b) for a,b in zip(x,xc))*10**10<Q
assert lower*1000<14485*ZS and upper*1000>14641*ZS and gap*1000>259*ZS
assert total==842 and peak*1000<5484*Q and energy*10**6<1430**2*3000*D
print('period turns, D, R',2*total,peak/Q,(energy/(3000*D))**.5)
print('h, tie separation',lower/ZS,upper/ZS,gap/ZS)
