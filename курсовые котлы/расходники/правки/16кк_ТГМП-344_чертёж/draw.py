import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib.backends.backend_pdf import PdfPages
plt.rcParams['font.family']='DejaVu Sans'; plt.rcParams['font.stretch']='condensed'; plt.rcParams['font.style']='italic'
K='k'; LW=2.0
def dimv(ax,x,y1,y2,t,side=-1,fs=9):
    ax.annotate('',xy=(x,y1),xytext=(x,y2),arrowprops=dict(arrowstyle='<|-|>,head_width=0.15,head_length=0.5',lw=0.7,color=K,shrinkA=0,shrinkB=0))
    ax.text(x+side*0.35,(y1+y2)/2,t,rotation=90,ha='right' if side<0 else 'left',va='center',fontsize=fs)
def dimh(ax,y,x1,x2,t,fs=9,dy=0.25):
    ax.annotate('',xy=(x1,y),xytext=(x2,y),arrowprops=dict(arrowstyle='<|-|>,head_width=0.15,head_length=0.5',lw=0.7,color=K,shrinkA=0,shrinkB=0))
    ax.text((x1+x2)/2,y+dy,t,ha='center',va='bottom',fontsize=fs)
def mark(ax,x,y,t,xt):
    ax.plot([xt,x],[y,y],K,lw=0.5)
    ax.plot([xt,xt+0.6],[y,y],K,lw=0.8); ax.plot([xt+0.3,xt+0.3],[y,y+0.45],K,lw=0.8)
    ax.plot([xt+0.12,xt+0.3,xt+0.48],[y+0.25,y,y+0.25],K,lw=0.8)
    ax.text(xt,y+0.55,t,fontsize=9,ha='left',va='bottom')
def frame(fig,title,sheet,sheets=2,scale='1:200'):
    W,H=420,297
    ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis('off')
    ax.add_patch(Rectangle((20,5),W-25,H-10,fill=False,lw=1.4))
    x0=W-5-185; y0=5
    ax.add_patch(Rectangle((x0,y0),185,55,fill=False,lw=1.4))
    for yy in (5,10,15,20,25,30,35,40,45,50): ax.plot([x0,x0+65],[y0+yy,y0+yy],K,lw=0.4 if yy not in (30,35) else 0.9)
    for xx in (7,17,40,55,65): ax.plot([x0+xx,x0+xx],[y0,y0+55],K,lw=0.6)
    ax.plot([x0+65,x0+185],[y0+40,y0+40],K,lw=0.9); ax.plot([x0+65,x0+185],[y0+15,y0+15],K,lw=0.9)
    ax.plot([x0+135,x0+135],[y0,y0+40],K,lw=0.9); ax.plot([x0+135,x0+185],[y0+35,y0+35],K,lw=0.6); ax.plot([x0+135,x0+185],[y0+20,y0+20],K,lw=0.6)
    ax.plot([x0+150,x0+150],[y0+20,y0+40],K,lw=0.6); ax.plot([x0+167,x0+167],[y0+20,y0+40],K,lw=0.6); ax.plot([x0+155,x0+155],[y0+15,y0+20],K,lw=0.6)
    for (t,xx,yy) in [('Изм.',1,31),('Лист',8,31),('№ докум.',18,31),('Подп.',41,31),('Дата',56,31),('Разраб.',1,26),('Пров.',1,21),('Н.контр.',1,11),('Утв.',1,6)]:
        ax.text(x0+xx,y0+yy,t,fontsize=6.5)
    ax.text(x0+125,y0+47,'НИУ МЭИ.130301.62.02.__.______',ha='center',va='center',fontsize=10)
    ax.text(x0+100,y0+27.5,title,ha='center',va='center',fontsize=8.5,linespacing=1.3)
    ax.text(x0+139,y0+36.5,'Лит.',fontsize=6.5); ax.text(x0+152,y0+36.5,'Масса',fontsize=6.5); ax.text(x0+170,y0+36.5,'Масштаб',fontsize=6.5)
    ax.text(x0+176,y0+26,scale,ha='center',fontsize=9)
    ax.text(x0+137,y0+16.3,'Лист %d'%sheet,fontsize=6.5); ax.text(x0+158,y0+16.3,'Листов %d'%sheets,fontsize=6.5)
    ax.text(x0+160,y0+7.5,'ФГБОУ ВО «НИУ «МЭИ»\nгр. ТФ-02-24',ha='center',va='center',fontsize=7.5)
    ax.text(x0+100,y0+7.5,'Курсовая работа по курсу ПЭК',ha='center',va='center',fontsize=7.5)
    return x0
S=1/200*1000   # мм листа на 1 м при 1:200
def furnace(fig):
    ax=fig.add_axes([60/420,22/297,200/420,262/297]); ax.set_aspect('equal'); ax.axis('off')
    ax.set_xlim(-11,14); ax.set_ylim(-1.5,45.5)
    b=8.47; z0=5.0; zt=38.3; zn=30.65
    # под (W-образный)
    ax.plot([0,0],[z0,zt],K,lw=LW)
    ax.plot([0,3.6,4.0,4.235,4.47,4.87,b],[z0,z0,z0-0.55,z0-0.2,z0-0.55,z0,z0],K,lw=LW)
    # задняя стена с аэродинамическим выступом (нос)
    ax.plot([b,b,b-0.0,b-2.6,b+0.6,b+0.6],[z0,zn-3.8,zn-3.8,zn,zn,zn],K,lw=LW) if False else None
    ax.plot([b,b],[z0,zn-4.2],K,lw=LW); ax.plot([b,b-2.4],[zn-4.2,zn],K,lw=LW); ax.plot([b-2.4,b+0.4],[zn,zn],K,lw=LW)
    # потолок и горизонтальный газоход
    ax.plot([0,b+5.2],[zt,zt],K,lw=LW); ax.plot([b+0.4,b+5.2],[zn,zn],K,lw=1.0,ls='--')
    # ширмы
    for i in range(4):
        x=1.2+i*1.55; ax.add_patch(Rectangle((x,zt-6.6),0.9,6.3,fill=False,lw=0.9,hatch='||||'))
    ax.text(3.6,zt-7.5,'ширмовый ПП',ha='center',fontsize=8)
    # горелки
    for z in (8.45,11.70):
        for x in (0,b):
            ax.add_patch(Rectangle((x-0.75 if x==0 else x,z-0.4),0.75,0.8,fill=True,color=K))
        ax.plot([0,b],[z,z],K,lw=0.5,ls='-.')
    ax.text(b/2,10.1,'горелки: 2 яруса\nна фронтовой и задней стенах',ha='center',va='center',fontsize=8)
    # смесительные коллекторы НРЧ/СРЧ/ВРЧ
    for z,t in ((14.8,'НРЧ / СРЧ'),(23.7,'СРЧ / ВРЧ')):
        ax.plot([-0.25,b+0.25],[z,z],K,lw=0.6,ls=(0,(6,3)))
        ax.text(b/2,z+0.35,t,ha='center',fontsize=8)
    ax.text(b/2,19.0,'ТОПКА',ha='center',fontsize=11)
    # отметки
    for z,t in ((0,'0.000'),(5,'5.000'),(8.45,'8.450'),(11.7,'11.700'),(14.8,'14.800'),(23.7,'23.700'),(30.65,'30.650'),(38.3,'38.300'),(44.3,'44.300')):
        mark(ax,0 if z>0 else -2,z,t,-10.5)
    ax.plot([-2,b+5],[0,0],K,lw=0.6)
    ax.plot([-1,b+6],[44.3,44.3],K,lw=1.2)
    # размеры
    dimv(ax,-3.2,z0,8.45,'3450'); dimv(ax,-3.2,8.45,11.7,'3250')
    dimv(ax,-5.6,z0,zt,'hт = 33 300')
    dimv(ax,b+2.0,z0,zn,'26 100',side=1) if False else None
    dimv(ax,b+1.8,zn,zt,'7 650',side=1); dimv(ax,b+1.8,z0,zn,'25 650',side=1)
    dimh(ax,2.5,0,b,'bт = 8 470')
    ax.text(b/2,-1.2,'Эскиз топочной камеры (продольный разрез)',ha='center',fontsize=10)
def section(fig):
    ax=fig.add_axes([270/420,70/297,130/420,214/297]); ax.set_aspect('equal'); ax.axis('off')
    a=16.32; ax.set_xlim(-3,a+3); ax.set_ylim(1.5,41)
    ax.plot([0,0,a,a],[38.3,5,5,38.3],K,lw=LW); ax.plot([0,a],[38.3,38.3],K,lw=LW)
    for z in (8.45,11.7):
        for x in (a/6,a/2,5*a/6): ax.add_patch(Circle((x,z),0.55,fill=False,lw=1.0)); ax.plot([x-0.8,x+0.8],[z,z],K,lw=0.4); ax.plot([x,x],[z-0.8,z+0.8],K,lw=0.4)
    for z in (14.8,23.7): ax.plot([0,a],[z,z],K,lw=0.6,ls=(0,(6,3)))
    dimh(ax,3.2,0,a,'aт = 16 320')
    ax.text(a/2,1.8,'Сечение А–А',ha='center',fontsize=10)
    ax.text(a/2,20,'фронтовая стена\n(вид из топки)',ha='center',fontsize=8)
def scheme(fig):
    ax=fig.add_axes([25/420,75/297,260/420,212/297]); ax.set_aspect('equal'); ax.axis('off')
    ax.set_xlim(-8,38); ax.set_ylim(-3,46)
    b=8.47; xs=b+4.2; ws=13.9
    ax.plot([0,0,b,b],[38.3,5,5,26.45],K,lw=LW); ax.plot([b,b-2.4,b+0.4],[26.45,30.65,30.65],K,lw=LW)
    ax.plot([0,xs+ws],[38.3,38.3],K,lw=LW); ax.plot([b+0.4,xs],[30.65,30.65],K,lw=LW)
    ax.plot([xs,xs],[30.65,12.0],K,lw=LW); ax.plot([xs+ws,xs+ws],[38.3,12.0],K,lw=LW)
    def blk(x,y,w,h,t,fs=8): ax.add_patch(Rectangle((x,y),w,h,fill=False,lw=1.0,hatch='////')); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,bbox=dict(fc='white',ec='none',pad=1))
    blk(1.0,31.8,6.2,6.0,'1 – ШПП')
    blk(b+0.8,31.6,xs-b-1.2+ws-0.6,6.0,'2 – КПП ВД (выходная)')
    blk(xs+0.6,24.0,ws-1.2,4.2,'3 – КПП НД II')
    blk(xs+0.6,19.0,ws-1.2,4.0,'4 – КПП НД I')
    blk(xs+0.6,13.2,ws-1.2,4.4,'5 – ВЭ')
    ax.plot([xs,xs+3,xs+ws-3,xs+ws],[12,9.5,9.5,12],K,lw=1.2)
    ax.add_patch(Rectangle((xs+ws+3,2),6,9,fill=False,lw=1.2)); ax.text(xs+ws+6,6.5,'6 – РВП',ha='center',fontsize=8)
    ax.annotate('',xy=(xs+ws+3,8),xytext=(xs+ws-1,10),arrowprops=dict(arrowstyle='-|>',lw=1))
    ax.text(b/2,18,'ТОПКА\n(НРЧ, СРЧ, ВРЧ)',ha='center',fontsize=10)
    for z in (8.45,11.7):
        for x in (0,b): ax.add_patch(Rectangle((x-0.75 if x==0 else x,z-0.4),0.75,0.8,color=K))
    for x0,y0,x1,y1 in ((b/2,24,b/2,29),(xs+ws/2,30.5,xs+ws/2,29),(xs+ws/2,23.5,xs+ws/2,23.2)):
        ax.annotate('',xy=(x1,y1),xytext=(x0,y0),arrowprops=dict(arrowstyle='-|>',lw=1.5,color='0.35'))
    for z,t in ((0,'0.000'),(5,'5.000'),(30.65,'30.650'),(38.3,'38.300'),(44.3,'44.300')): mark(ax,0 if z else -1,z,t,-7.5)
    ax.plot([-1,xs+ws+10],[0,0],K,lw=0.6); ax.plot([-1,xs+ws+1],[44.3,44.3],K,lw=1.2)
    dimh(ax,-1.8,0,b,'8 470'); dimh(ax,-1.8,b,xs,'4 200'); dimh(ax,-1.8,xs,xs+ws,'13 900')
    ax.text(13,43,'Схема котла ТГМП-344 (компоновка поверхностей нагрева)',ha='center',fontsize=11)
    ax.text(xs+ws+2.0,30,'1 – ширмовый пароперегреватель\n2 – конвективный ПП высокого давления\n3, 4 – промежуточный ПП (НД)\n5 – водяной экономайзер\n6 – регенеративный воздухоподогреватель\n— газы',fontsize=7.5,va='top')
with PdfPages('ТГМП-344_эскиз_топки_и_схема.pdf') as pdf:
    fig=plt.figure(figsize=(420/25.4,297/25.4)); frame(fig,'Эскиз топочной камеры\nкотла ТГМП-344',1); furnace(fig); section(fig); pdf.savefig(fig); fig.savefig('лист1.png',dpi=110); plt.close(fig)
    fig=plt.figure(figsize=(420/25.4,297/25.4)); frame(fig,'Схема котла ТГМП-344\n(компоновка)',2,scale='б/м'); scheme(fig); pdf.savefig(fig); fig.savefig('лист2.png',dpi=110); plt.close(fig)
print('ok')
