"""Produce a self-contained scatter plot. Does not interpolate between sites."""
import csv,gzip,sys
from pathlib import Path
from xml.etree import ElementTree as ET
home=Path(__file__).resolve().parent
def data(name):
    tab={}
    with gzip.open(home/(name+'.csv.gz'),'rt') as f:
        for a in csv.DictReader(f):
            e=int(a['ell1000000'])
            if (name=='repair' and a['fail']) or not 1255000<=e<=1257000:continue
            assert int(a['last'])==3999 and e not in tab
            tab[e]=int(a['M_sofar'])
    assert sorted(tab)==list(range(1255000,1257001))
    return tab
def image():
    a,b=data('near'),data('repair')
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="714" viewBox="0 0 1080 714" role="img">',
         '<title>E3 local grid: 50 switching budget failures before the repair, zero after it</title>',
         '<rect width="1080" height="714" fill="#fcfbf8"/>',
         '<g font-family="Arial, sans-serif" fill="#182d40">']
    def text(x,y,st,size=16,weight=400,align='start',color='#182d40'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{color}">{st}</text>')
    text(49,43,'Can a 27-code change repair the missed windows?',30,700)
    text(49,74,'Peak turn-ons in a 2,000-sample window  /  Same 2,001 inductance ratios  /  Reduced feedback model',17)
    def x(e):return 106+(e-1255000)*.457
    for base,m,t,stats in [(118,a,'9300','50 above budget   ·   maximum 1781'),(396,b,'9327','0 above budget   ·   maximum 1777')]:
        def y(z):return base+30+(1785-z)*2.85
        text(106,base,'E3  /  t = '+t,20,700)
        text(1020,base,stats,17,700,'end','#a53621' if m==a else '#05635d')
        for z in [1720,1740,1760,1777]:
            out.append(f'<path d="M106 {y(z)}H1020" stroke="'+('#b13c27' if z==1777 else '#cdced1')+'" stroke-width="1" stroke-dasharray="5,3"/>')
            text(92,y(z)+5,str(z),15,600 if z==1777 else 400,'end','#b13c27' if z==1777 else '#405568')
        for start in range(1255000,1257001,500):
            out.append(f'<path d="M{x(start)} {y(1785)}V{y(1720)}" stroke="#dddfdd"/>')
            text(x(start),base+239,f'{start/1e6:.4f}',15,400,'middle')
        for above in [False,True]:
            pts=[(e,z) for e,z in sorted(m.items()) if (z>1777)==above]
            if not pts:continue
            col='#cb3722' if above else '#06635d'
            path=''.join(f'M{x(e):.2f} {y(z):.2f}h0.1' for e,z in pts)
            out.append(f'<path d="{path}" stroke="{col}" stroke-width="{4.6 if above else 2.5}" stroke-linecap="round" fill="none"/>')
    text(563,670,'Inductance ratio  (actual / nominal)',17,700,'middle')
    text(563,697,'Dots denote tested sites. The dashed red line is the budget. No claim is made between dots.',15,400,'middle')
    out.append('</g></svg>')
    result='\n'.join(out)+'\n'
    ET.fromstring(result)
    return result
if __name__=='__main__':
    s=image().encode('utf8');f=home/'local.svg'
    if '--build' in sys.argv:f.write_bytes(s)
    else:assert s==f.read_bytes()
