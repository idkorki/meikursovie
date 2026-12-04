import sys; sys.path.insert(0,'/home/user/meikursovie/инструменты')
from pravki import formula_png, num
from PIL import Image
mode=sys.argv[1]
exec(open('calc/all.py').read().split("if __name__")[0])
from importlib import util
exec(open('calc/loss.py').read().split("if __name__")[0])
c=lambda v,n=2: num(v,n)
Gp=r"(G_{\mathrm{ос}}^{'}+G_{\mathrm{гс}})"
a=r"(3{,}336+1{,}826)"
E={}
if mode=='old':
    G=[89.28,78.96,51.94,41.61,36.45,31.29,20.96,15.80]
    E[60]=r"G_{\mathrm{р}8}=2(G_{\mathrm{ос}}^{'}+G_{\mathrm{гс}}^{\mathrm{max}})=2\cdot(3{,}336+4{,}565)=15{,}80\ \mathrm{кг/с}"
    E[61]=r"G_{\mathrm{р}7}=G_{\mathrm{р}8}+"+Gp+r"=15{,}80+"+a+r"=20{,}96\ \mathrm{кг/с}"
    E[66]=r"G_{\mathrm{р}2}=G_{\mathrm{р}3}+"+Gp+r"+G_{\mathrm{оц}}=51{,}94+"+a+r"+21{,}859=78{,}96\ \mathrm{кг/с}"
    E[73]=r"R_{\mathrm{л}1}=\frac{980{,}5\cdot 9{,}81\cdot(100-20)}{2\cdot 4\ 061\cdot 1{,}1}=86{,}1\ \mathrm{Па/м}"
    E[74]=r"d_1=117\cdot 10^{-3}\frac{89{,}28^{0{,}38}}{86{,}1^{0{,}19}}=0{,}277\ \mathrm{м}\ \Rightarrow\ d_1^{'}=0{,}309\ \mathrm{м}\ (D_{\mathrm{у}}300)"
    E[83]=r"Q_{\mathrm{тп}}=(1+\beta)\sum q_{\mathrm{н}i}l_i=1{,}15\cdot 481{,}90=554{,}2\ \mathrm{кВт}"
else:
    Gs=[r['G'] for r in rows]
    E[60]=r"G_{\mathrm{р}8}=G_{\mathrm{ос}}^{'}+G_{\mathrm{гс}}^{\mathrm{max}}=3{,}336+4{,}565=%s\ \mathrm{кг/с}"%c(Gs[7])
    E[61]=r"G_{\mathrm{р}7}=G_{\mathrm{р}8}+2"+Gp+r"=%s+2\cdot"%c(Gs[7])+a+r"=%s\ \mathrm{кг/с}"%c(Gs[6])
    E[62]=r"G_{\mathrm{р}6}=G_{\mathrm{р}7}+2"+Gp+r"=%s+2\cdot"%c(Gs[6])+a+r"=%s\ \mathrm{кг/с}"%c(Gs[5])
    E[63]=r"G_{\mathrm{р}5}=G_{\mathrm{р}6}+"+Gp+r"=%s+"%c(Gs[5])+a+r"=%s\ \mathrm{кг/с}"%c(Gs[4])
    E[64]=r"G_{\mathrm{р}4}=G_{\mathrm{р}5}+"+Gp+r"=%s+"%c(Gs[4])+a+r"=%s\ \mathrm{кг/с}"%c(Gs[3])
    E[65]=r"G_{\mathrm{р}3}=G_{\mathrm{р}4}+2"+Gp+r"=%s+2\cdot"%c(Gs[3])+a+r"=%s\ \mathrm{кг/с}"%c(Gs[2])
    E[66]=r"G_{\mathrm{р}2}=G_{\mathrm{р}3}+"+Gp+r"+G_{\mathrm{оц}}=%s+"%c(Gs[2])+a+r"+21{,}859=%s\ \mathrm{кг/с}"%c(Gs[1])
    E[67]=r"G_{\mathrm{р}1}=G_{\mathrm{р}2}+2"+Gp+r"=%s+2\cdot"%c(Gs[1])+a+r"=%s\ \mathrm{кг/с}"%c(Gs[0])
    r1=rows[0]
    E[73]=r"R_{\mathrm{л}1}=\frac{980{,}5\cdot 9{,}81\cdot(100-20)}{2\cdot %s\cdot 1{,}1}=%s\ \mathrm{Па/м}"%(num(sum(L),0),c(r1['Rl'],1))
    E[74]=r"d_1=117\cdot 10^{-3}\frac{%s^{0{,}38}}{%s^{0{,}19}}=%s\ \mathrm{м}\ \Rightarrow\ d_1^{'}=0{,}309\ \mathrm{м}\ (D_{\mathrm{у}}300)"%(c(Gs[0]),c(r1['Rl'],1),c(r1['dpre'],3))
    E[75]=r"w_1=\frac{4\cdot %s}{980{,}5\cdot\pi\cdot 0{,}309^2}=%s\ \mathrm{м/с};\quad \mathrm{Re}=\frac{%s\cdot 0{,}309}{0{,}466\cdot 10^{-6}}=%s>\mathrm{Re}_{\mathrm{пр}}=351\ 024"%(c(Gs[0]),c(r1['w']),c(r1['w']),num(r1['Re'],0))
    E[76]=r"R_{\mathrm{л}1}^{'}=13{,}62\cdot 10^{-6}\frac{%s^2}{0{,}309^{5{,}25}}=%s\ \mathrm{Па/м}"%(c(Gs[0]),c(r1['R'],1))
    E[77]=r"l_{\mathrm{э}1}=60{,}7\cdot 0{,}309^{1{,}25}\cdot 17{,}94=250{,}9\ \mathrm{м};\quad \delta p_1=%s(3\ 077+250{,}9)=%s\ \mathrm{Па}"%(c(r1['R'],1),num(r1['dp'],0))
    E[78]=r"\delta H_1=\frac{%s}{980{,}5\cdot 9{,}81}=%s\ \mathrm{м};\quad H_1=100-2\cdot %s=%s\ \mathrm{м}"%(num(r1['dp'],0),c(r1['dH']),c(r1['dH']),c(r1['H1']))
    r=loss(S,V)
    E[83]=r"Q_{\mathrm{тп}}=(1+\beta)\sum q_{\mathrm{н}i}l_i=1{,}15\cdot %s=%s\ \mathrm{кВт}"%(c(S),c(r['Q'],1))
    E[84]=r"Q_{\mathrm{тп}}^{\mathrm{год}}=Q_{\mathrm{тп}}Z=%s\cdot 8\ 424=%s\ \mathrm{МВт}\cdot\mathrm{ч}"%(c(r['Q']/1000,4),num(r['Qg'],0))
    E[85]=r"V_{\mathrm{п}}=0{,}0025\sum 2\frac{\pi d_i^2}{4}l_i=0{,}0025\cdot %s=%s\ \mathrm{м}^3/\mathrm{ч}"%(c(V,1),c(r['Vp'],3))
    E[87]=r"Q_{\mathrm{ут}}=V_{\mathrm{п}}\rho c\frac{\tau_{\mathrm{п}}-t_{\mathrm{х}}}{3600}=%s\cdot 980{,}5\cdot 4{,}19\cdot\frac{64{,}03-8{,}59}{3600}=%s\ \mathrm{кВт}"%(c(r['Vp'],3),c(r['Qu'],1))
    E[88]=r"Q_{\mathrm{ут}}^{\mathrm{год}}=Q_{\mathrm{ут}}Z=%s\cdot 8\ 424=%s\ \mathrm{МВт}\cdot\mathrm{ч}"%(c(r['Qu']/1000,4),num(r['Qug'],0))
    E[89]=r"Q_{\mathrm{пот}}^{\mathrm{год}}=%s+%s=%s\ \mathrm{МВт}\cdot\mathrm{ч};\quad Q_{\mathrm{ТЭЦ}}^{\mathrm{год}}=56\ 208+%s=%s\ \mathrm{МВт}\cdot\mathrm{ч}"%(num(r['Qg'],0),num(r['Qug'],0),num(r['P'],0),num(r['P'],0),num(r['T'],0))
    E[90]=r"\bar{q}_{\mathrm{пот}}=\frac{Q_{\mathrm{пот}}^{\mathrm{год}}}{Q_{\mathrm{ТЭЦ}}^{\mathrm{год}}}=%s;\qquad \bar{q}_{\mathrm{тп}}=\frac{Q_{\mathrm{тп}}^{\mathrm{год}}}{Q_{\mathrm{п}}^{\mathrm{год}}}=%s"%(c(r['qp'],4),c(r['Qg']/56208,4))
    qp=c(round(r['qp'],4),4); Bt=7621.1928/(1-round(r['qp'],4)); Bk=44*1926*3600/1e6/(1-round(r['qp'],4))
    E[91]=r"B_{\mathrm{т}}=\frac{b_{\mathrm{т}}Q_{\mathrm{тм}}^{\mathrm{год}}\cdot 10^6\cdot 3600}{10^{12}(1-\bar{q}_{\mathrm{пот}})}=\frac{39\cdot 54\ 282\cdot 3600}{10^6(1-%s)}=%s\ \mathrm{т\ у.т./год}"%(qp,num(Bt,0))
    E[92]=r"B_{\mathrm{к}}=\frac{b_{\mathrm{к}}Q_{\mathrm{пик}}^{\mathrm{год}}\cdot 3600}{10^6(1-\bar{q}_{\mathrm{пот}})}=\frac{44\cdot 1\ 926\cdot 3600}{10^6(1-%s)}=%s\ \mathrm{т\ у.т./год}"%(qp,num(Bk,0))
    E[93]=r"B=B_{\mathrm{т}}+B_{\mathrm{к}}=%s\ \mathrm{т\ у.т./год}"%num(round(Bt)+round(Bk),0)
    print('Bt',Bt,'Bk',Bk)
import os; os.makedirs('eq',exist_ok=True)
for k,t in E.items():
    out=f'eq/{mode}{k}.png'; formula_png(t,out)
    print(k,Image.open(out).size,Image.open(f'd/word/media/image{k}.png').size)
