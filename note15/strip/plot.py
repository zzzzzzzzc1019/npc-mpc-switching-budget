"""Write the weight-plane SVG, independently of GUI or plotting libraries."""
from html import escape
from pathlib import Path
from fractions import Fraction as F
import contextlib,io
import active,partition
def chart(U,L,guard):
    def value(line,v):
        x=(F(1050000)+F(str(v)))/10**6
        a,b=active.val(line,x)
        return float((a+b)/2-7392)
    def zero(line):
        a,b=active.atq(line,F(7392))
        return float(10**6*((a+b)/2-F('1.05')))
    a,b=zero(U),zero(L)
    c=float(10**6*((guard[0]+guard[1])/2-F('1.05')))
    assert -101<a<-100<b<-29<c<0
    u,l=value(U,0),value(L,0)
    uc,lc=value(U,c),value(L,c)
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 670" width="1060" height="670" role="img" aria-labelledby="title desc">',
         '<title id="title">D2 reduced NPC model. Exact local worst-case loss partition.</title>',
         '<desc id="desc">Two oblique decision boundaries and a vertical tie at v=1.049981911948 divide the rectangle into four levels. There are 71 writable optimal pairs at q=7392.</desc>',
         '<rect width="1060" height="670" fill="#ffffff"/>',
         '<g font-family="Arial, Helvetica, sans-serif" fill="#142839">']
    def txt(x,y,t,size=16,weight=400,col='#142839',anchor='start'):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}">{escape(t)}</text>')
    def X(v):return 84+(v+101)*6.20
    def Y(q):return 492-q*560
    def poly(ps,col):
        xy=' '.join(f'{X(x):.3f},{Y(y):.3f}' for x,y in ps)
        out.append(f'<polygon points="{xy}" fill="{col}"/>')
    def line(x1,y1,x2,y2,col='#142839',w=1,d=''):
        out.append(f'<path d="M{x1:.3f} {y1:.3f} L{x2:.3f} {y2:.3f}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{d or "none"}" fill="none"/>')
    txt(42,43,'Which weight pairs minimize the worst-case current error?',26,700)
    txt(42,72,'Fixed initial state   /   6,001 inductance ratios   /   2,001 switching windows per run',16,400,'#4d667b')
    cols=['#bce8db','#e9d2f8','#fae4c0','#f3c8c3']
    poly([(-101,0),(a,0),(0,u),(0,.705),(-101,.705)],cols[2])
    poly([(b,0),(0,0),(0,l)],cols[3])
    poly([(a,0),(b,0),(c,lc),(c,uc)],cols[0])
    poly([(c,lc),(0,l),(0,u),(c,uc)],cols[1])
    for t in range(-100,1,20):
        line(X(t),Y(0),X(t),Y(.705),'#ffffff',.7)
        txt(X(t),515,str(t),15,400,'#455669','middle')
    for j in range(0,8):
        y=Y(j/10)
        line(X(-101),y,X(0),y,'#fff',.7)
        txt(74,y+5,f'{j/10:.1f}',15,400,'#455669','end')
    for x,y,r,s in [(-101,0,0,0),(0,0,0,.705),(0,.705,-101,.705),(-101,.705,-101,0)]:
        line(X(x),Y(y),X(r),Y(s),'#586a74')
    for x,y,r,s in [(a,0,0,u),(b,0,0,l)]:
        line(X(x),Y(y),X(r),Y(s),'#125054',2.5)
    line(X(c),Y(lc),X(c),Y(uc),'#65378c',2.1,'5 4')
    txt(38,301,'q',19,700,'#142839','middle')
    txt(37,324,'−7392',13,400,'#142839','middle')
    txt(397,548,'Midpoint code offset   10⁶ v − 1,050,000',17,700,'#142839','middle')
    for x,y,t in [(-72,.47,'A'),(-45,.19,'C'),(-9,.33,'D'),(-9,.035,'B′')]:
        txt(X(x),Y(y),t,23,700,'#203542','middle')
    txt(742,120,'Worst MSE  (A²)',19,700)
    for j,t in enumerate(['C     5.120208   minimum','D     5.121439','A     5.143273','B′    5.189054']):
        y=157+38*j
        out.append(f'<rect x="742" y="{y-15}" width="19" height="19" rx="2" fill="{cols[j]}"/>')
        txt(770,y,t,17)
    line(742,301,1019,301,'#dae2e7')
    txt(742,334,'Boundary plants',18,700)
    for j,t in enumerate(['Upper   0.7013   ·   k = 1347','Lower   0.7041   ·   k = 2427','Vertical 0.7002   ·   k = 3221','Floor     0.7052   ·   all pairs']):
        txt(742,365+30*j,t,16,400,'#314e5a')
    txt(742,496,'The tie on the vertical edge',15)
    txt(742,517,'belongs to D. See the proof.',15)
    line(X(-100),Y(0),X(-30),Y(0),'#008065',6)
    for x in (-100,-30):
        out.append(f'<circle cx="{X(x):.2f}" cy="{Y(0)}" r="5.2" fill="#008065"/>')
    out.append('<rect x="40" y="575" width="980" height="74" rx="9" fill="#edf4f6"/>')
    txt(59,604,'Integer q = 7392    •    71 minimizing codes from 1,049,900 through 1,049,970',18,700)
    txt(59,631,'All these pairs exceed the switching budget at an added inductance ratio of 1.29567.',16,400,'#9a392d')
    return '\n'.join(out+['</g>','</svg>',''])
if __name__=='__main__':
    with contextlib.redirect_stdout(io.StringIO()):
        U,L=active.run()
        guard=partition.run()
    Path(__file__).with_name('plane.svg').write_text(chart(U,L,guard),encoding='utf8')
