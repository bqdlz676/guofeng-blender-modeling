# -*- coding: utf-8 -*-
"""全场景复核审计：几何完整性、材质/Nan、变体数量、关键构件族计数。只读，不修改场景。"""
import bpy,numpy as np,json,re,time
t0=time.time(); meshes=[o for o in bpy.data.objects if o.type=='MESH']
nvert=0; ntri=0; nanobj=0; empty=0; mats=set(); nomat=0
for o in meshes:
    me=o.data; v=len(me.vertices); nvert+=v; ntri+=sum(max(0,len(p.vertices)-2) for p in me.polygons)
    if not v or not len(me.polygons): empty+=1
    ms=[m.name for m in me.materials if m]
    if not ms: nomat+=1
    mats.update(ms)
    if v:
        a=np.empty(v*3,dtype=np.float32); me.vertices.foreach_get('co',a)
        if not np.isfinite(a).all(): nanobj+=1
def cat(p):
    so=[o for o in meshes if len(o.data.vertices) and re.search(p,o.name,re.I)]
    return {'objects':len(so),'unique_meshes':len({o.data.name for o in so}),'vertices':sum(len(o.data.vertices) for o in so)}
rep={'mesh_objects':len(meshes),'vertices':nvert,'triangles':ntri,'empty':empty,'nan':nanobj,'nomat':nomat,'materials':sorted(mats),'unique_meshes':len({o.data.name for o in meshes}),'categories':{
'roof':cat(r'Tile|Ridge|EaveDrip|Roof'),'eave':cat(r'Rafter|Barge|Bargeboard|HangingFish|Gable'),
'wood':cat(r'Dougong|Bracket|Guahuo|Queti|Beam|Columns|Tower_Columns'),
'opening':cat(r'Window|Screen|Door|Lattice|Openings'),
'rock_terrain':cat(r'Rock|Boulder|Stone|Terrain|Bank|Hill|Water'),
'plant':cat(r'Tree|Willow|Peach|Apricot|Bamboo|Pine|Cypress|Elm|Maple|Ginkgo|Pear|Plum|Lotus|Reed|Calamus|Chrys|Peony'),
'path_wall':cat(r'Path|Road|Steps|Bridge|Wall|Gate|Boundary|Corridor|Paving|Apron|Kerb|Plaza|Platform'),
'furniture':cat(r'In_|Interior|Table|Chair|Bed|Shelf|Lamp|Lantern|Vase|Curtain|Screen|Stool|Desk|Incense|Candle|Tea|Altar|Statue|Buddha')},
'new_modules':{n:len(bpy.data.collections[n].all_objects) for n in ('Meta_ChishouV36','Meta_BaseTrimV37','Meta_BaseLotusV38','Meta_ColumnPlinthV39','Meta_RoadV35') if n in bpy.data.collections},
'audit_seconds':round(time.time()-t0,1)}
with open('/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/docs/白模完成审计-v39.json','w',encoding='utf-8') as f: json.dump(rep,f,ensure_ascii=False,indent=1)
print('ACP',json.dumps(rep,ensure_ascii=False))
