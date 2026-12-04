import sys, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
exec(open('calc/all.py').read().split("if __name__")[0])
plt.rcParams.update({'font.family':'Liberation Sans','font.size':12,'mathtext.fontset':'custom','mathtext.it':'Liberation Sans:italic','mathtext.rm':'Liberation Sans'})
RED='#d1495b'; TEAL='#00798c'; GR='#6a994e'
x=[0]; 
for l in L: x.append(x[-1]+l)
Hp=[125]; Ho=[25]
for r in rows: Hp.append(Hp[-1]-r['dH']); Ho.append(Ho[-1]+r['dH'])
labs=['ТЭЦ','К1','К2','К3','К4','К5','К6','К7','И12']
fig,ax=plt.subplots(figsize=(1718/200,1128/200))
for xi in x: ax.axvline(xi,color='#555',ls=(0,(2,2)),lw=0.5)
ax.grid(True,ls='--',color='#e7e7e7',lw=0.8)
ax.plot([0,0],[125,145],color=RED,lw=2.5)
ax.annotate('',xy=(70,145),xytext=(70,125),arrowprops=dict(arrowstyle='<->',lw=1.1))
ax.text(100,135,'δH$_{\\it т}$ = 20 м',va='center',fontsize=10.5)
ax.plot(x,Hp,color=RED,lw=2,marker='D',ms=5,label='Подающая линия H$_{\\it п}$')
ax.plot(x,Ho,color=TEAL,lw=2,marker='D',ms=5,label='Обратная линия H$_{\\it о}$')
ax.axhline(40,color=GR,ls='--',lw=1.6,label='Статический напор H$_{\\it ст}$ = 40 м')
ax.axhline(30,color='#808080',ls=':',lw=1.6,label='Высота зданий (9 эт.) ≈ 30 м')
for xi,n in zip(x,labs): ax.text(xi-(30 if n=='К7' else 12),1.5,n,rotation=90,ha='right',va='bottom',fontsize=10)
for i in range(8):
    xm=(x[i]+x[i+1])/2; ym=(Hp[i]+Hp[i+1])/2
    ax.text(xm,ym+(10 if i==0 else 3),str(i+1),ha='center',fontsize=10,color=RED)
xe=x[-1]+60
ax.annotate('',xy=(xe,Ho[-1]),xytext=(xe,Hp[-1]),arrowprops=dict(arrowstyle='<->',lw=1.1))
ax.text(xe+20,(Hp[-1]+Ho[-1])/2,'H$_{\\it а}$ = %s м'%f'{Hp[-1]-Ho[-1]:.1f}'.replace('.',','),va='center',fontsize=10.5)
ax.set_xlim(-50,4620); ax.set_ylim(0,153)
for s in ('top','right'): ax.spines[s].set_visible(False)
for s in ('left','bottom'): ax.spines[s].set_color('#555')
ax.set_xlabel('Длина главной магистрали от ТЭЦ, м',fontsize=12); ax.set_ylabel('Напор H, м',fontsize=12)
ax.set_title('Пьезометрический график главной расчётной магистрали',fontsize=14,fontweight='bold',loc='left')
ax.legend(loc='upper center',bbox_to_anchor=(0.5,-0.13),ncol=2,frameon=False,fontsize=10.5)
fig.tight_layout()
fig.savefig('calc/piezo_new.png',dpi=200,facecolor='white')
from PIL import Image; print(Image.open('calc/piezo_new.png').size)
print([round(v,2) for v in Hp],[round(v,2) for v in Ho])
