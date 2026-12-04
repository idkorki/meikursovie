def loss(S,V):
    r={}
    r['S']=S; r['Q']=1.15*S; r['Qg']=r['Q']/1000*8424
    r['V']=V; r['Vp']=0.0025*V
    r['Qu']=r['Vp']*980.5*4.19*(64.03-8.59)/3600; r['Qug']=r['Qu']/1000*8424
    r['P']=round(r['Qg'])+round(r['Qug']); r['T']=56208+r['P']
    r['qp']=r['P']/r['T']; r['qt']=round(r['Qg'])/56208
    r['Bt']=39*54282*3600/1e6/(1-round(r['qp'],4))/1000*1000/1000
    r['Bk']=44*1926*3600/1e6/(1-round(r['qp'],4))/1000
    return r
if __name__=='__main__':
    for S,V in [(481.90,550.1),(484.4655888,551.7429684813333)]:
        r=loss(S,V); print({k:round(v,4) for k,v in r.items()})
