"""Превью 3D-сборки (SVG-проекции) для проверки."""
import sys
import cadquery as cq
sys.argv = ['x']
import model3d as M

sc = '/tmp/claude-1000/-home-horkihorki/afc36cc4-2cb9-47f3-9b0d-632f4b40facc/scratchpad/'
comp = M.assembly(section=True).toCompound()
for name, d in (('iso', (1.2, -1.0, 0.8)), ('front', (0, -1, 0))):
    cq.exporters.export(cq.Workplane().add(comp), sc + f'p3d_{name}.svg',
                        opt={'projectionDir': d, 'showHidden': False, 'width': 1400, 'height': 1000,
                             'strokeWidth': 0.4})
