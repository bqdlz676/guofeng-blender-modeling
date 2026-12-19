# -*- coding: utf-8 -*-
"""把成片与全景上传到平台托管，并填充单文件 HTML 模板，输出 viewer/大观园全景.html。"""
import os, sys, json, subprocess, hashlib, argparse

ROOT = os.path.dirname(os.path.abspath(__file__))
MAP = [
    ('__IMG_PANO__', 'renders/final/pano_equirect.jpg'),
    ('__IMG_AERIAL__', 'renders/final/Cam_Aerial.jpg'),
    ('__IMG_GATE__', 'renders/final/Cam_Gate.jpg'),
    ('__IMG_QINFANG__', 'renders/final/Cam_Qinfang.jpg'),
    ('__IMG_XIAOXIANG__', 'renders/final/Cam_Xiaoxiang.jpg'),
    ('__IMG_YIHONG__', 'renders/final/Cam_Yihong.jpg'),
    ('__IMG_HENGWU__', 'renders/final/Cam_Hengwu.jpg'),
    ('__IMG_DAOXIANG__', 'renders/final/Cam_Daoxiang.jpg'),
    ('__IMG_OUXIANG__', 'renders/final/Cam_Ouxiang.jpg'),
    ('__IMG_TOWER__', 'renders/final/Cam_Tower.jpg'),
    ('__IMG_INTERIOR__', 'renders/final/Cam_Interior.jpg'),
    ('__IMG_LAKE__', 'renders/final/Cam_Lake.jpg'),
]


def find_url(obj):
    if isinstance(obj, dict):
        for k in ('url', 'download_url', 'src'):
            if k in obj and isinstance(obj[k], str) and obj[k].startswith('http'):
                return obj[k]
        for v in obj.values():
            u = find_url(v)
            if u: return u
    elif isinstance(obj, list):
        for v in obj:
            u = find_url(v)
            if u: return u
    return None


def sha1(path):
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='viewer/大观园全景.html')
    ap.add_argument('--cache', default='viewer/uploaded_assets.json')
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    cache_path = os.path.join(ROOT, args.cache)
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    tpl = open(os.path.join(ROOT, 'viewer/template.html'), encoding='utf-8').read()
    for ph, rel in MAP:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print('MISSING_ASSET', rel); sys.exit(1)
        h = sha1(p)
        ent = cache.get(rel)
        if args.force or not ent or ent.get('sha1') != h:
            out = subprocess.check_output(['lark-cli', 'drive', '+html-image-upload', '--file', rel],
                                          cwd=ROOT, stderr=subprocess.DEVNULL, text=True)
            try:
                j = json.loads(out)
            except Exception:
                print('UPLOAD_BAD_JSON', rel, out[:200]); sys.exit(1)
            ok = j.get('ok', True)
            u = find_url(j)
            if not ok or not u:
                print('UPLOAD_FAIL', rel, out[:300]); sys.exit(1)
            ent = {'url': u, 'sha1': h, 'size': os.path.getsize(p)}
            cache[rel] = ent
            json.dump(cache, open(cache_path, 'w'), ensure_ascii=False, indent=1)
            print('UPLOADED', rel, ent['size'], u)
        else:
            print('CACHED', rel, ent['url'])
        tpl = tpl.replace(ph, ent['url'])
    if '__IMG_' in tpl:
        print('UNRESOLVED_PLACEHOLDER'); sys.exit(1)
    outp = os.path.join(ROOT, args.out)
    open(outp, 'w', encoding='utf-8').write(tpl)
    print('VIEWER_WRITTEN', outp, len(tpl.encode('utf-8')))


if __name__ == '__main__':
    main()
