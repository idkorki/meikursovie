import ezdxf
d=ezdxf.readfile('out5.dxf'); m=d.modelspace(); E=d.entitydb
# левый коллектор экономайзера у передней стенки шахты: вторая (правая) ветка, как у остальных
m.add_line((422.70,513.92),(422.55,512.18)); m.add_line((423.20,514.04),(423.15,512.18))
m.delete_entity(E['2EE8'])
for a,b in ((420.47,420.60),(421.27,422.55),(423.15,423.35)): m.add_line((a,512.18),(b,512.18))
d.saveas('out6.dxf'); print('ok')
