# -*- coding: utf-8 -*-
"""生成论文/PPT 用的流程图与关键代码截图。"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.font_manager as fm

# 中文字体
for cand in ['Microsoft YaHei', 'SimHei', 'SimSun']:
    try:
        fm.findfont(cand, fallback_to_default=False)
        plt.rcParams['font.sans-serif'] = [cand]
        break
    except Exception:
        continue
plt.rcParams['axes.unicode_minus'] = False


def flow_diagram(out_path):
    fig, ax = plt.subplots(figsize=(8.2, 6.9), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis('off')

    boxes = [
        ('输入时尚图像', 5, 7.2, '#E8F0FE', '#8AB4F8'),
        ('统一预处理\nRGB / ToTensor', 5, 6.0, '#FFFFFF', '#9AA0A6'),
        ('Faster R-CNN 检测\nMobileNetV3 + FPN\n自训练 18 类', 2.6, 4.5, '#FFF1E3', '#F5A623'),
        ('DeepLabV3\n(ResNet-50 + ASPP)', 7.4, 4.5, '#E6F4EA', '#34A853'),
        ('18 类检测框 + 置信度', 2.6, 3.1, '#FFF1E3', '#F5A623'),
        ('语义分割掩码\n(person / 背景等)', 7.4, 3.1, '#E6F4EA', '#34A853'),
        ('服装区域后处理\n头肩裁切 + 纹理感知肤色过滤', 7.4, 1.9, '#E6F4EA', '#34A853'),
        ('叠加融合可视化\n(框 + 半透明掩码 + 轮廓)', 5, 0.9, '#EDE7F6', '#7B61FF'),
    ]

    positions = {}
    for text, x, y, fc, ec in boxes:
        if '头肩裁切' in text:
            w, h, fs = 3.55, 0.98, 11.5
        elif 'Faster R-CNN 检测' in text or '18 类检测框' in text:
            w, h, fs = 3.25, 1.15 if 'Faster' in text else 0.9, 11.0
        else:
            w = 3.0 if '\n' in text or len(text) >= 8 else 2.4
            h = 0.9 if '\n' in text else 0.78
            fs = 12.5
        box = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                             boxstyle='round,pad=0.08,rounding_size=0.12',
                             linewidth=2.0, facecolor=fc, edgecolor=ec)
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=fs)
        positions[text.split('\n')[0]] = (x, y, h)

    def arrow(p1, p2, style='arc3,rad=0'):
        a = FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=16,
                            linewidth=1.5, color='#5F6368',
                            connectionstyle=style)
        ax.add_patch(a)

    arrow((5, 6.78), (5, 6.42))
    arrow((4.6, 5.65), (2.9, 5.08), 'arc3,rad=0.12')
    arrow((5.4, 5.65), (7.1, 5.0), 'arc3,rad=-0.12')
    arrow((2.6, 3.92), (2.6, 3.56))
    arrow((7.4, 4.05), (7.4, 3.5))
    arrow((7.4, 2.72), (7.4, 2.42))
    arrow((2.6, 2.65), (4.25, 1.37), 'arc3,rad=0.15')
    arrow((7.4, 1.40), (5.75, 1.37), 'arc3,rad=0.18')

    ax.text(5, 7.85, '图 1  系统总体处理流程', ha='center', fontsize=17, weight='bold')
    plt.tight_layout()
    fig.savefig(out_path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('流程图已生成：', out_path)


def code_shot(out_path):
    """渲染代码截图：ASCII 用等宽字体，中文注释用微软雅黑，逐字混排避免乱码。"""
    from PIL import Image, ImageDraw, ImageFont

    code = '''detector  = load_detector(device)      # 加载自训练 18 类 Faster R-CNN
segmenter = load_segmenter(device)    # 加载 DeepLabV3（VOC 预训练）

image = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)
detections = detect_objects(detector, image, device, score_thresh)  # 目标检测
pred_mask  = segment_image(segmenter, image, device)                # 语义分割
person     = build_clothing_mask(pred_mask)                         # person 区域
cloth_mask = refine_with_skin_filter(person, image)                 # 衣着区域后处理

fused = fuse_result(image, detections, cloth_mask)                  # 检测框 + 掩码融合'''

    def find(fonts, fallback):
        for f in fonts:
            if os.path.exists(f):
                try:
                    return ImageFont.truetype(f, 21)
                except Exception:
                    continue
        return fallback

    mono = find([r'C:\Windows\Fonts\consola.ttf', r'C:\Windows\Fonts\cour.ttf'],
                ImageFont.load_default())
    zh = find([r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf'],
              mono)

    lines = code.split('\n')
    line_h = 32
    pad = 20
    width = 1280
    height = pad * 2 + line_h * len(lines)

    img = Image.new('RGB', (width, height), (30, 32, 38))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 52, height], fill=(42, 45, 52))

    for i, ln in enumerate(lines):
        y = pad + i * line_h
        d.text((14, y), f'{i + 1}', font=mono, fill=(120, 124, 132))
        x = 66
        for ch in ln:
            f = mono if ord(ch) < 128 else zh
            d.text((x, y if f is mono else y - 1), ch, font=f, fill=(218, 221, 226))
            x += d.textlength(ch, font=f)

    img.save(out_path, quality=95)
    print('代码截图已生成：', out_path)


if __name__ == '__main__':
    base = os.path.dirname(os.path.abspath(__file__))
    flow_diagram(os.path.join(base, 'docs', 'fig_flow.png'))
    code_shot(os.path.join(base, 'docs', 'fig_code.png'))
