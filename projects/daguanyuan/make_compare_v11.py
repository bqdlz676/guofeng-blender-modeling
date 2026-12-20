# 第七轮对比板：左上《荒园入画游》/ 右上本轮主镜 / 左下《破六欲》/ 右下本轮低机位（2×2，每格 960×540）
from PIL import Image
def cover(fn, w, h):
    im = Image.open(fn).convert('RGB'); W, H = im.size; s = max(w / W, h / H)
    im = im.resize((int(W * s + 0.5), int(H * s + 0.5)), Image.LANCZOS)
    x = (im.size[0] - w) // 2; y = (im.size[1] - h) // 2
    return im.crop((x, y, x + w, y + h))
cells = [('qa/refs/ref_huangyuan.jpg','ref'), ('renders/final7/Cam_Lake_final7.jpg','mine'),
         ('qa/refs/ref_poliuyu.jpg','ref'), ('renders/final7/Cam_LakeLow_final7.jpg','mine')]
W, H, G, M = 960, 540, 12, 12
sh = Image.new('RGB', (M*2 + W*2 + G, M*2 + H*2 + G), (12, 12, 12))
for i, (fn, kind) in enumerate(cells):
    sh.paste(cover(fn, W, H), (M + (i % 2)*(W + G), M + (i // 2)*(H + G)))
sh.save('qa/compare_final_v11.jpg', quality=94)
print('COMPARE_V11_DONE')
