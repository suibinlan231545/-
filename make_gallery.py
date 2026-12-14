# -*- coding: utf-8 -*-
"""
把 results/ 下的单图结果拼成一张对比总览图，方便直接放进论文和答辩 PPT。

用法：
    python make_gallery.py --results results --out results/gallery.jpg
"""

import argparse
import glob
import os

import cv2
import numpy as np


def read_image(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)


def write_image(path, img):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.png':
        cv2.imencode('.png', img)[1].tofile(path)
    else:
        cv2.imencode('.jpg', img, [int(cv2.IMWRITE_JPEG_QUALITY), 95])[1].tofile(path)


def load_font(size=20):
    """尽量找一个中文字体，找不到就退化为 OpenCV 内置字体（英文）。"""
    candidates = [
        r'C:\Windows\Fonts\msyh.ttc',
        r'C:\Windows\Fonts\simhei.ttf',
        r'C:\Windows\Fonts\simsun.ttc',
        '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
    ]
    from PIL import ImageFont
    for c in candidates:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                continue
    return None


def draw_caption(img, text, x, y, font):
    from PIL import Image, ImageDraw
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pil)
    d.text((x, y), text, font=font, fill=(0, 0, 0))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def build_gallery(files, tile_h=560, gap=14, caption_h=44, cols=None):
    font = load_font(20)
    tiles = []
    for f in files:
        img = read_image(f)
        if img is None:
            continue
        h, w = img.shape[:2]
        tw = int(tile_h * w / h)
        tiles.append((cv2.resize(img, (tw, tile_h), interpolation=cv2.INTER_AREA),
                      os.path.basename(f).replace('_fused.jpg', '')))

    if not tiles:
        return None

    cols = cols or len(tiles)
    rows = (len(tiles) + cols - 1) // cols
    max_w = max(t[0].shape[1] for t in tiles)
    canvas_w = cols * max_w + gap * (cols + 1)
    canvas_h = rows * (tile_h + caption_h) + gap * (rows + 1)
    canvas = np.full((canvas_h, canvas_w, 3), 255, np.uint8)

    for i, (img, name) in enumerate(tiles):
        r, c = i // cols, i % cols
        x = gap + c * (max_w + gap) + (max_w - img.shape[1]) // 2
        y = gap + r * (tile_h + caption_h + gap)
        canvas[y:y + tile_h, x:x + img.shape[1]] = img
        if font is not None:
            canvas = draw_caption(canvas, name, x, y + tile_h + 10, font)
        else:
            cv2.putText(canvas, name, (x, y + tile_h + 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    return canvas


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', default='results')
    ap.add_argument('--out', default='results/gallery_fused.jpg')
    ap.add_argument('--cols', type=int, default=3)
    ap.add_argument('--tile-h', type=int, default=560)
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.results, '*_fused.jpg')))
    # 排除上一次生成的总览图，避免把总览图自己拼进去
    files = [f for f in files if 'gallery' not in os.path.basename(f).lower()]
    g = build_gallery(files, tile_h=args.tile_h, cols=args.cols)
    if g is None:
        print('没有找到 *_fused.jpg 结果图')
    else:
        write_image(args.out, g)
        print(f'总览图已保存：{os.path.abspath(args.out)}  尺寸={g.shape[1]}x{g.shape[0]}')
