# 第六轮对比板：左上《荒园入画游》/ 右上本轮主镜 / 左下《破六欲》/ 右下本轮低机位（2×2，每格 960×540）
from PIL import Image
def cover(fn, w, h):
    im = Image.open(fn).convert('RGB'); W, H = im.size; s = max(w / W, h / H)
    im = im.resize((int(W * s + 0.5), int(H * s + 0.5)), Image.LANCZOS)
    x = (im.size[0] - w) // 2; y = (im.size[1] - h) // 2
    return im.crop((x, y, x + w, y + h))
cells = [('qa/refs/ref_huangyuan.jpg', 'ref'), ('renders/final6/Cam_Lake_final6.jpg', 'mine'),
         ('qa/refs/ref_poliuyu.jpg', 'ref'), ('renders/final6/Cam_LakeLow_final6.jpg', 'mine')]
W, H, G, M = 960, 540, 12, 12
sh = Image.new('RGB', (M*2 + W*2 + G, M*2 + H*2 + G), (12, 12, 12))
for i, (fn, kind) in enumerate(cells):
    im = cover(fn, W, H)
    x = M + (i % 2) * (W + G); y = M + (i // 2) * (H + G)
    sh.paste(im, (x, y))
sh.save('qa/compare_final_v10.jpg', quality=94)
print('COMPARE_V10_DONE')
