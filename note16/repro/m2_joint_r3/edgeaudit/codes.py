"""Integer first-code availability at all integer q in represented sectors. No MAT files."""
from row_check import *
def testpoint(v,q,n,p):
    X,s=Y,22
    for k in range(n):
        tab=scores(X,s,k)
        a=min(((i+m*q)*v.denominator+z*v.numerator,j) for j,(i,z,m) in tab.items())[1]
        X=next_x(X,S[s],k,p)
        _,d,t=next_x(X,S[a],k+1,p)
        if abs(d)>8*t:return k+2
        s=a
    return None
def evaluate(fn):
    dat=json.loads((here/fn).read_text());h=dat['h']
    e=dat['events']
    result=[];failed=[]
    j=0
    for q in range(dat['lo'],dat['hi']+1):
        while F(e[j]['q'])<q:j+=1
        if F(e[j]['q'])==q:
            t,closed=e[j]['actual']
            v=F(t)
        else:
            a,b,closed=e[j-1]['right']
            v=F(a)+F(b)*q
        p=(v*10**6).__ceil__() if closed else (v*10**6).__floor__()+1
        v0=F(p,10**6)
        for ell in (7,10,13):
            k=testpoint(v0,q,h,ell)
            if k:
                failed.append([q,p,k,ell])
                break
        result.append([q,p,k])
    print(fn,len(result),failed,flush=True)
    return dict(h=h,total=len(result),naive_failures=failed,rows=result)
if __name__=='__main__':
    out={}
    for name in sys.argv[1:]:
        out[name]=evaluate(name)
        (here/'codes.json').write_text(json.dumps(out))
