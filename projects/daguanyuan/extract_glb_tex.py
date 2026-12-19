# 从 GLB 提取内嵌的 baseColor 贴图（供 Mitsuba 贴图材质使用）
import struct, json, os, sys, io
from PIL import Image
def extract(path, outbase):
    data = open(path,'rb').read(); ln = struct.unpack('<I', data[12:16])[0]
    j = json.loads(data[20:20+ln]); off = 20 + ln; blen = struct.unpack('<I', data[off:off+4])[0]; bin0 = off + 8
    def img_bytes(idx):
        im = j['images'][idx]
        if 'bufferView' in im:
            bv = j['bufferViews'][im['bufferView']]; return data[bin0+bv.get('byteOffset',0): bin0+bv.get('byteOffset',0)+bv['byteLength']]
        return open(os.path.join(os.path.dirname(path), im['uri']),'rb').read()
    out = {}
    for mi, m in enumerate(j.get('materials', [])):
        pbr = m.get('pbrMetallicRoughness', {})
        bt = pbr.get('baseColorTexture', {}).get('index'); nt = m.get('normalTexture', {}).get('index')
        texs = j.get('textures', [])
        if bt is not None:
            idx = texs[bt]['source']; raw = img_bytes(idx); im = Image.open(io.BytesIO(raw)).convert('RGB')
            p = f'{outbase}_base_{mi}.png'; im.save(p); out['base'] = p; print('BASE', p, im.size)
        if nt is not None:
            idx = texs[nt]['source']; raw = img_bytes(idx); im = Image.open(io.BytesIO(raw)).convert('RGB')
            p = f'{outbase}_normal_{mi}.png'; im.save(p); out['normal'] = p; print('NORMAL', p, im.size)
    return out
if __name__ == '__main__':
    for aid in sys.argv[1:]:
        p = f'assets_real/{aid}/{aid}.glb' if os.path.exists(f'assets_real/{aid}/{aid}.glb') else f'assets_real/{aid}/{aid}.gltf'
        if p.endswith('.gltf'):
            j = json.load(open(p)); print(aid, 'gltf images', [(os.path.basename(i.get('uri',''))) for i in j.get('images',[])])
        else:
            extract(p, f'assets_real/{aid}/{aid}')
