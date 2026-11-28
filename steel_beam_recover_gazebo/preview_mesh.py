"""Render the exported STL for inspection; requires numpy, no Gazebo needed."""
from pathlib import Path
import struct
import zlib
import numpy as np

root = Path(__file__).resolve().parent
data = (root / 'meshes/steel_beam.stl').read_bytes()
count = struct.unpack_from('<I', data, 80)[0]
dtype = np.dtype([('normal','<f4',3), ('vertices','<f4',(3,3)), ('attr','<u2')])
triangles = np.frombuffer(data, dtype=dtype, offset=84, count=count)['vertices'].astype(float)
vertices = triangles.reshape(-1,3)
center = (vertices.min(axis=0)+vertices.max(axis=0))/2
az, el = np.radians(35), np.radians(25)
right = np.array([np.cos(az), -np.sin(az), 0])
depth = np.array([np.sin(az)*np.cos(el), np.cos(az)*np.cos(el), np.sin(el)])
up = np.cross(depth, right)
basis = np.stack([right, up, depth], axis=1)
projected = (triangles-center) @ basis
span = np.ptp(projected.reshape(-1,3), axis=0)
scale = min(1000/max(span[0],1e-10), 600/max(span[1],1e-10))
projected[:,:,:2] *= scale
projected[:,:,0] += 550
projected[:,:,1] = 350-projected[:,:,1]
width, height = 1100, 700
pixels = np.full((height,width,3), 242, dtype=np.uint8)
zbuffer = np.full((height,width), -np.inf)
light = np.array([0.3,-0.5,0.8]); light /= np.linalg.norm(light)
for original, tri in zip(triangles, projected):
    x0,y0 = np.maximum(np.floor(tri[:,:2].min(axis=0)),[0,0]).astype(int)
    x1,y1 = np.minimum(np.ceil(tri[:,:2].max(axis=0)),[width-1,height-1]).astype(int)
    if x1<x0 or y1<y0:
        continue
    a,b,c = tri
    denominator = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(denominator)<1e-9:
        continue
    y,x = np.mgrid[y0:y1+1,x0:x1+1]
    w0=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/denominator
    w1=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/denominator
    w2=1-w0-w1
    z=w0*a[2]+w1*b[2]+w2*c[2]
    region=zbuffer[y0:y1+1,x0:x1+1]
    mask=(w0>=0)&(w1>=0)&(w2>=0)&(z>region)
    normal=np.cross(original[1]-original[0],original[2]-original[0])
    norm=np.linalg.norm(normal)
    shade=0.35+0.65*abs(np.dot(normal,light))/max(norm,1e-20)
    pixels[y0:y1+1,x0:x1+1][mask]=np.array([160,173,185])*shade
    region[mask]=z[mask]

def chunk(tag,payload):
    return struct.pack('!I',len(payload))+tag+payload+struct.pack('!I',zlib.crc32(tag+payload)&0xffffffff)

raw=b''.join(b'\0'+row.tobytes() for row in pixels)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',width,height,8,2,0,0,0))
png+=chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
(root/'preview.png').write_bytes(png)
print(root/'preview.png')
