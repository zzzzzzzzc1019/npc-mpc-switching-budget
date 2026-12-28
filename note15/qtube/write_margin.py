"""Exact arithmetic for three static write-error models. All inputs are in q."""
from fractions import Fraction as F
import csv
import io

P = 10**12
STEP = F(1,10)


def floor(x):
    return x.numerator//x.denominator


def ceil(x):
    return -floor(-x)


def dec(z,n=12):
    sign='-' if z<0 else ''
    z=abs(z)
    return f'{sign}{z//10**n}.{z%10**n:0{n}d}'


def exact(x,n=12):
    assert (x*10**n).denominator==1
    return dec(int(x*10**n),n)


def bounds(pair,n=24):
    lo,hi=pair
    assert lo<=hi
    return '['+dec(floor(lo*10**n),n)+', '+dec(ceil(hi*10**n),n)+']'


def safe_radius(d):
    # One-sided rational rounding guarantees a closed error set even for
    # excluded endpoints of the true optimal set.
    r=F(ceil(d*P)-1,P)
    assert 0<=r<d
    return r


def distances(piece,x):
    (a,b),(c,d)=piece
    assert a<=b<x<c<=d
    return min(x-b,c-x),min(x-a,d-x)


def blocks(codes):
    assert codes and codes==sorted(set(codes))
    result=[]
    for k in codes:
        if result and k==result[-1][1]+1:
            result[-1]=(result[-1][0],k)
        else:
            result.append((k,k))
    return result


def maximizer(ranges):
    """Declare a unique best center only after strict interval separation."""
    key=max(ranges,key=lambda k:ranges[k][0])
    assert all(other==key or ranges[key][0]>r[1] for other,r in ranges.items()),'Unresolved tie'
    return key


def analyze(pieces,codes):
    """Each piece is ((a_lo,a_hi),(b_lo,b_hi)). The roots are enclosed."""
    assert pieces and codes
    centers={}
    radii={}
    for i,((a,b),(c,d)) in enumerate(pieces):
        assert 0<a<=b<c<=d
        centers[i]=((a+c)/2,(b+d)/2)
        radii[i]=((c-b)/2,(d-a)/2)
    j=maximizer(radii)
    mid=centers[j]
    # Only a rounded, writable rational value is used for this concrete bound.
    c12=F(floor((mid[0]+mid[1])*P/2+F(1,2)),P)
    r12=safe_radius(distances(pieces[j],c12)[0])
    grid={}
    by_index={}
    for k in codes:
        x=k*STEP
        candidates=[i for i,((a,b),(c,d)) in enumerate(pieces) if b<x<c]
        assert len(candidates)==1,(k,'not strictly interior')
        by_index[k]=i=candidates[0]
        grid[k]=distances(pieces[i],x)
    kmax=maximizer(grid)
    x=kmax*STEP
    rho=safe_radius(grid[kmax][0])
    runs=blocks(codes)
    largest=max(b-a+1 for a,b in runs)
    best_runs=[(a,b) for a,b in runs if b-a+1==largest]
    code_radii={k:min(k-a,b-k) for a,b in runs for k in range(a,b+1)}
    assert set(code_radii)==set(codes)
    count=max(code_radii.values())
    buf=io.StringIO(newline='')
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(['q10','q','lambda_sw','lambda_v','component','safe_abs_dq',
                'safe_abs_dlambda_sw','safe_grid_steps','max_continuous_write_margin'])
    for k in codes:
        d=safe_radius(grid[k][0])
        w.writerow([k,exact(k*STEP,1),exact(k*STEP/10**6,7),'1.05',by_index[k]+1,
                    exact(d),exact(d/10**6,18),code_radii[k],int(k==kmax)])
    lines=['## 静态写入误差的三种次序','',
           '所有误差均指对一次写入的常量施加扰动，全时域保持该值。下列半径以 $q$ 为单位。',
           '把半径乘 $10^{-6}$ 即得实际开关权重误差半径。','',
           '### 1. 可写任意实数，再受静态偏差','',
           f'最长分支是第 {j+1} 段。精确中心的包络为 {bounds(mid)}，对称半径上确界的包络为 {bounds(radii[j])}。',
           f'可取有限小数 $q={exact(c12)}$，对应 $\\lambda_{{sw}}={exact(c12/10**6,18)}$。',
           f'已核实 $|\\delta q|\\le {exact(r12)}$ 时保留最优值。',
           '', '### 2. 先写入 0.1 网格，再受静态偏差','',
           f'距最近边界最远的已写码为 $q={exact(x,1)}$，对应 $\\lambda_{{sw}}={exact(x/10**6,7)}$。',
           f'对称半径上确界的包络为 {bounds(grid[kmax])}。',
           f'保守闭界为 $|\\delta q|\\le {exact(rho)}$，等价于 $|\\delta\\lambda_{{sw}}|\\le {exact(rho/10**6,18)}$。']
    if x-STEP/2<mid[0] and mid[1]<x+STEP/2:
        lines.append('实轴中心按最近的 0.1 码舍入，恰好得到这个最稳健码。')
    if r12>STEP/2:
        lines.append(f'若只知上述有限小数的首次量化误差不超过 0.05，另有绝对值不超过 {exact(r12-STEP/2)} 的固定偏差，两项相加仍在已证实轴半径内。')
    lines+=['', '若写入后仅允许整数个码的扰动，最大保证步数为 '+
            str(count)+'。达到该值的码为 '+', '.join(exact(k*STEP,1) for k in codes if code_radii[k]==count)+'。',
            '', '### 3. 静态偏差先进入最近码量化器，量化后无附加偏差','']
    for a,b in best_runs:
        pre=(a+b)*STEP/2
        radius=(b-a+1)*STEP/2
        assert pre-radius==a*STEP-STEP/2 and pre+radius==b*STEP+STEP/2
        lines.append(f'- 连续最优码 {exact(a*STEP,1)} 至 {exact(b*STEP,1)} 的原像内部为 '+
                     f'({exact(pre-radius,2)}, {exact(pre+radius,2)})。取量化前目标 {exact(pre,2)}，'+
                     f'若 $|\\delta q|<{exact(radius,2)}$，则最近码量化一定给出最优写入值。')
    lines.append('边缘半步的舍入方式未指定，故第三种保证使用严格不等式。')
    return buf.getvalue().encode('ascii'),lines
