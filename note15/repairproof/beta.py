"""Separate additional challenge e6=1296323. Use the same interval proof as for alpha."""
import sys,json
sys.dont_write_bytecode=True
from edge import F,prove,L,H,V,here
E6=1296323
K=1164
SPLIT=(F('7412.119860084165'),F('7412.119860084166'))
OUT=(L,7413)
SETTINGS=dict(rat=F(E6,100),critical=K,labels=(6,3),bracket=SPLIT,outer=OUT)
def main():
    evt,x,left=prove(0,**SETTINGS)
    event,y,right=prove(1,**SETTINGS)
    assert evt==event and L<H<7412<SPLIT[0]<SPLIT[1]<7413
    assert next(k for k,t in enumerate(zip(x,y),30) if t[0]!=t[1])==K
    assert left['critical_choice']==6>right['critical_choice']==3
    names={'m1':'m6','m2':'m3','F1':'F6','F2':'F3',
           'choice1':'choice6','choice2':'choice3','alpha48':'beta48'}
    event={names.get(key,key):z for key,z in event.items()}
    data=dict(v6=V,e6=E6,left_q='7411.875643913443',right_q='7413',
              at=event,left_excluding_tie=left,right_including_tie=right)
    line=json.dumps(data,indent=2)
    print(line,flush=True)
    assert left['M']>1777 and right['M']<=1777 and F(right['peak_Dhi'])<=8
    (here/'additional.json').write_text(line+'\n',encoding='utf8')
if __name__=='__main__':main()
