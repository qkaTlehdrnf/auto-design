import trimesh,numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from shapely.ops import unary_union
L=lambda f:trimesh.load(f,force='mesh')
def sec(m,z): return unary_union([LineString(l[:,:2]) for l in m.section(plane_origin=(0,0,z),plane_normal=(0,0,1)).discrete if len(l)>1])
from shapely.affinity import translate
r=L('/root/work/h27n/door_ring.stl')
for n,f in(('지금','/tmp/fg_old.stl'),('1 낮춤','/tmp/fg_low.stl')):
    g=L(f)
    for s in((0,0),(1.1,0),(0,.8),(1.1,.8)):
        print(n,s,min((round(translate(sec(r,530+z+.3),*s).distance(sec(g,530+z+.3)),2),z) for z in range(-50,51,4)))
