# -*- coding: utf-8 -*-
"""给高模木船加乌篷：低矮平滑的竹篾拱篷（中段略高、两端收低，长 2m 宽 0.8m）+ 三道同色系细竹骨，贴图用真实藤编纹。"""
import bpy, os, math
ROOT = os.path.dirname(os.path.abspath(__file__)); coll = bpy.context.scene.collection
for o in list(bpy.data.objects):
    if o.name.startswith(('RealCanopy_', 'CanopyTmp')):
        bpy.data.objects.remove(o, do_unlink=True)
for mm in list(bpy.data.materials):
    if mm.name.startswith('bk_canopy_'):
        bpy.data.materials.remove(mm)
m_woven = bpy.data.materials.new('bk_canopy_0'); m_woven.use_nodes = True
m_rib = bpy.data.materials.new('bk_canopy_1'); m_rib.use_nodes = True
verts=[]; faces=[]; uvs=[]; fmat=[]
zb=0.24; YMAX=0.98; NY=32; NT=26
def profile(y):
    t=max(0.0,min(1.0,abs(y)/YMAX)); c=max(0.0, math.cos(t*math.pi*0.5))
    return 0.295+0.095*c**0.85, 0.085+0.365*c**1.35  # 两端收薄贴船帮、中段拱起，避免侧视成平顶木箱
def add_shell():
    base=len(verts)
    for iy in range(NY+1):
        y=-YMAX+2*YMAX*iy/NY; a,h=profile(y)
        for it in range(NT+1):
            th=math.pi*it/NT
            verts.append((a*math.cos(th), y, zb+h*(max(0.0, math.sin(th))**0.92)))
    for iy in range(NY):
        for it in range(NT):
            p=base+iy*(NT+1)+it; q=p+(NT+1)
            faces.append((p,q,q+1,p+1)); fmat.append(0)
            for v in (p,q,q+1,p+1):
                x,y,z=verts[v]; a,h=profile(y); th=math.acos(max(-1,min(1,x/a)))
                uvs.append((th*a/0.16, y/0.16))
def add_rib(y, r=0.009, n=20, sides=6):
    a,h=profile(y); a+=0.007; h+=0.007
    prev=None
    for i in range(n+1):
        th=math.pi*i/n
        cx=a*math.cos(th); cz=zb+h*(max(0.0, math.sin(th))**0.92)
        tx=-a*math.sin(th); tz=h*math.cos(th)*0.92
        L=math.hypot(tx,tz) or 1.0; nx=-tz/L; nz=tx/L
        ring=[]
        for k in range(sides):
            ang=2*math.pi*k/sides
            verts.append((cx+nx*r*math.cos(ang), y+r*math.sin(ang), cz+nz*r*math.cos(ang))); ring.append(len(verts)-1)
        if prev:
            for k in range(sides):
                k2=(k+1)%sides
                faces.append((prev[k],prev[k2],ring[k2],ring[k])); fmat.append(1)
                uvs.extend([(0,0),(1,0),(1,1),(0,1)])
        prev=ring
add_shell()
for y in [-0.975, 0.0, 0.975]: add_rib(y)
bad=[(i,v) for i,v in enumerate(verts) if any(isinstance(c,complex) for c in v)]
print('BADV', len(bad), bad[:2])
me=bpy.data.meshes.new('WupengCanopyMesh')
me.from_pydata(verts, [], faces); me.update()
uvl=me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv',[c for uv in uvs for c in uv])
me.materials.append(m_woven); me.materials.append(m_rib)
for p,m in zip(me.polygons, fmat): p.material_index=m; p.use_smooth=True
# 主船缩到 1.30，篷随船
b=bpy.data.objects.get('RealBK_boat_Main')
if b: b.scale=(1.30,1.30,1.30)
for oname, cname in [('RealBK_boat_Main','RealCanopy_Main'),('RealBK_boat_Far','RealCanopy_Far')]:
    b=bpy.data.objects.get(oname)
    if not b: print('NO_BOAT', oname); continue
    o=bpy.data.objects.new(cname, me); coll.objects.link(o)
    o.location=b.location.copy(); o.rotation_euler=b.rotation_euler.copy(); o.scale=b.scale.copy()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'daguanyuan.blend'))
print('CANOPY_DONE verts', len(verts), 'faces', len(faces))
