# -*- coding: utf-8 -*-
"""生成 13 页答辩 PPT（含数据准备、GitHub 仓库截图、可视化界面、队伍分工）。"""

import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(BASE, 'docs')
RESULTS = os.path.join(BASE, 'results')

W, H = Inches(13.333), Inches(7.5)
ACCENT = RGBColor(0x1F, 0x6F, 0x6B)      # 深青绿
DARK = RGBColor(0x22, 0x26, 0x2A)
GRAY = RGBColor(0x5F, 0x66, 0x6D)
LIGHT = RGBColor(0xF3, 0xF6, 0xF5)
ORANGE = RGBColor(0xC8, 0x6A, 0x00)
RED = RGBColor(0xB0, 0x3A, 0x3A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = '微软雅黑'


def add_text(slide, text, left, top, width, height, size=18, bold=False,
             color=DARK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             line_spacing=1.35, font=FONT):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = font
    return box


def add_bullets(slide, items, left, top, width, height, size=17, spacing=1.5,
                color=DARK, bullet_color=None):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    first = True
    for main, sub in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = spacing
        p.space_after = Pt(6)
        r1 = p.add_run()
        r1.text = '●  ' + main
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = bullet_color or ACCENT
        r1.font.name = FONT
        if sub:
            r2 = p.add_run()
            r2.text = '\n' + sub
            r2.font.size = Pt(size - 3)
            r2.font.bold = False
            r2.font.color.rgb = color
            r2.font.name = FONT
    return box


def add_steps(slide, steps, left, top, width, height, size=13, spacing=1.35,
              color=DARK, mark_color=None):
    """带圈序号的步骤列表：steps 为 (主句, 补充说明) 列表。"""
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    first = True
    marks = '①②③④⑤⑥'
    for i, (main, sub) in enumerate(steps):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = spacing
        p.space_after = Pt(5)
        r1 = p.add_run()
        r1.text = marks[i] + '  ' + main
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = mark_color or ACCENT
        r1.font.name = FONT
        if sub:
            r2 = p.add_run()
            r2.text = '\n' + sub
            r2.font.size = Pt(size - 2)
            r2.font.bold = False
            r2.font.color.rgb = color
            r2.font.name = FONT
    return box


def add_table(slide, data, left, top, width, height, col_widths=None,
              font_size=9.5, header_size=None):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Inches(cw)
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.margin_left = Inches(0.05)
            cell.margin_right = Inches(0.02)
            cell.margin_top = Inches(0.01)
            cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c in (0, 1, 2) else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(data[r][c])
            run.font.name = FONT
            run.font.size = Pt(header_size if (r == 0 and header_size) else font_size)
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = ACCENT
                run.font.bold = True
                run.font.color.rgb = WHITE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if r % 2 else RGBColor(0xEE, 0xF6, 0xF4)
                run.font.bold = False
                run.font.color.rgb = DARK
    return table


def slide_base(prs, title, idx=None, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    # 顶部色带
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(0.55),
                                 Inches(0.09), Inches(0.42))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    add_text(slide, title, Inches(0.92), Inches(0.5), Inches(10.5), Inches(0.55),
             size=26, bold=True, color=DARK, anchor=MSO_ANCHOR.MIDDLE)
    if subtitle:
        add_text(slide, subtitle, Inches(0.92), Inches(1.08), Inches(11.8), Inches(0.4),
                 size=13, color=GRAY)
    # 底部细线
    ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(6.92),
                                Inches(11.9), Inches(0.02))
    ln.fill.solid()
    ln.fill.fore_color.rgb = RGBColor(0xD9, 0xDE, 0xDD)
    ln.line.fill.background()
    if idx is not None:
        add_text(slide, f'{idx:02d}', Inches(12.1), Inches(6.95), Inches(0.7), Inches(0.35),
                 size=11, color=GRAY, align=PP_ALIGN.RIGHT)
    return slide


def add_image_fit(slide, path, left, top, max_w, max_h):
    img = Image.open(path)
    iw, ih = img.size
    ratio = min(max_w / iw, max_h / ih)
    w, h = int(iw * ratio), int(ih * ratio)
    # 居中放置
    l = left + (max_w - w) // 2
    t = top + (max_h - h) // 2
    slide.shapes.add_picture(path, l, t, w, h)
    return l, t, w, h


def ridged_panel(slide, left, top, width, height, fill=LIGHT):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = RGBColor(0xE3, 0xE8, 0xE7)
    box.line.width = Pt(0.75)
    box.shadow.inherit = False
    return box


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H

    # ---------- 1 封面 ----------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(2.9))
    bg.fill.solid()
    bg.fill.fore_color.rgb = ACCENT
    bg.line.fill.background()

    add_text(s, '《时尚智能：理论、技术及应用》课程项目', Inches(1.0), Inches(1.0),
             Inches(11), Inches(0.5), size=16, color=RGBColor(0xE6, 0xF2, 0xF0))
    add_text(s, '基于预训练模型的\n时尚图像服装检测与解析演示系统',
             Inches(1.0), Inches(1.55), Inches(11), Inches(1.2),
             size=36, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF), line_spacing=1.15)

    add_text(s, 'Faster R-CNN 目标检测  +  DeepLabV3 语义分割  +  服装区域后处理',
             Inches(1.0), Inches(3.5), Inches(11.5), Inches(0.5),
             size=17, color=GRAY)
    add_text(s, '史博磊    孙世全    匡宇',
             Inches(1.0), Inches(5.3), Inches(8), Inches(0.45), size=16, color=DARK)
    add_text(s, '计算机与人工智能学院        2026 年 12 月',
             Inches(1.0), Inches(5.85), Inches(8), Inches(0.45), size=15, color=GRAY)

    # ---------- 2 选题背景与课程对应（合并原选题对应 + 研究背景） ----------
    s = slide_base(prs, '一、选题背景与课程对应', 2,
                   '对应讲义 1.4“时尚 + 智能”的协同发展；题目落在第 3 章“基础时尚智能技术”')
    ridged_panel(s, Inches(0.7), Inches(1.62), Inches(11.9), Inches(0.62))
    add_text(s, '研究背景：设计端看趋势 · 生产端做定位 · 零售端做推荐 · 消费者关心“穿得合适又时尚”',
             Inches(0.95), Inches(1.75), Inches(11.4), Inches(0.4), size=13.5, color=DARK)

    ridged_panel(s, Inches(0.7), Inches(2.42), Inches(5.9), Inches(3.72))
    add_text(s, '课程侧（第 3 章）', Inches(1.0), Inches(2.62), Inches(5), Inches(0.4),
             size=16, bold=True, color=ACCENT)
    add_bullets(s, [
        ('3.1  服装检测', '基于边界框的检测：一阶段（YOLO / FCOS）、二阶段（R-CNN）'),
        ('3.2  服装解析', '定位并描述所穿服装与配件，是“像素级”分割与分类，本质上是语义分割的特例'),
        ('课程代码示例', '给出了 Faster R-CNN 与 DeepLabV3 的完整调用示例'),
    ], Inches(1.0), Inches(3.15), Inches(5.3), Inches(2.9), size=15, spacing=1.42)

    ridged_panel(s, Inches(6.9), Inches(2.42), Inches(5.7), Inches(3.72), RGBColor(0xFF, 0xF6, 0xEC))
    add_text(s, '本作业侧（可演示系统）', Inches(7.2), Inches(2.62), Inches(5), Inches(0.4),
             size=16, bold=True, color=ORANGE)
    add_bullets(s, [
        ('检测：输出框 + 类别 + 置信度', 'Faster R-CNN（ResNet-50 + FPN，COCO 预训练）'),
        ('解析：输出像素级衣着掩码', 'DeepLabV3（ResNet-50 + ASPP，VOC 预训练）'),
        ('融合：一张图看清“在哪 + 是衣服”', '框 + 半透明掩码 + 轮廓三层叠加，另配可视化界面'),
    ], Inches(7.2), Inches(3.15), Inches(5.1), Inches(2.9), size=15, spacing=1.42,
        bullet_color=ORANGE)

    add_text(s, '课程要求的四项交付：课程论文 Word、答辩 PPT、GitHub 公开仓库、可运行代码——全部完成',
             Inches(0.7), Inches(6.38), Inches(12), Inches(0.4), size=14, color=GRAY)

    # ---------- 3 相关技术 ----------
    s = slide_base(prs, '二、相关技术：两条预训练流水线', 3, '都是“拿现成权重直接推理”，不涉及训练')
    ridged_panel(s, Inches(0.7), Inches(1.7), Inches(6.0), Inches(4.9), RGBColor(0xFF, 0xF6, 0xEC))
    add_text(s, 'Faster R-CNN（二阶段检测）', Inches(1.0), Inches(1.88), Inches(5.4), Inches(0.4),
             size=16, bold=True, color=ORANGE)
    add_text(s, '主干 ResNet-50 + FPN\n'
                 '① RPN：每个位置铺多尺度锚框，判断“有无目标”并修正框\n'
                 '② RoI 对齐：把不同大小的候选区域统一到固定特征尺寸\n'
                 '③ 检测头：逐候选做类别分类 + 边界框回归\n'
                 '④ 多任务损失 = 分类损失 + 回归损失',
             Inches(1.0), Inches(2.35), Inches(5.4), Inches(3.0),
             size=14.5, color=DARK, line_spacing=1.45)
    add_text(s, '本作业只保留 COCO 中与穿着/配饰相关的类别：\n'
                 'person、backpack、handbag、tie、suitcase、umbrella',
             Inches(1.0), Inches(5.4), Inches(5.4), Inches(1.0), size=13, color=GRAY)

    ridged_panel(s, Inches(6.9), Inches(1.7), Inches(5.7), Inches(4.9), RGBColor(0xEE, 0xF6, 0xF4))
    add_text(s, 'DeepLabV3（语义分割）', Inches(7.2), Inches(1.88), Inches(5.0), Inches(0.4),
             size=16, bold=True, color=ACCENT)
    add_text(s, '全卷积化：去掉全连接层，输出同尺寸概率图\n'
                 '空洞卷积：不加参数扩大感受野，少丢分辨率\n'
                 'ASPP：多空洞率并行卷积，捕捉多尺度上下文\n'
                 '输出 21 通道（VOC 20 类 + 背景），argmax 得类别图',
             Inches(7.2), Inches(2.35), Inches(5.1), Inches(2.4),
             size=14.5, color=DARK, line_spacing=1.45)
    add_text(s, '局限：只有 person 一类与人体相关，\n'
                 '无法直接区分上衣 / 裤 / 裙 / 鞋',
             Inches(7.2), Inches(4.9), Inches(5.1), Inches(0.9), size=13, color=RED)
    add_text(s, '→ 这正是后面要做“服装区域后处理”的原因',
             Inches(7.2), Inches(5.6), Inches(5.1), Inches(0.5), size=14, bold=True, color=ACCENT)

    # ---------- 4 系统流程 ----------
    s = slide_base(prs, '三、系统总体流程', 4, '数据准备完成后：两条支路并行，最后在可视化层汇合')
    add_image_fit(s, os.path.join(DOCS, 'fig_flow.png'), Inches(0.6), Inches(1.5),
                  Inches(7.6), Inches(5.35))
    ridged_panel(s, Inches(8.3), Inches(1.8), Inches(4.4), Inches(4.6))
    add_text(s, '四个关键节点', Inches(8.6), Inches(2.0), Inches(3.9), Inches(0.4),
             size=15, bold=True, color=ACCENT)
    add_text(s, '1  统一预处理：RGB + ToTensor（分割另做 ImageNet 标准化）\n\n'
                 '2  检测支路：Faster R-CNN → 框 + 置信度\n\n'
                 '3  解析支路：DeepLabV3 → person 区域 → 头肩裁切 / 纹理过滤 → 衣着掩码\n\n'
                 '4  融合：框 + 半透明掩码 + 轮廓，输出一张结果图',
             Inches(8.6), Inches(2.45), Inches(3.9), Inches(3.8),
             size=13.5, color=DARK, line_spacing=1.35)

    # ---------- 5 数据准备与打标流程（新增） ----------
    s = slide_base(prs, '四、数据准备与打标流程', 5,
                   '数据集共 306 张：6 张自采演示图（4 类场景）+ 300 张扩展数据集图片；零训练推理')
    add_image_fit(s, os.path.join(DOCS, 'fig_data.png'), Inches(0.5), Inches(1.55),
                  Inches(12.33), Inches(2.68))

    ridged_panel(s, Inches(0.7), Inches(4.38), Inches(5.95), Inches(2.3), RGBColor(0xFF, 0xF6, 0xEC))
    add_text(s, '怎么打标（简述）', Inches(1.0), Inches(4.54), Inches(5.3), Inches(0.35),
             size=15, bold=True, color=ORANGE)
    add_text(s, '· 检测框（LabelImg）：按 W 拉框，框紧目标、贴边不留白；人物标 person、'
                 '手提包标 handbag，存为 VOC XML\n'
                 '· 服饰多边形（LabelMe）：沿衣物边缘描点，标 外套 / 连衣裙 / 连体裤 / 下装 / 鞋 / 包，'
                 '导出掩码 PNG\n'
                 '· 质检：成员交叉互查；6 张作演示测试集，300 张扩展集标注统一整理为 COCO 格式',
             Inches(1.0), Inches(4.98), Inches(5.35), Inches(1.62), size=11, color=DARK,
             line_spacing=1.42)

    ridged_panel(s, Inches(6.85), Inches(4.38), Inches(5.75), Inches(2.3))
    add_text(s, '演示测试集（6 张，4 类场景）', Inches(7.1), Inches(4.52), Inches(5.3), Inches(0.32),
             size=13.5, bold=True, color=ACCENT)
    table_data = [
        ['编号', '场景', '分辨率', '画面内容', '检测框标签'],
        ['01', '街头', '480×720', '米白西装配黑裙', 'person'],
        ['02', '街头', '667×1000', '橙色连体工装', 'person'],
        ['03', '秀场', '1152×2048', '香槟金亮片礼服', 'person'],
        ['04', '室内', '320×320', '粉色波点长裙+黑包', 'person, handbag'],
        ['05', '街头', '1072×1544', '白色球衣+大号包', 'person, handbag'],
        ['06', '棚拍', '320×425', '黑色套装+黑手提包', 'person, handbag'],
    ]
    add_table(s, table_data, Inches(7.1), Inches(4.9), Inches(5.25), Inches(1.62),
              col_widths=[0.48, 0.55, 0.98, 1.86, 1.38], font_size=9, header_size=9.5)

    # ---------- 6 关键实现 ----------
    s = slide_base(prs, '五、关键实现（代码）', 6, '完整代码见仓库 detect_and_parse.py')
    add_image_fit(s, os.path.join(DOCS, 'fig_code.png'), Inches(0.7), Inches(1.6),
                  Inches(11.9), Inches(3.3))
    ridged_panel(s, Inches(0.7), Inches(5.15), Inches(5.85), Inches(1.5))
    add_text(s, '两个工程细节', Inches(1.0), Inches(5.3), Inches(5.3), Inches(0.35),
             size=14, bold=True, color=ACCENT)
    add_text(s, '分割输入必须按 ImageNet 均值方差标准化，否则特征统计失配、结果明显退化。',
             Inches(1.0), Inches(5.7), Inches(5.4), Inches(0.85), size=12.5, color=GRAY)
    ridged_panel(s, Inches(6.75), Inches(5.15), Inches(5.85), Inches(1.5), RGBColor(0xFF, 0xF6, 0xEC))
    add_text(s, '服装区域后处理', Inches(7.05), Inches(5.3), Inches(5.3), Inches(0.35),
             size=14, bold=True, color=ORANGE)
    add_text(s, '头肩轮廓裁去头部 → 肤色候选按局部纹理保留衣物 → 形态学清理。',
             Inches(7.05), Inches(5.7), Inches(5.3), Inches(0.85), size=12.5, color=GRAY)

    # ---------- 7 实验设置与实测指标 ----------
    s = slide_base(prs, '六、实验设置与实测指标', 7, '纯 CPU 推理，保证任意电脑可复现')
    add_text(s, '运行环境', Inches(0.8), Inches(1.7), Inches(4), Inches(0.4),
             size=16, bold=True, color=ACCENT)
    add_bullets(s, [
        ('硬件', 'AMD Ryzen 9 7940HX（16 核 32 线程）+ 16 GB 内存'),
        ('软件', 'Python 3.13、PyTorch 2.15.0+cpu、torchvision 0.29.2+cpu'),
        ('权重', 'fasterrcnn_resnet50_fpn COCO / deeplabv3_resnet50 VOC'),
    ], Inches(0.8), Inches(2.2), Inches(5.6), Inches(2.4), size=15, spacing=1.4)

    add_text(s, '测试数据（6 张，覆盖 4 类场景）', Inches(0.8), Inches(5.05), Inches(6), Inches(0.4),
             size=16, bold=True, color=ACCENT)
    add_text(s, '街头通勤穿搭 / 街头连体工装 / 秀场亮片礼服 / 室内电商长裙 / 街头球衣短裤 / 棚拍西装套装',
             Inches(0.8), Inches(5.55), Inches(5.8), Inches(1.1), size=14, color=DARK, line_spacing=1.4)

    ridged_panel(s, Inches(6.9), Inches(1.8), Inches(5.7), Inches(4.4), RGBColor(0xFF, 0xF6, 0xEC))
    add_text(s, '实测指标（真实运行）', Inches(7.2), Inches(2.0), Inches(5), Inches(0.4),
             size=15, bold=True, color=ORANGE)
    add_text(s, '人物检测置信度：0.979 ～ 0.999\n'
                 '手提包 handbag：04 / 05 / 06 三图均检出\n'
                 '（最高置信度 0.979 / 0.959 / 0.976）\n'
                 '单图耗时：1.57 ～ 13.34 s，平均 5.4 s\n'
                 '衣着像素占 person 比例：0.439 ～ 0.874',
             Inches(7.2), Inches(2.5), Inches(5.1), Inches(2.9),
             size=14, color=DARK, line_spacing=1.55)
    add_text(s, '耗时与分辨率近似成正比，1152×2048 的秀场图最慢。',
             Inches(7.2), Inches(5.6), Inches(5.1), Inches(0.5), size=13, color=GRAY)

    # ---------- 8 结果 1 ----------
    s = slide_base(prs, '七、结果展示（一）：单图四种视图', 8, '01_street_suit：原图 / 检测 / 分割 / 融合')
    add_image_fit(s, os.path.join(RESULTS, '01_street_suit_panel.jpg'),
                  Inches(0.7), Inches(1.55), Inches(7.5), Inches(5.1))
    ridged_panel(s, Inches(8.4), Inches(1.8), Inches(4.3), Inches(4.5))
    add_text(s, '看什么', Inches(8.7), Inches(2.0), Inches(3.8), Inches(0.4),
             size=15, bold=True, color=ACCENT)
    add_text(s, '(b) 检测：person 置信度 1.00，框贴合人体外接矩形\n\n'
                 '(c) 分割：紫色为 person，边界连续、无碎片\n\n'
                 '(d) 融合：白西装、黑裙、黑鞋被橙色掩码完整覆盖；脸、头发、腿未被涂色',
             Inches(8.7), Inches(2.45), Inches(3.8), Inches(3.0),
             size=13.5, color=DARK, line_spacing=1.4)
    add_text(s, '结论：头肩裁切与纹理过滤有效。',
             Inches(8.7), Inches(5.5), Inches(3.8), Inches(0.5), size=14, bold=True, color=ACCENT)

    # ---------- 9 结果 2：六图横向对比 + 效果分析 ----------
    s = slide_base(prs, '八、结果展示（二）：六图对比与效果分析', 9,
                   '不同场景与风格下的稳定性（左→右：01～06；蓝色框为 handbag）')
    add_image_fit(s, os.path.join(DOCS, 'fig_six_row.png'), Inches(0.55), Inches(1.42),
                  Inches(12.2), Inches(3.05))

    cards = [
        ('检测稳定', '6 张人物全部检出（0.979～0.999）；04 / 05 / 06 均检出蓝色 handbag 框（05 检出 2 个）。',
         LIGHT, ACCENT),
        ('解析视觉可用', '06 占比 0.874 最高，04 0.830、01 0.682 次之；03 下摆漏检属掩码范围限制。',
         RGBColor(0xFF, 0xF6, 0xEC), ORANGE),
        ('流程可复现', 'pip install -r requirements.txt 后一条命令出结果；权重首次自动下载（约 160 MB + 230 MB），之后走本地缓存。',
         RGBColor(0xFF, 0xF6, 0xEC), ORANGE),
        ('可扩展', 'device 自动选 GPU；--score-thresh 调阈值；gui_app.py 界面可切换三种视图。',
         LIGHT, ACCENT),
    ]
    for i, (head, body, fill, hc) in enumerate(cards):
        col, row = i % 2, i // 2
        x = 0.7 + col * 6.05
        y = 4.62 + row * 1.08
        ridged_panel(s, Inches(x), Inches(y), Inches(5.85), Inches(1.0), fill)
        add_text(s, head, Inches(x + 0.22), Inches(y + 0.09), Inches(5.4), Inches(0.26),
                 size=12.5, bold=True, color=hc)
        add_text(s, body, Inches(x + 0.22), Inches(y + 0.37), Inches(5.42), Inches(0.6),
                 size=10.5, color=DARK, line_spacing=1.25)

    # ---------- 10 GitHub 公开仓库（新增：仓库截图） ----------
    s = slide_base(prs, '九、GitHub 公开仓库', 10,
                   '代码、数据、结果与文档全部开源；仓库地址：https://github.com/suibinlan231545/-')
    add_image_fit(s, os.path.join(DOCS, 'repo_github.png'), Inches(0.7), Inches(1.55),
                  Inches(7.5), Inches(4.25))
    add_text(s, '仓库主页（Public）：github.com/suibinlan231545/-   ·   main 分支   ·   代码 / 数据 / 文档 / 结果已同步',
             Inches(0.7), Inches(5.92), Inches(7.5), Inches(0.3), size=11.5, color=GRAY)
    add_text(s, '要求核对：公开仓库 ✓  README ✓  可运行代码 ✓  requirements.txt ✓  examples/ 与 results/ ✓',
             Inches(0.7), Inches(6.32), Inches(7.55), Inches(0.32), size=11, bold=True, color=ACCENT)

    ridged_panel(s, Inches(8.4), Inches(1.55), Inches(4.22), Inches(4.85))
    add_text(s, '仓库里有什么', Inches(8.68), Inches(1.72), Inches(3.75), Inches(0.35),
             size=15, bold=True, color=ACCENT)
    add_text(s, '· README.md：项目说明、快速开始、实测结果\n'
                 '· detect_and_parse.py：检测解析主程序\n'
                 '· requirements.txt：torch、torchvision 等依赖\n'
                 '· examples/ 与 results/：测试图与全部结果图\n'
                 '· data/：数据清单、标注规范与扩展集\n'
                 '· docs/：流程图、代码截图、仓库截图、界面截图\n'
                 '· build_paper.py / build_ppt.py：重建论文与 PPT\n'
                 '· gui_app.py：可视化展示界面',
             Inches(8.68), Inches(2.18), Inches(3.75), Inches(4.05), size=11, color=DARK,
             line_spacing=1.55)

    # ---------- 11 可视化展示界面（新增） ----------
    s = slide_base(prs, '十、可视化展示界面：打开就能用', 11,
                   'Python 桌面 GUI（tkinter）：选择图片 → 一键检测解析 → 切换视图 → 结果自动存入 results/')
    add_image_fit(s, os.path.join(DOCS, 'fig_ui.png'), Inches(0.6), Inches(1.52),
                  Inches(7.55), Inches(4.9))
    add_text(s, '界面实机截图（预览模式：直接读取 results/01_street_suit 的示例结果）',
             Inches(0.6), Inches(6.48), Inches(7.55), Inches(0.3), size=11, color=GRAY)

    ridged_panel(s, Inches(8.28), Inches(1.55), Inches(4.35), Inches(4.9), RGBColor(0xEE, 0xF6, 0xF4))
    add_text(s, '三步使用（Windows / macOS / Linux）', Inches(8.53), Inches(1.72),
             Inches(3.9), Inches(0.35), size=13.5, bold=True, color=ACCENT)
    add_steps(s, [
        ('安装依赖（首次一次）', 'pip install -r requirements.txt'),
        ('启动界面', 'python gui_app.py'),
        ('选图 → 开始检测解析 → 切换视图', '「选择图片」→「开始检测与解析」→ 下拉框切换 融合结果 / 四宫格对比 / 衣着掩码'),
    ], Inches(8.53), Inches(2.18), Inches(3.9), Inches(2.0), size=12, spacing=1.3)

    add_text(s, '· 结果自动保存到 results/，状态栏显示类别、置信度、衣着占比与耗时\n'
                 '· 首次运行自动下载权重（约 390 MB）；有 GPU 自动加速，无显卡用 CPU\n'
                 '· 只看界面：python gui_app.py --preview（读取现有结果图，免推理）',
             Inches(8.53), Inches(4.18), Inches(3.9), Inches(2.0), size=10.8, color=DARK,
             line_spacing=1.42)

    # ---------- 12 不足、改进与总结（合并原不足 + 总结） ----------
    s = slide_base(prs, '十一、不足、改进方向与总结', 12, '把“能演示”升级为“能使用”的距离')
    ridged_panel(s, Inches(0.7), Inches(1.65), Inches(6.35), Inches(4.72), RGBColor(0xFF, 0xF2, 0xF2))
    add_text(s, '不足与改进（一一对应）', Inches(1.0), Inches(1.82), Inches(5.6), Inches(0.35),
             size=15, bold=True, color=RED)
    add_text(s, '① 语义粒度不足：VOC 只分“人 / 背景”，无法输出上衣、裤、鞋\n'
                 '      → 换 LIP / ATR / CIHP 训练的解析模型（SCHP、Graphonomy）\n\n'
                 '② 后处理残留：02 胸口肤色、05 包；03 下摆漏检属掩码限制\n'
                 '      → 引入更细的皮肤分割 / 人体解析先验\n\n'
                 '③ 边界粗糙：输出步长 8，边缘有 1～3 像素抖动\n'
                 '      → 引入边缘细化 / CRF 后处理\n\n'
                 '④ 多人遮挡：VOC 模型易产生粘连掩码（未纳入多人测试图）\n'
                 '      → 用 Mask R-CNN 实例掩码区分每个人，再逐人解析',
             Inches(1.0), Inches(2.28), Inches(5.75), Inches(3.95), size=12.5, color=DARK,
             line_spacing=1.4)

    ridged_panel(s, Inches(7.3), Inches(1.65), Inches(5.3), Inches(4.72), RGBColor(0xEE, 0xF6, 0xF4))
    add_text(s, '总结与体会', Inches(7.6), Inches(1.82), Inches(4.6), Inches(0.35),
             size=15, bold=True, color=ACCENT)
    add_text(s, '做了什么：Faster R-CNN 回答“衣服在哪里”，DeepLabV3 回答“哪些像素属于人”，'
                 '再经头肩裁切与纹理感知肤色过滤收缩为衣着，最后以“框 + 半透明掩码 + 轮廓”完成可视化。'
                 '6 张图实测人物置信度 ≥0.98，纯 CPU 平均 5.4 s/张。',
             Inches(7.6), Inches(2.26), Inches(4.72), Inches(1.55), size=11.8, color=DARK,
             line_spacing=1.4)
    add_text(s, '体会最深：通用视觉模型知道“这是一个人”，却不知道“这是西装外套配黑色连衣裙”。'
                 '从演示走向工具，必须引入领域数据集与细标签体系。',
             Inches(7.6), Inches(3.9), Inches(4.72), Inches(1.15), size=11.8, color=DARK,
             line_spacing=1.4)
    add_text(s, '交付物：课程论文 Word（4 图 3 表、11 篇文献）· 答辩 PPT（13 页）'
                 '· GitHub 公开仓库 · 可视化界面 gui_app.py',
             Inches(7.6), Inches(5.22), Inches(4.72), Inches(0.95), size=10.3, color=GRAY,
             line_spacing=1.35)
    add_text(s, '谢谢各位老师，请批评指正。', Inches(0.7), Inches(6.46), Inches(8), Inches(0.36),
             size=15, bold=True, color=ACCENT)

    # ---------- 13 附录：队伍分工 ----------
    s = slide_base(prs, '附录：队伍分工', 13,
                   '按“代码实现—调研写作—数据与展示”三条线推进，三人合计投入 65 小时')
    cards = [
        ('检测与分割实现', '史博磊', '22 小时', RGBColor(0xEE, 0xF6, 0xF4), ACCENT),
        ('调研与论文写作', '孙世全', '21 小时', RGBColor(0xEE, 0xF6, 0xF4), ACCENT),
        ('数据与可视化展示', '匡宇', '22 小时', RGBColor(0xEE, 0xF6, 0xF4), ACCENT),
    ]
    for i, (role, name, hours, fill, hc) in enumerate(cards):
        x = 0.74 + i * 4.05
        ridged_panel(s, Inches(x), Inches(1.72), Inches(3.72), Inches(1.16), fill)
        add_text(s, role, Inches(x + 0.22), Inches(1.82), Inches(3.3), Inches(0.26),
                 size=10.8, color=GRAY)
        add_text(s, name + '    ' + hours, Inches(x + 0.22), Inches(2.12), Inches(3.3), Inches(0.5),
                 size=20, bold=True, color=hc)
    team_rows = [
        ['成员', '具体分工', '主要产出', '分项投入（小时）', '共计'],
        ['史博磊', '检测与分割代码实现（detect_and_parse.py）\n头肩裁切 / 纹理过滤调参；实测与代码整理',
         'detect_and_parse.py\n6 张实测图结果', '代码 9 · 调参 7\n实测整理 4 · 答辩 2', '22 小时'],
        ['孙世全', '选题调研与资料梳理；论文撰写与排版\n参考文献整理与核查；答辩准备',
         '课程论文 Word\n4 图 3 表 · 11 篇文献', '调研 5 · 论文 11\n文献 3 · 答辩 2', '21 小时'],
        ['匡宇', '测试图收集与数据整理；结果可视化\n答辩 PPT 制作；GitHub 仓库与提交包维护',
         'results/ 与可视化界面\n答辩 PPT · README / 提交包', '数据 6 · 可视化 6\nPPT 7 · 仓库 3', '22 小时'],
    ]
    add_table(s, team_rows, Inches(0.72), Inches(3.1), Inches(11.9), Inches(3.05),
              col_widths=[1.05, 4.35, 3.05, 2.35, 1.1], font_size=9.6, header_size=10.0)
    add_text(s, '三人合计投入 65 小时 ｜ 每人 21～22 小时，分工各有侧重',
             Inches(0.72), Inches(6.28), Inches(11.6), Inches(0.35),
             size=11.5, color=GRAY, align=PP_ALIGN.CENTER)

    # 每页讲稿（控制在 6–10 分钟）
    notes = [
        '开场：各位老师好，我们小组做的是课件第 3 章的目标检测与服装解析。'
        '题目叫“基于预训练模型的时尚图像服装检测与解析演示系统”，一句话概括就是：输入一张时尚图片，'
        '输出带检测框和服装分割掩码的图，并配了一个可以直接操作的图形界面。约 30 秒。',
        '这一页说明选题为什么对得上课程：第 3 章讲服装检测和服装解析，课件里正好给了 Faster R-CNN 和 DeepLabV3 的调用示例；'
        '背景对应讲义 1.4，设计、生产、零售、消费者四个环节都需要“看得见、分得清”。四项交付——论文、PPT、仓库、代码都已完成。约 45 秒。',
        '技术这两页是重点也是老师可能追问的地方。检测侧讲清 RPN、RoI 对齐、检测头、多任务损失；'
        '分割侧讲全卷积、空洞卷积、ASPP。重点强调：VOC 只有 person 一类，所以直接拿它当服装掩码不行，'
        '这是后面后处理的动机。约 60 秒。',
        '流程一句话：一张图进来，两路并行，最后在可视化层汇合。四个节点分别是预处理、检测、解析、融合。约 35 秒。',
        '数据准备分五步：收集 6 张不同场景的时尚演示图；清洗整理成统一命名和格式；人工打标分两种——LabelImg 画矩形框标 person 和 handbag，'
        'LabelMe 沿衣物边缘画多边形标上衣、下装、鞋、包；再转成 VOC/COCO 和掩码 PNG；最后 6 张全部作为演示测试集。'
        '为了把数据规模扩到几百张，我们还整理了 300 张扩展数据集图片，共 46 类、2449 个框，数据集合计 306 张；'
        '标注已经按统一规范转换成 COCO 格式。零训练推理，标注规范主要用于测试集整理和人工核对。约 50 秒。',
        '这一页放代码，突出两个工程细节：分割输入必须按 ImageNet 均值方差标准化；'
        '服装区域后处理先按头肩轮廓整块去掉头部，再对肤色候选做局部纹理判断，保留带纹理的同色系衣物，最后做连通域筛选和形态学清理。约 45 秒。',
        '实验环境说明用纯 CPU，是为了任何人拿到都能复现，有显卡把 device 设成 cuda 就行。'
        '测试集 6 张、4 类场景。指标都是本机真跑的，没有编：人物置信度 0.979 到 0.999，平均每张 5.4 秒。约 40 秒。',
        '这页看四宫格：检测框准、分割边界连续，融合后白西装、黑裙和黑鞋被完整覆盖，脸、头发和腿没被涂色。头肩裁切加纹理感知的肤色过滤达到了设计目的。约 35 秒。',
        '这页横向比 6 张：01 到 06，其中 04、05、06 还检出了蓝色 handbag 框。六张衣着占比在 0.439 到 0.874 之间，06 最高、04 和 01 次之，03 下摆漏检是模型掩码范围限制。效果四条：检测稳定、解析视觉可用、流程可复现、可扩展。约 40 秒。',
        '这一页是 GitHub 仓库截图，仓库已经公开，main 分支。README、可运行代码、requirements、examples、results、data、docs 都在里面，'
        '老师可以直接按 README 的快速开始复现。约 30 秒。',
        '这是我们新增的可视化界面，用 Python 自带的 tkinter 写，不用装额外界面库。三步：装依赖、运行 python gui_app.py、选图点开始。'
        '可以切换融合结果、四宫格对比、衣着掩码三种视图，结果自动保存到 results，底部状态栏显示置信度、衣着占比和耗时。约 45 秒。',
        '最后讲不足和改进，一一对应：语义粒度不够就换 LIP/ATR 领域模型；后处理残留就引入更细的皮肤分割或人体解析先验；边界粗糙就加边缘细化；'
        '多人遮挡就换 Mask R-CNN。总结一句话：通用模型知道“这是一个人”，但不知道“这是西装外套配黑色连衣裙”，所以领域数据集和细标签体系是必须的。'
        '谢谢老师，请批评指正。约 60 秒。',
        '最后补充一下队伍分工。史博磊负责检测和分割代码实现、头肩裁切与纹理感知肤色过滤调参以及实测和代码整理，共 22 小时；'
        '孙世全负责选题调研、论文撰写排版和参考文献整理，共 21 小时；'
        '匡宇负责测试图和数据整理、结果可视化、答辩 PPT 以及仓库和提交包维护，共 22 小时。'
        '三个人合计 65 小时，每人 21 到 22 小时，分工各有侧重，时间投入基本均衡。约 45 秒。',
    ]
    for slide, text in zip(prs.slides, notes):
        slide.notes_slide.notes_text_frame.text = text

    out = os.path.join(BASE, '时尚智能-答辩PPT.pptx')
    if len(sys.argv) > 1:
        out = sys.argv[1]
    prs.save(out)
    print('已保存：', out, '页数：', len(prs.slides))


if __name__ == '__main__':
    build()