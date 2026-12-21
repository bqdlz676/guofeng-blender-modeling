import bpy, bmesh, math
from mathutils import Vector, Matrix
o = bpy.data.objects['HWv2_Interior_TableChairs']; me = o.data; mw = o.matrix_world; mwi = mw.inverted()
n = len(me.vertices); par = list(range(n))
def find(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for e in me.edges:
    a, b = find(e.vertices[0]), find(e.vertices[1])
    if a != b: par[a] = b
d = {}
for i in range(n): d.setdefault(find(i), []).append(i)
# 找胆瓶瓶口中心与口沿半径（世界）
vase_vs = None
for vs in d.values():
    ws = [mw @ me.vertices[i].co for i in vs]
    xs=[p.x for p in ws]; ys=[p.y for p in ws]; zs=[p.z for p in ws]
    if len(vs)==200 and max(zs)<9.6 and min(xs)>46.3:
        vase_vs = ws; break
cx = sum((p.x for p in vase_vs if p.z>9.56))/max(1,len([p for p in vase_vs if p.z>9.56]))
cy = sum((p.y for p in vase_vs if p.z>9.56))/max(1,len([p for p in vase_vs if p.z>9.56]))
zm = max(p.z for p in vase_vs)
rim = [p for p in vase_vs if p.z>zm-0.02]
rm = max(math.hypot(p.x-cx,p.y-cy) for p in rim)
print('VASE mouth', round(cx,3), round(cy,3), round(zm,3), 'r', round(rm,3))
# 删掉旧的 4 段直细枝(8v)与 5 粒漂浮花苞(26v)
kill=[]
for vs in d.values():
    ws = [mw @ me.vertices[i].co for i in vs]
    xs=[p.x for p in ws]; ys=[p.y for p in ws]; zs=[p.z for p in ws]
    if (len(vs)==8 and min(zs)>9.4 and max(xs)<46.65) or (len(vs)==26 and min(zs)>9.5 and max(xs)<46.65 and max(zs)<9.85):
        kill.extend(vs)
print('kill verts', len(kill))
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in kill], context='VERTS')
# ---- 梅枝与五瓣梅花（世界坐标构建，最后 mwi 写回） ----
def bez(pts, t):
    # de Casteljau 任意阶贝塞尔取点
    q = [Vector(p) for p in pts]
    while len(q) > 1:
        q = [q[i].lerp(q[i+1], t) for i in range(len(q)-1)]
    return q[0]
def tube(samples, radii, seg=6):
    # 沿折线做变径管，末端收尖成锥帽
    rings=[]
    for i,(p,r) in enumerate(zip(samples,radii)):
        if i==0: tan=(samples[1]-samples[0])
        elif i==len(samples)-1: tan=(samples[-1]-samples[-2])
        else: tan=(samples[i+1]-samples[i-1])
        tan.normalize()
        ref = Vector((0,0,1)) if abs(tan.z)<0.9 else Vector((1,0,0))
        u = tan.cross(ref).normalized(); v = tan.cross(u).normalized()
        ring=[bm.verts.new(mwi @ (p + u*math.cos(2*math.pi*k/seg)*r + v*math.sin(2*math.pi*k/seg)*r)) for k in range(seg)]
        rings.append(ring)
    for i in range(len(rings)-1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k+1)%seg], rings[i+1][(k+1)%seg], rings[i+1][k]))
    tip = bm.verts.new(mwi @ (samples[-1] + (samples[-1]-samples[-2]).normalized()*radii[-1]*2.2))
    for k in range(seg):
        bm.faces.new((rings[-1][k], rings[-1][(k+1)%seg], tip))
    bot = bm.verts.new(mwi @ samples[0])
    for k in range(seg):
        bm.faces.new((rings[0][(k+1)%seg], rings[0][k], bot))
S = Vector((cx, cy, zm-0.03))
# 三主枝 + 四条副梢，参数化为世界坐标控制点
mainA = [S, S+Vector((0.02,0.00,0.22)), S+Vector((-0.11,0.02,0.42)), S+Vector((-0.27,0.03,0.56))]
mainB = [S, S+Vector((0.03,0.00,0.18)), S+Vector((0.16,-0.02,0.33)), S+Vector((0.33,-0.01,0.45))]
mainC = [S, S+Vector((-0.01,0.02,0.13)), S+Vector((0.03,0.09,0.27)), S+Vector((-0.05,0.15,0.40))]
branches = [(mainA, 0.011), (mainB, 0.010), (mainC, 0.009)]
def curve_pts(ctrl, nseg=12):
    return [bez(ctrl, i/nseg) for i in range(nseg+1)]
samples = {}
for name,ctrl in (('A',mainA),('B',mainB),('C',mainC)):
    pts = curve_pts(ctrl, 12)
    rr = [0.011*(1-0.65*i/12) for i in range(13)]
    tube(pts, rr); samples[name]=pts
# 副梢：从主枝节点分叉
forkA = [samples['A'][4], samples['A'][4]+Vector((-0.07,-0.06,0.10)), samples['A'][4]+Vector((-0.16,-0.10,0.20))]
forkB = [samples['B'][5], samples['B'][5]+Vector((0.08,0.06,0.09)), samples['B'][5]+Vector((0.16,0.10,0.17))]
forkC = [samples['C'][5], samples['C'][5]+Vector((-0.09,0.03,0.07)), samples['C'][5]+Vector((-0.18,0.04,0.13))]
forkD = [samples['A'][7], samples['A'][7]+Vector((0.06,-0.05,0.09)), samples['A'][7]+Vector((0.10,-0.09,0.19))]
for fk in (forkA,forkB,forkC,forkD):
    pts = curve_pts(fk, 6); tube(pts, [0.005*(1-0.5*i/6) for i in range(7)])
# 五瓣梅花 + 花苞
def blossom(c, nrm, sc=1.0):
    nrm = nrm.normalized(); R = nrm.to_track_quat('Z','Y').to_matrix().to_4x4()
    for k in range(5):
        M = Matrix.Translation(c) @ R @ Matrix.Rotation(2*math.pi*k/5, 4, 'Z') @ Matrix.Translation((0.021*sc,0,0.004*sc)) @ Matrix.Diagonal((0.020*sc,0.0135*sc,0.005*sc,1))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mwi @ M)
    M = Matrix.Translation(c) @ Matrix.Diagonal((0.0105*sc,0.0105*sc,0.008*sc,1))
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mwi @ M)
def bud(c, nrm, sc=1.0):
    nrm = nrm.normalized(); R = nrm.to_track_quat('Z','Y').to_matrix().to_4x4()
    M = Matrix.Translation(c) @ R @ Matrix.Diagonal((0.011*sc,0.011*sc,0.019*sc,1))
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mwi @ M)
V = Vector
# 花位：主枝梢头 + 节点 + 副梢梢头（朝向略偏镜头侧 -x,-y 与上方）
fl = [(samples['A'][12]+V((-0.01,0,0.02)), V((-0.5,-0.5,0.7))),
      (samples['A'][9]+V((-0.04,-0.02,0.02)), V((-0.8,-0.6,0.4))),
      (samples['A'][6]+V((0.02,-0.04,0.01)), V((0.1,-0.9,0.5))),
      (samples['B'][12]+V((0.02,0,0.02)), V((0.6,-0.5,0.6))),
      (samples['B'][9]+V((0.04,-0.03,0.01)), V((0.8,-0.6,0.3))),
      (samples['B'][6]+V((0.0,0.04,0.0)), V((0.1,0.8,0.5))),
      (samples['C'][12]+V((-0.01,0.02,0.0)), V((-0.3,0.7,0.6))),
      (samples['C'][8]+V((-0.04,0.0,0.01)), V((-0.7,0.4,0.5))),
      (forkA[2]+V((0,0,0.012)), V((-0.6,-0.6,0.6))),
      (forkA[1]+V((-0.03,-0.03,0.01)), V((-0.5,-0.9,0.3))),
      (forkB[2]+V((0,0,0.012)), V((0.6,0.5,0.6))),
      (forkC[2]+V((0,0,0.012)), V((-0.7,0.3,0.6))),
      (forkD[2]+V((0,0,0.012)), V((0.3,-0.7,0.6))),
      (forkD[1]+V((0.02,-0.04,0.01)), V((0.4,-0.8,0.4)))]
for i,(p,nm) in enumerate(fl):
    blossom(p, nm, 1.0 if i%3 else 1.12)
for i,(p,nm) in enumerate([(forkA[0]+V((-0.01,-0.01,0.05)), V((-0.5,-0.6,0.6))),
      (forkB[1]+V((0.04,0.03,0.06)), V((0.5,0.6,0.6))),
      (forkC[1]+V((-0.04,0.0,0.05)), V((-0.5,0.3,0.7))),
      (samples['A'][3]+V((0.05,0.05,0.03)), V((0.6,0.6,0.5))),
      (samples['B'][3]+V((-0.05,0.05,0.02)), V((-0.4,0.7,0.6))),
      (samples['C'][3]+V((0.05,-0.04,0.02)), V((0.6,-0.5,0.6)))]):
    bud(p, nm, 1.0)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free(); me.update()
o['wm_v72'] = 'plum_blossom'
ws = [mw @ v.co for v in me.vertices]
print('V72 verts', len(me.vertices), 'z %.3f..%.3f' % (min(p.z for p in ws), max(p.z for p in ws)))
bpy.ops.wm.save_mainfile(); print('V72_SAVED')
