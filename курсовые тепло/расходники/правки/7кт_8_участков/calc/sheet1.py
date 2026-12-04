import fitz, math, sys
exec(open('calc/all.py').read().split("if __name__")[0])
SRC='/home/user/meikursovie/курсовые тепло/7кт/Лист1_План_А3_Пономарёв.pdf'
OUT=sys.argv[1] if len(sys.argv)>1 else 'out/Лист1_План_А3_Пономарёв.pdf'
doc=fitz.open(SRC); p=doc[0]
FR='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
FB='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
p.insert_font(fontname='LSR',fontfile=FR); p.insert_font(fontname='LSB',fontfile=FB)
fR=fitz.Font(fontfile=FR); fB=fitz.Font(fontfile=FB)
OR=(0.9098039269447327,0.6274510025978088,0.47843137383461)
X0=433.7; yK6=275.0; yK7=538.6-115/1.7639; yI12=538.6-40/1.7639; xL=X0-30.6; xRr=X0+30.6
R1=fitz.Rect(425.2,300.0,449,537.6); R5=fitz.Rect(420.2,311.3,425.2,322.1); R6=fitz.Rect(420.2,347.6,425.2,413.2); R9=fitz.Rect(421.9,483.2,425.2,506.7); R2=fitz.Rect(449,335,479,414); R3=fitz.Rect(449,477,461,489); R4=fitz.Rect(401,452,424,466.5)
RT=fitz.Rect(553.0,622.4,737,642)            # last table row
RTX=fitz.Rect(554.4,349.9,734.9,385.8)       # rows 7-8 text
RTB=fitz.Rect(554.4,404.6,734.9,621.6)       # branch rows text
# 1) remove texts
for r in [R1,R2,R3,R4,R5,R6,R9,RT,RTX,RTB]: p.add_redact_annot(r,fill=False)
p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE,text=fitz.PDF_REDACT_TEXT_REMOVE)
# 2) whiteout + grid
mm=72/25.4
def patch(r):
    p.draw_rect(r,color=None,fill=(1,1,1),overlay=True)
    for w,step in ((0.15,1),(0.35,5),(0.6,10)):
        k0=math.ceil(r.x0/mm); k1=math.floor((r.x1-0.05)/mm)
        for k in range(k0,k1+1):
            if k%step==0 and (step==1 or k%10!=0 or step==10) and (step!=1 or k%5!=0) and (step!=5 or k%10!=0):
                p.draw_line((k*mm,r.y0),(k*mm,r.y1),color=OR,width=w)
        k0=math.ceil((841.89-r.y1)/mm); k1=math.floor((841.89-r.y0)/mm)
        for k in range(k0,k1+1):
            if k%step==0 and (step!=1 or k%5!=0) and (step!=5 or k%10!=0):
                y=841.89-k*mm; p.draw_line((r.x0,y),(r.x1,y),color=OR,width=w)
for r in [R1,R2,R3,R4,R5,R6,R9,RT]: patch(r)
K=(0,0,0)
# 3) boundary MR3/MR4 and table bottom
p.draw_line((R5.x0,380.7),(R2.x1,380.7),color=K,width=1.0)
p.draw_line((553.9,640.1-18.13),(735.3,640.1-18.13),color=K,width=0.8)
p.draw_line((553.9,621.4),(553.9,622.3),color=K,width=0.8); p.draw_line((735.3,621.4),(735.3,622.3),color=K,width=0.8)
# 4) network
def X(cy,cx=X0):
    p.draw_line((cx-3.2,cy-3.2),(cx+3.2,cy+3.2),color=K,width=0.8); p.draw_line((cx-3.2,cy+3.2),(cx+3.2,cy-3.2),color=K,width=0.8)
def comp(cy,cx=X0): p.draw_rect(fitz.Rect(cx-4,cy-2.35,cx+4,cy+2.35),color=K,fill=(1,1,1),width=0.7)
def valve(ytop,cx=X0):   # two triangles meeting at ytop+4
    m=ytop+4.0
    p.draw_polyline([(cx-2.8,ytop),(cx+2.8,ytop),(cx,m),(cx-2.8,ytop)],color=K,fill=K,width=0.5,closePath=True)
    p.draw_polyline([(cx-2.8,m+4),(cx+2.8,m+4),(cx,m),(cx-2.8,m+4)],color=K,fill=K,width=0.5,closePath=True)
def octa(cx,cy,name):
    r=11.0; pts=[(cx+r*math.cos(math.radians(22.5+45*i)),cy+r*math.sin(math.radians(22.5+45*i))) for i in range(8)]
    p.draw_polyline(pts+[pts[0]],color=K,fill=(1,1,1),width=0.9,closePath=True)
    w=fR.text_length(name,5.5); p.insert_text((cx-w/2,cy+1.9),name,fontname='LSR',fontfile=FR,fontsize=5.5)
def itp(cx,cy): p.draw_circle((cx,cy),11.35,color=K,fill=K,width=1.0)
def txt(x,y,s,size=6.0,font='LSR',color=K,center=True):
    f=fR if font=='LSR' else fB; w=f.text_length(s,size)
    p.insert_text((x-w/2 if center else x,y),s,fontname=font,fontfile=(FR if font=='LSR' else FB),fontsize=size,color=color)
p.draw_line((X0,300),(X0,yK7),color=K,width=1.6)
p.draw_line((X0,yK7),(X0,yI12),color=K,width=1.6)
for k in range(7):
    comp(306.65+21.1*k); X(317.2+21.1*k)
p.draw_line((xL,yK7),(xRr,yK7),color=K,width=1.0)
itp(xL,yK7); itp(xRr,yK7); itp(X0,yI12)
octa(X0,yK7,'к7')
valve(yK7+11+3.1); X(yK7+11+10.1)
RED=(0.69,0,0)
txt(422.65,yK6+(319.0-275.0)+70,'7',7.0,'LSB',RED); txt(422.65,yK7+11+12.5,'8',7.0,'LSB',RED)
txt(xL-17.5,yK7+2.1,'И10'); txt(xRr,yK7-13,'И11'); txt(452.8,yI12-10.2,'И12')
txt(412.65,425.0,'МР-4',8.0,'LSB')
# 5) table
names_m=['ТЭЦ–К1','К1–К2','К2–К3','К3–К4','К4–К5','К5–К6','К6–К7','К7–И12']
for i in (7,8):
    y=251.7+(i-1)*18.13
    for x,s in zip((569.5,620.5,677.2,716.9),(str(i),names_m[i-1],str(L[i-1]),str(Dys[i-1]))): txt(x,y,s,6.5)
for j,b in enumerate(B):
    y=415.0+j*18.13
    for x,s in zip((569.5,620.5,677.2,716.9),(str(9+j),b['nm'],str(b['l']),str(b['Dy']))): txt(x,y,s,6.5)
doc.save(OUT,garbage=3,deflate=True)
print('saved',OUT)
