from PIL import Image, ImageDraw, ImageFont, ImageChops
src=Image.open('d/word/media/image5.png').convert('RGB'); im=src.copy(); dr=ImageDraw.Draw(im)
W=(255,255,255)
def crop(x0,y0,x1,y1): return src.crop((x0,y0,x1,y1))
def P(t,xy):
    box=(xy[0],xy[1],xy[0]+t.width,xy[1]+t.height)
    im.paste(ImageChops.darker(im.crop(box),t),xy)
VX=1166
# templates
head=crop(1140,411,1193,461)          # valve + fixed support (below camera)
comp=crop(1140,462,1193,484)          # compensator
supp=crop(1140,486,1193,522)          # fixed support
cam7=crop(1128,596,1205,668)          # octagon "к7", centre (1166,632)
lab7=crop(1118,488,1146,516); lab8=crop(1118,680,1146,708)
band=crop(1290,692,1291,701)          # MR boundary profile (1 px wide)
mr4=crop(1068,918,1146,954)           # "МР-4"
# whiteouts
for r in [(1108,463,1206,1172),(1206,555,1312,672),(1206,686,1312,800),(1128,988,1272,1088),(1066,916,1148,956)]:
    dr.rectangle(r,fill=W)
yK7=978; yI12=1107
# main pipe 7px
dr.rectangle((VX-3,463,VX+3,yK7),fill=(0,0,0))
dr.rectangle((VX-3,yK7,VX+3,yI12-30),fill=(0,0,0))
y=462
for k in range(7):
    im.paste(comp,(1140,y)); im.paste(supp,(1140,y+24)); y+=64
P(cam7,(1128,yK7-36))
im.paste(head,(1140,yK7+34))
P(lab7,(1118,640))
fb=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',28)
dr.text((1132,1058),'8',font=fb,fill=(176,0,0),anchor='mm')
P(mr4,(1068,790))
# ITPs: thin connections 3 px, circles r=35
R=35
def itp(cx,cy,name,lx,ly):
    dr.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(0,0,0))
    f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',25)
    dr.text((lx,ly),name,font=f,fill=(0,0,0),anchor='mm')
dr.rectangle((VX-110,yK7-1,VX-30,yK7+1),fill=(0,0,0))
dr.rectangle((VX+30,yK7-1,VX+93,yK7+1),fill=(0,0,0))
itp(VX-93,yK7,'И10',VX-93-72,yK7)
itp(VX+93,yK7,'И11',VX+93,yK7-56)
itp(VX,yI12,'И12',VX+61,yI12-37)
for x in range(1061,1323):
    if not 1162<=x<=1170: P(band,(x,692))
im.paste(cam7,(1128,yK7-36))
im.save('calc/fig1_new.png',dpi=(200,200))
im.crop((950,250,1400,1180)).save('calc/fig1_crop.png')
