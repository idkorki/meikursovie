import math
rho,g,nu=980.5,9.81,0.466e-6
Goc,Ggc,Ggmax,Goc_=3.336,1.826,4.565,21.859
din={100:0.100,125:0.125,150:0.150,175:0.184,200:0.207,250:0.259,300:0.309,350:0.359,400:0.408}
def step(Dy):
    pts=[(100,35),(300,50),(1000,80)]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        if Dy<=c: return b+(Dy-a)/(c-a)*(d-b)
def ncomp(l,Dy): return math.ceil(l/step(Dy)-1e-9)
def main(L,G,extra,Dys=None,Hend=20):
    H=100.0; rows=[]
    for i,(l,Gr) in enumerate(zip(L,G)):
        SL=sum(L[i:]); Rl=rho*g*(H-Hend)/(2*SL*1.1)
        dpre=117e-3*Gr**0.38/Rl**0.19
        Dy=Dys[i] if Dys else min(k for k,v in din.items() if v>=dpre and k>=150)
        d=din[Dy]; w=4*Gr/(rho*math.pi*d*d); Re=w*d/nu
        R=13.62e-6*Gr**2/d**5.25; n=ncomp(l,Dy)
        xi=n*(0.2 if Dy>=300 else 2.5)+extra[i]; le=60.7*d**1.25*xi
        dp=R*(l+le); dH=dp/(rho*g); H2=H-2*dH
        rows.append(dict(l=l,G=Gr,H0=H,Rl=Rl,dpre=dpre,d=d,Dy=Dy,w=w,Re=Re,R=R,n=n,xi=xi,le=le,dp=dp,dH=dH,H1=H2))
        H=H2
    return rows
def show(rows):
    for r in rows: print(' '.join(f'{k}={v:.2f}' if isinstance(v,float) else f'{k}={v}' for k,v in r.items()))
def branch(l,Dy,Gb,Hk):
    d=din[Dy]; n=ncomp(l,Dy); xi=n*(0.2 if Dy>=300 else 2.5)+2.5
    le=60.7*d**1.25*xi; R=13.62e-6*Gb*Gb/d**5.25; w=4*Gb/(rho*math.pi*d*d)
    dH=R*(l+le)/(rho*g); return dict(d=d,w=w,R=R,dH=dH,Hu=Hk-2*dH,n=n,xi=xi)
