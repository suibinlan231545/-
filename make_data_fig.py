# -*- coding: utf-8 -*-
"""生成“数据准备与标注流程”示意图 docs/fig_data.png（PPT 第 5 页使用）。
依赖 matplotlib；中文优先使用微软雅黑，找不到时回退到 Noto Sans CJK / 文泉驿。
"""

import os
from matplotlib import font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'docs', 'fig_data.png')

FONT_CANDIDATES_REG = [
    r'C:\Windows\Fonts\msyh.ttc',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
    '/usr/share/fonts/truetype/arphic/uming.ttc',
]
FONT_CANDIDATES_BOLD = [
    r'C:\Windows\Fonts\msyhbd.ttc',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
    '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
]


def _pick(cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return None


_reg = _pick(FONT_CANDIDATES_REG)
_bold = _pick(FONT_CANDIDATES_BOLD) or _reg
FONT_REG = fm.FontProperties(fname=_reg) if _reg else fm.FontProperties(family='sans-serif')
FONT_BOLD = fm.FontProperties(fname=_bold) if _bold else FONT_REG

ACCENT = '#1F6F6B'
ORANGE = '#C86A00'
DARK = '#22262A'
GRAY = '#5F666D'

# (标题, 正文, 底色, 边框色, 标题色)
STAGES = [
    ('① 数据收集', '公开 Fashionpedia 验证集\n1158 张（CC BY 4.0）\n+ 6 张演示测试图\n共 1164 张图片',
     '#EEF6F4', '#1F6F6B', ACCENT),
    ('② 清洗整理', '46 类归并为 18 类\n上衣 / 鞋 / 包 / 配饰…\nbbox 转 COCO 格式\n926 / 116 / 116 划分',
     '#F3F6F5', '#9FB8B5', ACCENT),
    ('③ 标注整理', '继承公开 4680 个检测框\n本组做类别归并、转换\n6 张演示图人工核对\n作为最终评测参照',
     '#FFF6EC', '#E2A45A', ORANGE),
    ('④ 自己训练', 'Faster R-CNN\n+ MobileNetV3\n冻结主干，微调检测头\n18 类 + 背景共 19 类\n保存 best 权重',
     '#F3F6F5', '#9FB8B5', ACCENT),
    ('⑤ 演示与测试', '1158 张训练池\n6 张演示图独立测试\n检测：RGB + ToTensor\n分割：ImageNet 标准化',
     '#EEF6F4', '#1F6F6B', ACCENT),
]


def draw(out_path=OUT):
    fig = plt.figure(figsize=(12.8, 2.95), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 2.95)
    ax.axis('off')

    n = len(STAGES)
    margin = 0.18
    gap = 0.30
    box_w = (12.8 - 2 * margin - gap * (n - 1)) / n
    box_y, box_h = 0.12, 2.70

    for i, (title, body, fc, ec, tc) in enumerate(STAGES):
        x = margin + i * (box_w + gap)
        card = FancyBboxPatch((x, box_y), box_w, box_h,
                              boxstyle='round,pad=0.02,rounding_size=0.14',
                              linewidth=1.6, facecolor=fc, edgecolor=ec, zorder=2)
        ax.add_patch(card)
        ax.text(x + box_w / 2, box_y + box_h - 0.40, title, ha='center', va='center',
                fontproperties=FONT_BOLD, fontsize=15.5, color=tc, zorder=3)
        ax.plot([x + 0.22, x + box_w - 0.22],
                [box_y + box_h - 0.70, box_y + box_h - 0.70],
                color=ec, lw=1.0, alpha=0.65, zorder=3)
        ax.text(x + box_w / 2, box_y + (box_h - 0.72) / 2 - 0.02, body,
                ha='center', va='center', fontproperties=FONT_REG,
                fontsize=11.6, color=DARK, linespacing=1.75, zorder=3)
        if i < n - 1:
            x0 = x + box_w + 0.02
            x1 = x + box_w + gap - 0.02
            ax.add_patch(FancyArrowPatch((x0, box_y + box_h / 2), (x1, box_y + box_h / 2),
                                         arrowstyle='-|>', mutation_scale=13,
                                         linewidth=1.8, color=GRAY, zorder=1))

    fig.savefig(out_path, facecolor='white')
    plt.close(fig)
    print('数据准备流程图已生成：', out_path)


if __name__ == '__main__':
    draw()