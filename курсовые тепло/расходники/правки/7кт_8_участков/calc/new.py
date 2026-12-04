exec(open('calc/hyd.py').read())
Go=8387/12/(4.19*50); Gg=2458.1/12/(4.19*26.77); Gm=2.5*Gg; Gz=21.859
a=Go+Gg
G8=Go+Gm; G7=G8+2*a; G6=G7+2*a; G5=G6+a; G4=G5+a; G3=G4+2*a; G2=G3+a+Gz; G1=G2+2*a
G=[G1,G2,G3,G4,G5,G6,G7,G8]
# old check
Gold=[2*(Go+Gm)+k for k in []]
L=[3077,165,223,150,74,149,350,75]
extra=[5.54,1.5,1.5,2.77,1.5,1.5,2.77,2.0]
import sys
Dys=eval(sys.argv[1]) if len(sys.argv)>1 else None
rows=main(L,G,extra,Dys); show(rows)
print('Hend',rows[-1]['H1'])
Hk=[r['H1'] for r in rows]
cams={1:Hk[0],2:Hk[1],3:Hk[2],4:Hk[3],5:Hk[4],6:Hk[5],7:Hk[6]}
Gb=Go+Gm
for nm,k,l in [('К1–И1',1,54),('К1–И2',1,54),('К2–И3',2,54),('К7–И10',7,54),('К7–И11',7,54)]:
    b=branch(l,125,Gb,cams[k]); print(nm,round(b['dH'],2),round(b['Hu'],2))
b=branch(186,175,Gz+0.0,Hk[1]); print('ЦТП G?',b)
