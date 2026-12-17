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
    ('① 数据收集', '自采 6 张 + 扩展集 300 张\n共 306 张，覆盖多类场景\n街头 / 秀场 / 室内 / 棚拍',
     '#EEF6F4', '#1F6F6B', ACCENT),
    ('② 清洗整理', '统一命名与编号\n统一转为 JPG\n逐张核对可读、无重复',
     '#F3F6F5', '#9FB8B5', ACCENT),
    ('③ 人工打标', 'LabelImg：矩形框\n→ person / handbag\nLabelMe：多边形\n→ 上衣 / 下装 / 鞋 / 包',
     '#FFF6EC', '#E2A45A', ORANGE),
    ('④ 格式转换', 'VOC XML / COCO JSON\nLabelMe JSON → 掩码 PNG\n（像素值 = 类别编号）',
     '#F3F6F5', '#9FB8B5', ACCENT),
    ('⑤ 划分与输入', '自采 6 张作演示测试集\n扩展 300 张作数据池\n检测：RGB + ToTensor\n分割：ImageNet 标准化',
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