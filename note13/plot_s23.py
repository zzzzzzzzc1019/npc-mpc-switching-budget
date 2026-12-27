"""Build the two-scale plot from S23 derived turn-ons. Python standard library."""
from pathlib import Path
from s23 import windows,csv,gzip
base=Path(__file__).resolve().parent
with gzip.open(base/'s23.csv.gz','rt') as file:
    w=windows([int(r['m']) for r in csv.DictReader(file)])
assert len(w)==2001 and sum(t>1777 for t in w)==8
ink='#133653';teal='#006c73';red='#bd3f20';soft='#48657c';grid='#d7e3e8'
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 730" width="1120" height="730" role="img" aria-labelledby="heading desc">',
     '<title id="heading">D2 S23 switching counts for all 2001 windows</title>',
     '<desc id="desc">The first and last aligned periods have 1765 and 1766 turn-ons. Eight overlapping windows exceed the limit of 1777 by one.</desc>',
     '<rect width="1120" height="730" fill="white"/>',
     '<g font-family="Arial, Helvetica, sans-serif">']
def text(x,y,s,size=17,fill=ink,weight=400,pos='start'):
    svg.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{weight}" text-anchor="{pos}" fill="{fill}">{s}</text>')
def line(x1,y1,x2,y2,c,width=1,pattern=''):
    extra=' stroke-dasharray="7 5"' if pattern else ''
    svg.append(f'<line x1="{x1}" y1="{y1:.1f}" x2="{x2}" y2="{y2:.1f}" stroke="{c}" stroke-width="{width}"{extra}/>')
def dot(x,y,c,r):
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/>')
text(45,40,'D2   /   S23      •      P03      •      L / Lnom = 1.292',15,teal,700)
text(45,82,'Eight sliding windows exceed the turn-on limit by one',32,ink,700)
text(45,116,'12 gates combined     /     2,000 samples per window     /     10 µs per sample',18,soft)
def panel(lo,hi,top,bot,m,M,yticks,xticks,zoom=False):
    x=lambda v:104+950*(v-lo)/(hi-lo)
    y=lambda v:bot-(bot-top)*(v-m)/(M-m)
    if not zoom:svg.append(f'<rect x="{x(770)}" y="{top}" width="{x(811)-x(770)}" height="{bot-top}" fill="#fce8de"/>')
    for j in yticks:
        line(104,y(j),1054,y(j),grid)
        text(90,y(j)+6,str(j),16,soft,400,'end')
    for j in xticks:
        text(x(j),bot+25,str(j),16,soft,400,'middle')
    line(104,y(1777),1054,y(1777),red,1.6,'dash')
    if not zoom:text(1054,y(1777)-8,'limit 1,777',16,red,700,'end')
    line(104,bot,1054,bot,soft)
    points=' '.join(f'{x(j):.2f},{y(w[j]):.2f}' for j in range(lo,hi+1))
    svg.append(f'<polyline fill="none" points="{points}" stroke="{teal}" stroke-width="{2 if zoom else 1.2}" stroke-linejoin="round"/>')
    for j in range(lo,hi+1):
        if w[j]>1777:
            dot(x(j),y(w[j]),red,5.5 if zoom else 3.6)
            if zoom:text(x(j),y(w[j])-16,str(j),13,red,700,'middle')
        elif zoom:dot(x(j),y(w[j]),teal,3.6)
    if not zoom:
        for i in (lo,hi):dot(x(i),y(w[i]),ink,5)
        text(1054,160,'Aligned counts     1,765  /  1,766',16,teal,600,'end')
text(45,160,'A    Turn-ons in each complete window',20,ink,700)
panel(0,2000,174,383,1752,1780,[1755,1760,1765,1770,1775],[0,250,500,750,1000,1250,1500,1750,2000])
text(45,464,'B    Window starts 770 to 811',20,ink,700)
text(1054,464,'Red labels identify all eight violations',16,red,600,'end')
panel(770,811,484,641,1774,1779,[1774,1775,1776,1777,1778],list(range(770,811,5)),True)
text(579,707,'Window start  s  (zero-based decision index)',18,ink,600,'middle')
svg.append('</g></svg>')
(base/'s23.svg').write_text('\n'.join(svg)+'\n',encoding='utf-8')
