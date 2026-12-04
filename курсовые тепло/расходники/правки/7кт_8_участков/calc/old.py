exec(open('calc/hyd.py').read())
L=[3077,165,223,150,74,149,149,74]; G=[89.28,78.96,51.94,41.61,36.45,31.29,20.96,15.80]
xi=[17.94,11.50,16.50,12.77,6.50,11.50,12.77,7.00]
Dys=[300,250,200,175,175,175,150,150]
n=[ncomp(l,D) for l,D in zip(L,Dys)]; print(n)
extra=[x-k*(0.2 if D>=300 else 2.5) for x,k,D in zip(xi,n,Dys)]; print([round(e,2) for e in extra])
show(main(L,G,extra,Dys))
for l,D in [(54,125),(186,175),(165,125)]: print(branch(l,D,7.90 if D==125 else 32.13,23.02))
