# -*- coding: utf-8 -*-
"""把宁荣二府 13 张成片拼成带中文标签的总览拼图（4 列，末行居中）。"""
import os
from PIL import Image, ImageDraw, ImageFont

SRC = '/home/user/Doubao/chats/38454122521460994/out_nr/render'
OUT = '/home/user/Doubao/chats/38454122521460994/renders_ningrong/00_总览拼图.jpg'
FILES = [
    '00_全府鸟瞰', '01_宁荣街东望', '02_荣国府大门', '03_宁国府大门',
    '04_荣禧堂正院', '05_荣国府俯瞰', '06_荣国府后院', '07_宁国府大厅',
    '08_会芳园', '09_贾母院', '10_贾氏宗祠', '11_天香楼', '12_垂花门',
]
TW, TH, LH, COLS, PAD = 640, 360, 42, 3, 12
ROWS = (len(FILES) + COLS - 1) // COLS
W = COLS * TW + (COLS + 1) * PAD
H = ROWS * (TH + LH) + (ROWS + 1) * PAD
canvas = Image.new('RGB', (W, H), (24, 26, 28))
draw = ImageDraw.Draw(canvas)
font_path = '/usr/share/fonts/truetype/arphic/ukai.ttc'
font = ImageFont.truetype(font_path, 28) if os.path.exists(font_path) else ImageFont.load_default()
for i, stem in enumerate(FILES):
    r, c = divmod(i, COLS)
    # 末行只有 1 张时横向居中
    row_count = COLS if r < ROWS - 1 or len(FILES) % COLS == 0 else len(FILES) % COLS
    offset = (COLS - row_count) // 2
    x = PAD + (c + offset) * (TW + PAD)
    y = PAD + r * (TH + LH + PAD)
    p = os.path.join(SRC, stem + '.png')
    im = Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS)
    canvas.paste(im, (x, y))
    draw.rectangle([x, y + TH, x + TW, y + TH + LH], fill=(34, 36, 38))
    label = stem.replace('_', ' · ')
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((x + (TW - tw) / 2, y + TH + (LH - th) / 2 - 4), label, font=font, fill=(238, 226, 204))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
canvas.save(OUT, quality=93)
print('MONTAGE', OUT, canvas.size)
