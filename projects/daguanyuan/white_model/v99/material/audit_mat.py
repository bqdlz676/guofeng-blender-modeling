import bpy, collections
obs=[o for o in bpy.data.objects if o.type=='MESH']
c=collections.Counter(); miss=0; clay=0
for o in obs:
    mats=[s.material.name if s.material else None for s in o.material_slots]
    if not mats: miss+=1; continue
    for m in mats:
        if m=='ClayGrey': clay+=1
        c[m]+=1
print('MESH',len(obs),'no_slot',miss,'clay_refs',clay,'distinct_mats_used',len(c))
print(c.most_common(60))
print('CLAYGREY_USERS',[o.name for o in obs if any(s.material and s.material.name=='ClayGrey' for s in o.material_slots)][:20])
