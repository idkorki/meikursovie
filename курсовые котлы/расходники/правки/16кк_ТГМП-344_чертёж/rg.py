import sys, ezdxf, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy, ProxyGraphicPolicy
src,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=[float(v) for v in sys.argv[3:7]]; step=float(sys.argv[7])
d=ezdxf.readfile(src); m=d.modelspace()
cfg=Configuration(color_policy=ColorPolicy.BLACK,background_policy=BackgroundPolicy.WHITE,proxy_graphic_policy=ProxyGraphicPolicy.SHOW,lineweight_scaling=0.4)
w=10; h=w*(y1-y0)/(x1-x0)
fig=plt.figure(figsize=(w,h)); ax=fig.add_axes([0,0,1,1])
Frontend(RenderContext(d),MatplotlibBackend(ax),config=cfg).draw_entities(e for e in m if e.dxftype()!='IMAGE')
ax.set_aspect('auto'); ax.set_xlim(x0,x1); ax.set_ylim(y0,y1)
for x in np.arange(np.ceil(x0/step)*step,x1,step):
    ax.axvline(x,color='red',lw=0.3,alpha=0.5); ax.text(x,y1,f'{x:g}',color='red',fontsize=6,va='top')
for y in np.arange(np.ceil(y0/step)*step,y1,step):
    ax.axhline(y,color='red',lw=0.3,alpha=0.5); ax.text(x0,y,f'{y:g}',color='red',fontsize=6)
ax.axis('off'); fig.savefig(out,dpi=130,facecolor='white')
