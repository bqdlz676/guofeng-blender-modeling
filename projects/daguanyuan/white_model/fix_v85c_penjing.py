import bpy, bmesh, math
from mathutils import Vector, Matrix

for n in ('V85_Penjing_L','V85_Penjing_R'):
    o=bpy.data.objects.get(n)
    if o:
        me=o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users==0: bpy.data.meshes.remove(me)
        print('REMOVED',n)

mat = bpy.data.materials.get('ClayGrey') or bpy.data.materials.new('ClayGrey')
coll = bpy.data.collections.get('Terrace')

def tube(bm, pts, r0, r1, sides=10):
    rings=[]; n=len(pts)
    for i,p in enumerate(pts):
        t=(i/(n-1)) if n>1 else 0.0
        r=r0+(r1-r0)*t
        if i==0: d=Vector(pts[1])-Vector(pts[0])
        elif i==n-1: d=Vector(pts[-1])-Vector(pts[-2])
        else: d=Vector(pts[i+1])-Vector(pts[i-1])
        d.normalize()
        up=Vector((0,0,1))
        if abs(d.dot(up))>0.92: up=Vector((0,1,0))
        a=d.cross(up).normalized(); b=d.cross(a).normalized()
        ring=[]
        for s in range(sides):
            ang=2*math.pi*s/sides
            ring.append(bm.verts.new(Vector(p)+a*(r*math.cos(ang))+b*(r*math.sin(ang))))
        rings.append(ring)
    for i in range(n-1):
        for s in range(sides):
            a0=rings[i][s]; a1=rings[i][(s+1)%sides]; b0=rings[i+1][s]; b1=rings[i+1][(s+1)%sides]
            bm.faces.new((a0,a1,b1,b0)).smooth=True
    for ring in (tuple(reversed(rings[0])), tuple(rings[-1])):
        try: bm.faces.new(ring).smooth=True
        except Exception: pass

def lobe(bm, center, rx, ry, rz, seed=0.0, tilt=0.0):
    res=bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    vs=res['verts']; R=Matrix.Rotation(tilt,3,'X'); c=Vector(center)
    for v in vs:
        co=v.co.copy()
        th=math.atan2(co.y,co.x); ph=math.asin(max(-1.0,min(1.0,co.z)))
        j=(1.0 + 0.10*math.sin(th*3+seed)*math.cos(ph*2.0+seed*0.7)
               + 0.055*math.sin(th*5-ph*3+seed*1.9)
               + 0.035*math.sin(th*8+ph*4+seed*2.7))
        co.x*=rx*j; co.y*=ry*j; co.z*=rz*j
        v.co = R @ co + c

def build(name,bx,by,base_z,mirror=False,variant=0):
    bm=bmesh.new(); s=-1.0 if mirror else 1.0
    # gnarled S-trunk, 0.90m tall from planter soil
    if variant==0:
        trunk=[(0,0,0),(0.045,-0.015,0.13),(-0.035,0.025,0.27),(0.085,0.005,0.43),
               (0.01,0.02,0.58),(-0.055,0.0,0.72),(0.0,0.0,0.86),(0.02,0.0,0.92)]
    else:
        trunk=[(0,0,0),(-0.045,0.02,0.12),(0.035,-0.02,0.27),(-0.075,0.005,0.44),
               (0.02,0.015,0.59),(0.075,-0.005,0.73),(0.02,0.0,0.86),(0.0,0.0,0.91)]
    P=[(bx+s*x,by+y,base_z+z) for x,y,z in trunk]
    tube(bm,P,0.050,0.018,12)
    def br(ax,ay,az,tip,r0=0.020,r1=0.0075,arc=0.06):
        tx,ty,tz=tip
        mx=ax+(tx-ax)*0.55; my=ay+(ty-ay)*0.55; mz=az+(tz-az)*0.45+arc
        tube(bm,[(bx+s*ax,by+ay,base_z+az),(bx+s*mx,by+my,base_z+mz),(bx+s*tx,by+ty,base_z+tz-0.02)],r0,r1,8)
    if variant==0:
        # (anchor xyz on trunk, list of lobes) : 5 cloud tiers = classic clipped-pine penjing
        tiers=[
          ((0.08,0.0,0.46), [((0.25,0.02,0.42),0.190,0.155,0.110,0.3), ((0.14,-0.11,0.40),0.135,0.120,0.090,0.9), ((0.37,0.06,0.40),0.115,0.100,0.085,1.7)]),
          ((0.01,0.015,0.48), [((-0.22,-0.01,0.54),0.175,0.140,0.100,0.6), ((-0.33,-0.07,0.515),0.105,0.095,0.075,2.1)]),
          ((0.05,0.01,0.62), [((0.06,-0.14,0.66),0.170,0.135,0.100,1.2), ((0.17,-0.20,0.635),0.110,0.095,0.075,0.2)]),
          ((-0.02,0.0,0.68), [((0.00,0.13,0.705),0.175,0.130,0.095,2.5), ((-0.08,0.20,0.68),0.105,0.090,0.075,0.9)]),
          ((0.0,0.0,0.82), [((0.02,0.00,0.86),0.155,0.135,0.120,1.4), ((-0.085,0.035,0.835),0.105,0.095,0.085,0.5), ((0.11,-0.02,0.83),0.095,0.085,0.075,2.2)]),
        ]
    else:
        tiers=[
          ((-0.07,0.0,0.45), [((-0.24,0.01,0.41),0.185,0.155,0.110,1.1), ((-0.37,-0.05,0.395),0.110,0.100,0.080,0.4)]),
          ((0.0,0.0,0.49), [((0.23,0.02,0.54),0.175,0.135,0.100,0.8), ((0.14,-0.09,0.52),0.125,0.110,0.085,2.0)]),
          ((0.0,0.01,0.63), [((0.02,-0.13,0.64),0.170,0.135,0.095,1.9)]),
          ((0.02,0.0,0.68), [((-0.02,0.14,0.70),0.170,0.130,0.095,0.3), ((-0.10,0.20,0.67),0.100,0.085,0.070,1.5)]),
          ((0.0,0.0,0.82), [((0.03,0.0,0.855),0.150,0.130,0.115,2.6), ((0.10,0.05,0.825),0.100,0.090,0.080,0.7), ((-0.08,-0.02,0.83),0.095,0.085,0.075,1.2)]),
        ]
    for (ax,ay,az), group in tiers:
        # branch to main lobe of tier
        c0=group[0][0]
        br(ax,ay,az,c0,0.020,0.008,0.045)
        for off,rx,ry,rz,sd in group:
            ct=(bx+s*off[0], by+off[1], base_z+off[2])
            lobe(bm, ct, rx,ry,rz, sd, tilt=0.04*math.sin(sd*2.3))
    me=bpy.data.meshes.new(name+'Mesh'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob=bpy.data.objects.new(name,me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    ob['wm_v85']='penjing_tidy_v2'
    print('BUILT',name,'verts',len(me.vertices),'polys',len(me.polygons))

build('V85_Penjing_L',-6.4,-7.0,2.42,mirror=False,variant=0)
build('V85_Penjing_R', 6.4,-7.0,2.42,mirror=True, variant=1)
bpy.context.view_layer.update()
# redefine viewport to high terrace close to inspect and force redraw
import math as _m
from mathutils import Euler as _E
area=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D'); sp=area.spaces.active; rv=sp.region_3d
sp.shading.type='SOLID'; sp.shading.light='STUDIO'; sp.shading.show_cavity=True
rv.view_perspective='PERSP'; rv.view_location=(0,-6.2,1.9); rv.view_distance=11.5
rv.view_rotation=_E((_m.radians(56),0,0),'XYZ').to_quaternion()
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active=None
area.tag_redraw()
bpy.ops.wm.save_mainfile()
print('V85C_PENJING_SAVED')
