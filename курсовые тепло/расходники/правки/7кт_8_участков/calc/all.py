exec(open('calc/new.py').read().split('import sys')[0])
Dys=[300,250,200,175,175,175,150,100]
rows=main(L,G,extra,Dys)
Hk=[100]+[r['H1'] for r in rows]   # Hk[i]= head at end of section i (camera Ki), Hk[8]=И12
Gb=Go+Gm; Gctp=32.13
brs=[('К1–И1',1,54,125),('К1–И2',1,54,125),('К2–ЦТП',2,186,175),('К2–И3',2,54,125),('К3–И4',3,54,125),('К3–И5',3,54,125),
     ('К4–И6',4,54,125),('К5–И7',5,54,125),('К6–И8',6,54,125),('К6–И9',6,54,125),('К7–И10',7,54,125),('К7–И11',7,54,125)]
B=[]
for nm,k,l,D in brs:
    b=branch(l,D,Gctp if 'ЦТП' in nm else Gb,Hk[k]); b.update(nm=nm,k=k,l=l,Dy=D,G=Gctp if 'ЦТП' in nm else Gb,Hk=Hk[k]); B.append(b)
names=['ТЭЦ–К1','К1–К2','К2–К3','К3–К4','К4–К5','К5–К6','К6–К7','К7–И12']
q={100:(49,58),125:(56,66),150:(63,73),175:(70,83),200:(77,93),250:(92,106),300:(105,121)}
kq=(57.83-52.5)/12.5
def qrow(l,D):
    qn=q[D][0]+(q[D][1]-q[D][0])*kq; d=din[D]; return qn, qn*l/1000, 2*math.pi*d*d/4*l
T8=[(n,D,l)+qrow(l,D) for n,D,l in zip(names,Dys,L)]+[(b['nm'],b['Dy'],b['l'])+qrow(b['l'],b['Dy']) for b in B]
S=sum(t[4] for t in T8); V=sum(t[5] for t in T8); SL=sum(t[2] for t in T8)
if __name__=='__main__':
    show(rows); print('Hk',[round(h,2) for h in Hk])
    for b in B: print(b['nm'],round(b['w'],2),round(b['R'],1),round(b['dH'],2),round(b['Hk'],2),round(b['Hu'],2))
    for t in T8: print(t[0],t[1],t[2],round(t[3],1),round(t[4],2),round(t[5],2))
    print('S',S,'V',V,'SL',SL)
