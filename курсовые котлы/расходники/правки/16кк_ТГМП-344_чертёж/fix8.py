import ezdxf
d=ezdxf.readfile('out7.dxf'); E=d.entitydb
def vx(h,x):
    l=E[h]; l.dxf.start=(x,l.dxf.start.y); l.dxf.end=(x,l.dxf.end.y)
def hend(h,x,which):
    l=E[h]; p=getattr(l.dxf,which); setattr(l.dxf,which,(x,p.y))
# правые стенки коробов той же толщины, что левые
vx('15D0',359.96); hend('15CF',359.96,'end')      # средний: 1,13
vx('17DE',359.06); hend('17DD',359.06,'end')      # нижний: 1,17
vx('15B1',362.04); hend('15B0',362.04,'end')      # верхний: 1,06
d.saveas('out8.dxf'); print('ok')
