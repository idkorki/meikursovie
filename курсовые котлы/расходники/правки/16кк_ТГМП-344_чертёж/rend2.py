import sys, ezdxf, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy, ProxyGraphicPolicy, LineweightPolicy
src,out=sys.argv[1],sys.argv[2]; box=[float(v) for v in sys.argv[3:7]] if len(sys.argv)>6 else None; dpi=float(sys.argv[7]) if len(sys.argv)>7 else 100
d=ezdxf.readfile(src); m=d.modelspace()
cfg=Configuration(color_policy=ColorPolicy.BLACK,background_policy=BackgroundPolicy.WHITE,proxy_graphic_policy=ProxyGraphicPolicy.SHOW,lineweight_scaling=0.6)
fig=plt.figure(figsize=(16.54,11.69)); ax=fig.add_axes([0,0,1,1])
Frontend(RenderContext(d),MatplotlibBackend(ax),config=cfg).draw_entities(e for e in m if e.dxftype()!='IMAGE')
ax.set_aspect('equal')
if box: ax.set_xlim(box[0],box[2]); ax.set_ylim(box[1],box[3])
else: ax.set_xlim(228,828); ax.set_ylim(258,742)
ax.axis('off'); fig.savefig(out,dpi=dpi,facecolor='white')
