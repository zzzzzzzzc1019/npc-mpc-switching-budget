"""Independent input transfer and slow exact fallback. See README.md."""
from dualcheck import *
def export(path=here/'source.tmp'):
    def convert(x):
        a,b=x
        n=a//(S//10**13)
        assert b<=(n+2)*(S//10**13)
        return n
    with path.open('x') as f:
        print(*map(convert,x0+(h0,V)),s0,file=f)
        print(*snap['on'],file=f)
        for e,ne,r in sources():
            print(*map(convert,e+ne+r),file=f)
opt=(1050000,7423)
left=(1046755,7422)
right=(1050133,7424)
topLeft=(1046755,7424)
bottomRight=(1050133,7422)
mid=(1048800,7422)
def prefix(e4,points):
    # Slow independent interval controller. Count only the shared history
    # before the first unequal command.
    x,h,s=x0,h0,s0;ms=list(snap['on']);ss=0;d=F(snap['peak_prior'])
    tests=[center(*pt) for pt in points]
    first=4000
    for k,(e,ne,r) in enumerate(sources(),30):
        row=cells(x,h,s,e,ne,r)
        choices=[]
        for n,i,u in tests:
            a,m,_,I,_,Z=select(row,(n,i,u))
            assert all((l-I)*n+(z-Z)*i+(w-m)*u>0 for j,w,l,_,z,_ in row if j!=a)
            choices.append(a)
        if len(set(choices))>1:
            first=k;break
        ms.append(m//SS)
        x,h=step(x,h,s,e,e4);s=a
        y,g=step(x,h,s,ne,e4)
        d=max(d,F(max(map(abs,h+g)),S))
        if k>=2000:ss+=norm(y,r)[1]
    cs=[0]
    for m in ms:cs.append(cs[-1]+m)
    M=max(a-cs[max(k-2000,0)] for k,a in enumerate(cs))
    return first,M,-(-d.numerator*10**9//d.denominator),upper(F(ss,6000*SS))
def summarize():
    assert F(snap['peak_prior'])<=F(7799379090,10**9)
    with (here/'sweep.csv').open() as f:rows=list(csv.DictReader(f))
    assert [(int(x['e4']),int(x['pair'])) for x in rows]==[(e4,b) for b in [1,0,2] for e4 in range(7000,13001)]
    out=[];rebuilt=[]
    for x in rows:
        e4,b=int(x['e4']),int(x['pair'])
        if x['status']=='check':
            if b:
                k,m,v,up=prefix(e4,[left,right if b==1 else topLeft])
            else:
                ans,_=replay(*opt,e4);k=4000;m,v,up=ans[5],ans[6],ans[4]
            rebuilt.append((e4,b,k,m,v,up))
        else:
            k,m=int(x['k']),int(x['open'])
            assert x['status']==('same' if k==4000 else 'split')
            assert int(x['marginE14'])>1200000000
            v=max(-(-int(x['dAbsE13'])//10000)+20,7799379090)
            up=-(-int(x['ssE12'])//6000)+52000000
        assert 30<=k<=4000 and (b or k==4000) and m<=1777 and v<=8000000000
        if not b and e4==7048:assert up==5131853413636
        elif b!=2:assert up<5131853413635
        out.append((e4,b,k,m,v,up))
    with (here/'slow.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('e4 pair splitK maxM upperD9 upperPrefix12'.split());w.writerows(rebuilt)
    return out,rebuilt
def main():
    out,rebuilt=summarize()
    lines=[]
    for b in [1,0,2]:
        group=[p for p in out if p[1]==b and (b or p[0]!=7048)]
        lines.append(['all other baseline scenarios','opposite corner pair','left pair'][b]+': '+str(dict(
            n=len(group),same=sum(k==4000 for e,_,k,m,v,u in group),
            maxOpen=max(p[3] for p in group),peak9=max(p[4] for p in group),
            largestUpper12=max(p[5] for p in group),e4max=max(group,key=lambda p:p[5])[0],
            nSlow=sum(q[1]==b for q in rebuilt))))
    for pt in [left,right]:
        k,m,v,u=prefix(7048,[pt,opt]);assert k<4000 and m<=1777 and v<=8000000000 and u<5131853413635
        lines.append(f'{pt} versus B at e4=7048: first split k={k}, prefix M={m}, D9<={v}, partial upper12={u}')
    lines.append('This excludes every two-piece cover using single-scenario command-prefix certificates and the stated checks.')
    from threshold import staircase
    lines.extend(staircase(out))
    print('\n'.join(lines));(here/'bounds.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':
    if 'export' in sys.argv:export()
    else:main()
