# -*- coding: utf-8 -*-
"""v43 工程收口：全场景 mesh.validate、路径网络包围盒连通复核、新模块平滑+锐边归一、输出审计JSON。"""
import bpy,bmesh,json,math,re,time
from mathutils import Vector
T0=time.time(); changed=0; total=0
for me in bpy.data.meshes:
    if not len(me.vertices): continue
    total+=1
    if me.validate(clean_customdata=False): changed+=1
# 新模块统一平滑+35度锐边（保留硬朗转折）
pv=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices) and o.name.startswith('Pv')]
for o in pv:
    me=o.data; me.shade_smooth()
    try: me.set_sharp_from_angle(angle=math.radians(35.0))
    except Exception as e: print('SHADE_ERR',o.name,e)
# 路径节点包围盒连通图（路径/台阶/桥/广场/码头/平台）
pat=re.compile(r'^(Path|Path_|Pv44_Path|Steps|Bridge|Bridge_|ShengqinPlaza|Hill_Path|Hill_Stair|TB_GrandStairs|EastBank_Path|EastGate_Path|Hill_Climb|.*_Path_|.*_Steps|.*_Plaza|landing|Landing|Stair)',re.I)
nodes=[]
for o in bpy.data.objects:
    if o.type!='MESH' or not len(o.data.vertices): continue
    if not pat.search(o.name): continue
    if any(k in o.name for k in ('Render','Rail','Kerb','Apron','Curb')): continue
    ps=[o.matrix_world@v.co for v in o.data.vertices]
    nodes.append((o.name,min(p.x for p in ps),max(p.x for p in ps),min(p.y for p in ps),max(p.y for p in ps)))
def overlap(a,b,pad=0.30):
    return not(a[2]+pad<b[1] or b[2]+pad<a[1] or a[4]+pad<b[3] or b[4]+pad<a[3])
par=list(range(len(nodes)))
def find(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for i in range(len(nodes)):
    for j in range(i+1,len(nodes)):
        if overlap(nodes[i],nodes[j]):
            a,b=find(i),find(j)
            if a!=b: par[a]=b
comps={}
for i,n in enumerate(nodes): comps.setdefault(find(i),[]).append(n[0])
# 围墙边界检查
walls=[]
for o in bpy.data.objects:
    if o.type=='MESH' and len(o.data.vertices) and o.name in ('Boundary_Wall_Solid','Boundary_Wall_FlowerLattice','Boundary_CornerPiers'):
        bm=bmesh.new(); bm.from_mesh(o.data)
        b=sum(1 for e in bm.edges if e.is_boundary); nm=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary); bm.free()
        ps=[o.matrix_world@v.co for v in o.data.vertices]
        walls.append({'name':o.name,'verts':len(ps),'boundary_edges':b,'nonmanifold_edges':nm,'bbox':[round(min(p.x for p in ps),1),round(max(p.x for p in ps),1),round(min(p.y for p in ps),1),round(max(p.y for p in ps),1),round(min(p.z for p in ps),2),round(max(p.z for p in ps),2)]})
rep={'mesh_datablocks_checked':total,'validate_changed':changed,'pv_objects_shaded':len(pv),'path_nodes':len(nodes),'path_components':len(comps),'components':sorted([len(v) for v in comps.values()],reverse=True)[:10],'largest_component_sample':sorted(comps.values(),key=len,reverse=True)[0][:12],'walls':walls,'seconds':round(time.time()-T0,1)}
out='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/docs/白模工程审计-v43.json'
json.dump(rep,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('Q43',json.dumps(rep,ensure_ascii=False))
bpy.ops.wm.save_mainfile()
