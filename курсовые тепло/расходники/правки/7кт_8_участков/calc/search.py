exec(open('calc/new.py').read().split('import sys')[0])
import itertools
auto=[300,250,200,175,175,175,150,150]
for c in itertools.product([150,175,200],[150,175],[150,175],[125,150],[100,125,150]):
    Dys=[300,250,c[0],175,c[1],c[2],c[3],c[4]]
    if c[0]==150: continue
    r=main(L,G,extra,Dys)
    if max(x['w'] for x in r)>1.9: continue
    He=r[-1]['H1']
    if 20<=He<=25:
        ch=sum(a!=b for a,b in zip(Dys,auto))
        print(ch,Dys,round(He,2),round(r[-2]['H1'],2),[round(x['w'],2) for x in r[2:]],[round(x['R']) for x in r[2:]])
