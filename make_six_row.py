# -*- coding: utf-8 -*-
"""把 6 张融合结果拼成一行（带中文图注），供答辩 PPT 第 9 页使用。
输出：docs/fig_six_row.png
"""

import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(BASE, 'results')
OUT = os.path.join(BASE, 'docs', 'fig_six_row.png')

ITEMS = [
    ('01_street_suit_fused.jpg', '01 街头西装'),
    ('02_street_jumpsuit_fused.jpg', '02 街头工装'),
    ('03_runway_gown_fused.jpg', '03 秀场礼服'),
    ('04_indoor_dress_fused.jpg', '04 室内长裙'),
    ('05_street_jersey_fused.jpg', '05 街头球衣'),
    ('06_studio_suit_fused.jpg', '06 棚拍套装'),
]

FONT_CANDIDATES = [
    r'C:\Windows\Fonts\msyh.ttc',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
]


def load_font(size):
    for c in FONT_CANDIDATES:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                continue
    return ImageFont.load_default()


def main(tile_h=640, caption_h=52, gap=18, pad=6):
    font = load_font(27)
    tiles = []
    for fn, cap in ITEMS:
        im = Image.open(os.path.join(RESULTS, fn)).convert('RGB')
        w, h = im.size
        tw = round(tile_h * w / h)
        im = im.resize((tw, tile_h), Image.LANCZOS)
        tiles.append((im, cap))

    total_w = sum(t[0].size[0] for t in tiles) + gap * (len(tiles) + 1)
    total_h = tile_h + caption_h + 2 * pad
    canvas = Image.new('RGB', (total_w, total_h), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    x = gap
    for im, cap in tiles:
        canvas.paste(im, (x, pad))
        tw = im.size[0]
        bbox = draw.textbbox((0, 0), cap, font=font)
        cw = bbox[2] - bbox[0]
        draw.text((x + (tw - cw) // 2, pad + tile_h + 10), cap, font=font, fill=(0x22, 0x26, 0x2A))
        x += tw + gap

    canvas.save(OUT)
    print('六图横排已生成：', OUT, canvas.size)


if __name__ == '__main__':
    main()