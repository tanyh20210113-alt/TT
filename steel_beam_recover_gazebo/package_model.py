"""Package the MAXScript world-space geometry (meters) as a static Gazebo model."""
from pathlib import Path
import json
import math
import struct
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent


def main():
    inventory = (ROOT / 'scene_inventory.txt').read_text(errors='replace')
    if 'EXPORT COMPLETE' not in inventory or 'ERROR:' in inventory:
        raise RuntimeError('3ds Max export is incomplete; inspect scene_inventory.txt')
    vertices, faces = [], []
    for line in (ROOT / 'raw_geometry.obj').read_text().splitlines():
        if line.startswith('v '):
            vertices.append(tuple(map(float, line.split()[1:])))
        elif line.startswith('f '):
            faces.append(tuple(int(x) - 1 for x in line.split()[1:]))
    if not vertices or not faces:
        raise RuntimeError('No mesh geometry exported')
    if not all(math.isfinite(c) for v in vertices for c in v):
        raise ValueError('Non-finite coordinates')
    lo = [min(v[i] for v in vertices) for i in range(3)]
    hi = [max(v[i] for v in vertices) for i in range(3)]
    origin = [(lo[0] + hi[0])/2, (lo[1] + hi[1])/2, lo[2]]
    points = [tuple(v[i] - origin[i] for i in range(3)) for v in vertices]
    triangles = []
    for face in faces:
        if len(face) != 3 or min(face) < 0 or max(face) >= len(points):
            raise ValueError('Invalid triangle indices')
        a, b, c = [points[i] for i in face]
        u, v = [b[i]-a[i] for i in range(3)], [c[i]-a[i] for i in range(3)]
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        length = math.sqrt(sum(x*x for x in n))
        if length > 1e-15:
            triangles.append((tuple(x/length for x in n), a, b, c))
    if not triangles:
        raise ValueError('No nondegenerate triangles')
    mesh = ROOT / 'meshes' / 'steel_beam.stl'
    mesh.parent.mkdir(exist_ok=True)
    with mesh.open('wb') as out:
        out.write(b'Steel beam; meters; Z up; XY centered; base Z=0'.ljust(80, b' '))
        out.write(struct.pack('<I', len(triangles)))
        for n, a, b, c in triangles:
            out.write(struct.pack('<12fH', *n, *a, *b, *c, 0))
    (ROOT / 'model.config').write_text('''<?xml version="1.0"?>
<model>
  <name>Steel Beam Recover</name>
  <version>1.0</version>
  <sdf version="1.6">model.sdf</sdf>
  <description>Static steel structure exported from steel beam.max; meters.</description>
</model>
''', encoding='utf-8')
    (ROOT / 'model.sdf').write_text('''<?xml version="1.0"?>
<sdf version="1.6">
  <model name="steel_beam_recover_gazebo">
    <static>true</static>
    <link name="steel_structure">
      <visual name="steel_visual">
        <geometry><mesh><uri>model://steel_beam_recover_gazebo/meshes/steel_beam.stl</uri><scale>1 1 1</scale></mesh></geometry>
        <material><ambient>0.45 0.48 0.52 1</ambient><diffuse>0.60 0.63 0.67 1</diffuse><specular>0.25 0.25 0.25 1</specular></material>
      </visual>
      <collision name="steel_collision">
        <geometry><mesh><uri>model://steel_beam_recover_gazebo/meshes/steel_beam.stl</uri><scale>1 1 1</scale></mesh></geometry>
      </collision>
    </link>
  </model>
</sdf>
''', encoding='utf-8')
    ET.parse(ROOT / 'model.sdf')
    ET.parse(ROOT / 'model.config')
    assert mesh.stat().st_size == 84 + 50 * len(triangles)
    report = dict(vertices=len(vertices), source_triangles=len(faces),
                  exported_triangles=len(triangles), discarded_degenerate=len(faces)-len(triangles),
                  dimensions_m=[hi[i]-lo[i] for i in range(3)],
                  source_origin_shift_m=origin, static=True, original_materials_preserved=False)
    (ROOT / 'conversion_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()

