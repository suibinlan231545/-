# -*- coding: utf-8 -*-
"""生成 12 页答辩 PPT（可读性优先版，与在线画布保持同一套文案与版式）。"""

import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(BASE, 'docs')
RESULTS = os.path.join(BASE, 'results')

W, H = Inches(13.333), Inches(7.5)
ACCENT = RGBColor(0x1F, 0x6F, 0x6B)
DARK = RGBColor(0x22, 0x26, 0x2A)
GRAY = RGBColor(0x5F, 0x66, 0x6D)
LIGHT = RGBColor(0xF3, 0xF6, 0xF5)
WARM = RGBColor(0xFF, 0xF6, 0xEC)
ORANGE = RGBColor(0xC8, 0x6A, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE3, 0xE8, 0xE7)
FONT = '微软雅黑'


def P(x):
    return Inches(x / 72.0)


def add_text(slide, text, x, y, w, h, size=17, bold=False, color=DARK,
             align=PP_ALIGN.LEFT, line_spacing=1.4):
    box = slide.shapes.add_textbox(P(x), P(y), P(w), P(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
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
    r.font.name = FONT
    return box


def add_lines(slide, lines, x, y, w, h, size=17, color=DARK, spacing=1.5,
              after=8, bold=False):
    box = slide.shapes.add_textbox(P(x), P(y), P(w), P(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = spacing
        p.space_after = Pt(after)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT
    return box


def panel(slide, x, y, w, h, fill=LIGHT):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, P(x), P(y), P(w), P(h))
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = BORDER
    box.line.width = Pt(0.75)
    box.shadow.inherit = False
    box.adjustments[0] = 0.06
    return box


def rect(slide, x, y, w, h, fill):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, P(x), P(y), P(w), P(h))
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.fill.background()
    return box


def img(slide, path, x, y, w, h):
    return slide.shapes.add_picture(path, P(x), P(y), P(w), P(h))


def header(prs, title, subtitle, page_no):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 50.4, 36, 6.5, 32, ACCENT)
    add_text(s, title, 66, 29, 850, 42, size=29, bold=True, line_spacing=1.15)
    add_text(s, subtitle, 66, 76, 850, 26, size=16.5, color=GRAY, line_spacing=1.2)
    rect(s, 50.4, 497, 857, 1.4, RGBColor(0xD9, 0xDE, 0xDD))
    add_text(s, f'{page_no:02d}', 860, 499, 48, 24, size=13, color=GRAY,
             align=PP_ALIGN.RIGHT, line_spacing=1.1)
    return s


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H

    # 1 封面
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, 960, 250, ACCENT)
    add_text(s, '《时尚智能：理论、技术及应用》课程项目', 72, 48, 820, 30,
             size=18, color=RGBColor(0xE6, 0xF2, 0xF0))
    add_lines(s, ['基于自训练 18 类检测器的', '时尚图像服装检测与解析系统'],
              72, 88, 850, 130, size=35, color=WHITE, bold=True, spacing=1.25, after=0)
    rect(s, 72, 286, 108, 4, ACCENT)
    add_text(s, '自训练 18 类 Faster R-CNN  +  DeepLabV3 语义分割  +  头肩裁切 / 纹理感知肤色过滤',
             72, 306, 855, 36, size=17, color=GRAY)
    add_text(s, '史博磊    孙世全    匡宇', 72, 368, 600, 38, size=21, bold=True)
    add_text(s, '计算机与人工智能学院        2026 年 12 月', 72, 414, 600, 32,
             size=17, color=GRAY)

    # 2 选题背景与课程对应
    s = header(prs, '一、选题背景与课程对应',
               '课程第 3 章讲服装检测与解析，我们把“自训练检测 + 预训练分割”做成了可运行系统。', 2)
    panel(s, 50, 112, 860, 54)
    add_text(s, '研究背景：设计、生产、零售和消费者，都需要先把服装“看得见、分得清”。',
             70, 124, 820, 34, size=18, bold=True)
    panel(s, 50, 186, 420, 238)
    add_text(s, '课程第 3 章讲了什么', 72, 200, 376, 32, size=20, bold=True, color=ACCENT)
    add_lines(s, ['• 服装检测：用边界框定位服饰',
                  '• 服装解析：像素级区分服装与配饰',
                  '• 课件给出了 Faster R-CNN 和 DeepLabV3 的调用示例'],
              72, 242, 376, 170, size=17, spacing=1.42, after=10)
    panel(s, 490, 186, 420, 238, WARM)
    add_text(s, '我们做了什么', 512, 200, 376, 32, size=20, bold=True, color=ORANGE)
    add_lines(s, ['• 数据：1158 张时尚图，归并为 18 类、4680 框',
                  '• 检测：自己训练 18 类 Faster R-CNN，验证 mAP 0.330',
                  '• 解析与展示：DeepLabV3 后处理 + 界面 + 6 图测试'],
              512, 242, 376, 170, size=17, spacing=1.42, after=10)
    add_text(s, '课程要求：课程论文、答辩 PPT、公开仓库和可运行代码，全部完成。',
             54, 444, 852, 32, size=18, bold=True, color=ACCENT)

    # 3 相关技术
    s = header(prs, '二、相关技术：自训练检测器 + 预训练分割',
               '检测模型由我们自己微调；分割模型沿用 VOC 预训练，再靠后处理收缩到衣着区域。', 3)
    panel(s, 50, 114, 420, 342)
    add_text(s, 'Faster R-CNN：18 类服饰检测（自己训练）', 72, 128, 380, 34, size=19.5, bold=True, color=ACCENT)
    add_lines(s, ['• 主干：MobileNetV3-Large + FPN（8 GB 显存可跑）',
                  '• 初始化：COCO 权重，替换为 18 类 + 背景',
                  '• 两阶段微调：冻结主干 10 轮 → 解冻 4 轮',
                  '• 输出：18 类检测框、类别和置信度'],
              72, 172, 378, 270, size=17, spacing=1.45, after=11)
    panel(s, 490, 114, 420, 342, WARM)
    add_text(s, 'DeepLabV3：像素级人体区域（预训练）', 512, 128, 382, 34, size=19.5, bold=True, color=ORANGE)
    add_lines(s, ['• 空洞卷积 + ASPP：扩大感受野、多尺度上下文',
                  '• VOC 21 类输出，与人体有关的只有 person',
                  '• 头肩裁切 + 纹理感知肤色过滤，收缩为衣着掩码',
                  '• 分割掩码与 18 类检测框在可视化层汇合'],
              512, 172, 376, 270, size=17, spacing=1.45, after=11)
    add_text(s, '一句话：检测器回答“这是什么服饰”，分割后处理回答“哪些像素是衣着”。',
             54, 464, 852, 28, size=17.5, bold=True, color=ACCENT)

    # 4 系统总体流程
    s = header(prs, '三、系统总体流程',
               '一张图片进来，两条支路并行，最后在可视化层汇合。', 4)
    img(s, os.path.join(DOCS, 'fig_flow.png'), 48, 116, 444, 371)
    add_text(s, '四个关键节点', 538, 114, 372, 34, size=20, bold=True, color=ACCENT)
    steps = [
        ('1  统一预处理', 'RGB + ToTensor；分割支路另做标准化'),
        ('2  检测支路', '自训练 18 类 Faster R-CNN 输出 18 类框'),
        ('3  解析支路', 'DeepLabV3 取 person，再头肩裁切和纹理过滤'),
        ('4  融合输出', '18 类框 + 半透明掩码 + 轮廓，一张结果图'),
    ]
    y = 152
    for name, detail in steps:
        panel(s, 536, y, 376, 74)
        add_text(s, name, 552, y + 7, 344, 26, size=18, bold=True, color=ACCENT, line_spacing=1.15)
        add_text(s, detail, 552, y + 37, 344, 32, size=16, line_spacing=1.15)
        y += 84

    # 5 数据准备
    s = header(prs, '四、数据准备与类别归并',
               '1158 张 Fashionpedia 验证集 + 6 张演示图 = 1164 张图片池；18 类、4680 个检测框。', 5)
    img(s, os.path.join(DOCS, 'fig_data.png'), 50, 108, 860, 198)
    panel(s, 50, 320, 420, 142)
    add_text(s, '数据怎么来（1158 张）', 72, 332, 376, 30, size=19, bold=True, color=ACCENT)
    add_lines(s, ['• Fashionpedia 验证集，CC BY 4.0 公开许可',
                  '• 原始 46 类归并为 18 个主要服饰/配饰类别',
                  '• 保留 4680 框；按 926 / 116 / 116 划分'],
              72, 366, 376, 92, size=16, spacing=1.34, after=4)
    panel(s, 490, 320, 420, 146, WARM)
    add_text(s, '图片池与演示集', 512, 332, 376, 30, size=19, bold=True, color=ORANGE)
    add_lines(s, ['• 1158 张训练池 + 6 张演示图 = 1164 张，无重复',
                  '• 鞋 1566、上衣 634、连衣裙 508 框最多',
                  '• 连体裤 21、手套 31、围巾 48 框最少',
                  '• 6 张演示图只做最终测试，不参与训练'],
              512, 362, 376, 100, size=15.5, spacing=1.28, after=2)
    add_text(s, '标注继承公开数据，未手工重标；6 张演示图逐张核对。',
             54, 472, 852, 24, size=16, color=GRAY)

    # 6 自训练检测器
    s = header(prs, '五、自训练检测器：两阶段微调',
               '在 RTX 4070 Laptop 8 GB 上从 COCO 权重微调 14 轮，约 13 分钟。', 6)
    panel(s, 50, 112, 420, 340)
    add_text(s, '怎么训练', 72, 126, 376, 32, size=20, bold=True, color=ACCENT)
    add_lines(s, ['• 输入短边 640、长边 ≤960；批大小 4，混合精度',
                  '• 阶段一（10 轮）：冻结主干，lr 0.002，训练 RPN 与检测头',
                  '• 阶段二（4 轮）：解冻主干、冻结 BN，lr 3e-5 / 2e-4',
                  '• 权重 72.9 MB；训练损失 1.075 → 0.605'],
              72, 170, 378, 270, size=16.5, spacing=1.42, after=9)
    panel(s, 490, 112, 420, 340, WARM)
    add_text(s, '练得怎么样（116 张测试集）', 512, 126, 378, 32, size=20, bold=True, color=ORANGE)
    add_lines(s, ['• 验证集 mAP@0.5：0.330（epoch 14）',
                  '• 独立测试集 mAP@0.5：0.294',
                  '• 较好类别：连衣裙 0.780、裤子 0.704、鞋 0.627',
                  '• 上衣 0.531、包 0.415',
                  '• 连体裤 / 手套 / 手表 AP 为 0'],
              512, 170, 376, 270, size=17, spacing=1.45, after=10)
    add_text(s, '结论：主要服饰类别已能稳定检出；稀有类别受样本量限制，后续需补充数据。',
             54, 466, 852, 28, size=17, bold=True, color=ACCENT)

    # 7 关键实现（代码）
    s = header(prs, '六、关键实现（代码）',
               '完整代码在仓库 detect_and_parse.py：检测加载自训练权重，分割加后处理。', 7)
    img(s, os.path.join(DOCS, 'fig_code.png'), 90, 112, 780, 238)
    panel(s, 50, 366, 420, 104)
    add_text(s, '① 18 类检测', 72, 378, 376, 30, size=19, bold=True, color=ACCENT)
    add_text(s, '加载自训练权重，置信度阈值 0.5，直接输出 18 类英文标签。',
             72, 410, 376, 52, size=16.5, line_spacing=1.3)
    panel(s, 490, 366, 420, 104, WARM)
    add_text(s, '② 分割与后处理', 512, 378, 376, 30, size=19, bold=True, color=ORANGE)
    add_text(s, 'ImageNet 标准化；头肩裁切 → 纹理感知肤色过滤 → 形态学清理。',
             512, 410, 376, 52, size=16.5, line_spacing=1.3)
    add_text(s, '检测框来自自己训练的模型，掩码来自 DeepLabV3 + 规则后处理。',
             54, 476, 852, 22, size=16.5, bold=True, color=ACCENT)

    # 8 实验设置与实测结果（六行结果表）
    s = header(prs, '七、实验设置与实测结果',
               '6 张独立演示图，RTX 4070 Laptop GPU 实测，单图耗时 0.08～0.74 s。', 8)
    cols = [(60, 135, '测试图'), (200, 455, '主要检测结果（置信度）'),
            (665, 95, '衣着占比'), (770, 90, '耗时/s')]
    y = 112
    panel(s, 52, y, 830, 34, ACCENT)
    for x, w, label in cols:
        add_text(s, label, x + 4, y + 5, w - 8, 24, size=16.5, bold=True, color=WHITE)
    rows = [
        ('01 街头西装', 'shoe 0.945 / top 0.712 / dress 0.534', '0.682', '0.50'),
        ('02 街头工装', 'shoe 0.986 / dress 0.780 / pants 0.697', '0.611', '0.20'),
        ('03 秀场礼服', 'dress 0.753 / dress 0.723', '0.439', '0.74'),
        ('04 室内长裙', 'bag 0.947 / dress 0.682', '0.830', '0.08'),
        ('05 街头球衣', 'shoe 0.994 / bag 0.987 / top 0.588 / pants 0.565', '0.522', '0.44'),
        ('06 棚拍套装', 'shoe 0.913 / bag 0.878 / pants 0.848 / top 0.786', '0.874', '0.08'),
    ]
    y = 148
    for i, row in enumerate(rows):
        panel(s, 52, y, 830, 40, WHITE if i % 2 == 0 else LIGHT)
        for (x, w, _), val in zip(cols, row):
            add_text(s, val, x + 4, y + 8, w - 8, 26, size=16.5, color=DARK, line_spacing=1.1)
        y += 42
    panel(s, 50, 424, 410, 56, WARM)
    add_text(s, '平均耗时 0.34 s（GPU）', 68, 431, 374, 24, size=17.5, bold=True, color=ORANGE)
    add_text(s, '01 号图纯 CPU 单图约 1.62 s', 68, 456, 374, 22, size=15.5, color=DARK)
    panel(s, 490, 424, 420, 56)
    add_text(s, '衣着占比 0.439～0.874', 508, 431, 384, 24, size=17.5, bold=True, color=ACCENT)
    add_text(s, '06 最高 0.874；03 礼服最低 0.439', 508, 456, 384, 22, size=15.5, color=DARK)

    # 9 结果展示（一）
    s = header(prs, '八、结果展示（一）：单图四种视图',
               '以 01 号街头西装图为例，看原图、18 类检测、person 分割、融合四个视图。', 9)
    img(s, os.path.join(RESULTS, '01_street_suit_panel.jpg'), 86, 112, 251, 376)
    add_text(s, '看什么', 380, 116, 520, 32, size=20, bold=True, color=ACCENT)
    add_lines(s, ['(a) 原图：街头斑马线，白西装 + 黑裙 + 黑鞋。',
                  '(b) 检测：6 个框——shoe 0.945、top 0.712、dress 0.534 等。',
                  '(c) 分割：紫色区域是 person，覆盖整具身体。',
                  '(d) 融合：衣着被橙色掩码覆盖，脸部、头发和腿未被涂色。'],
              380, 156, 520, 195, size=17.5, spacing=1.42, after=9)
    panel(s, 374, 366, 524, 98, WARM)
    add_text(s, '结论：自训练检测器能分出上衣、连衣裙和鞋，后处理仍能保住衣着区域。',
             394, 380, 484, 70, size=18.5, bold=True, color=ORANGE, line_spacing=1.35)

    # 10 结果展示（二）
    s = header(prs, '九、结果展示（二）：六图对比与效果分析',
               '01～06 六张图放在一起，看 18 类检测和衣着掩码在不同场景下的表现。', 10)
    img(s, os.path.join(DOCS, 'fig_six_row.png'), 50, 108, 860, 208)
    cards = [
        ('检测更细', ACCENT, '6 张图共检出 30 个 18 类框；04、05、06 都检出 bag，05 有 2 个。', LIGHT),
        ('解析可用', ORANGE, '衣着占比 0.439～0.874；06 最高，03 礼服下摆仍漏检。', WARM),
        ('速度更快', ACCENT, 'GPU 单图 0.08～0.74 s、平均 0.34 s；01 号 CPU 约 1.62 s。', LIGHT),
    ]
    x = 50
    for head, color, body, fill in cards:
        panel(s, x, 336, 276, 140, fill)
        add_text(s, head, x + 18, 350, 240, 30, size=19, bold=True, color=color)
        add_text(s, body, x + 18, 386, 240, 80, size=16.5, line_spacing=1.42)
        x += 292

    # 11 开源仓库与可视化界面
    s = header(prs, '十、开源仓库与可视化界面',
               '代码、数据、结果和文档都放在 GitHub；桌面界面选图即可运行。', 11)
    img(s, os.path.join(DOCS, 'repo_github.png'), 50, 112, 400, 225)
    add_text(s, 'github.com/suibinlan231545/-  ·  main 分支  ·  Public',
             50, 342, 420, 24, size=15, color=GRAY)
    add_lines(s, ['• 自训练：train_detector.py / finetune_detector.py',
                  '• 主程序：detect_and_parse.py；界面：gui_app.py',
                  '• 权重：models/fashion_detector_18class.pth'],
              50, 372, 420, 100, size=15, spacing=1.35, after=5)
    img(s, os.path.join(DOCS, 'fig_ui.png'), 500, 112, 410, 263)
    add_text(s, '界面：自训练 18 类，01 号图 6 个目标、耗时 0.50 s。',
             500, 380, 420, 24, size=15, color=GRAY)
    add_lines(s, ['• 三种视图：融合结果 / 四宫格 / 衣着掩码',
                  '• 状态栏：类别、衣着占比、耗时',
                  '• 启动：python gui_app.py（先装依赖）'],
              500, 412, 420, 66, size=15.5, spacing=1.35, after=4)

    # 12 不足、改进方向与总结（含分工）
    s = header(prs, '十一、不足、改进方向与总结',
               '能跑通完整流程，离“直接使用”还有四步。', 12)
    add_text(s, '不足与改进', 50, 112, 430, 32, size=20, bold=True, color=ACCENT)
    add_lines(s, ['① 语义仍不完全对齐：分割只取 person → 换 LIP / ATR 或 Mask R-CNN',
                  '② 稀有类别弱：连体裤 / 手套 / 手表 AP 为 0 → 过采样与数据增强',
                  '③ 后处理残留：02 胸口、05 包、03 下摆 → 引入人体解析先验',
                  '④ 边界与多人遮挡：抖动 1～3 像素、会粘连 → 边缘细化 / 实例掩码'],
              50, 152, 440, 250, size=16, spacing=1.42, after=9)
    panel(s, 510, 112, 400, 278)
    add_text(s, '总结与体会', 532, 126, 356, 30, size=20, bold=True, color=ACCENT)
    add_lines(s, ['做了什么：在 1158 张 18 类数据上自己训练 Faster R-CNN，再配合 DeepLabV3 后处理得到衣着掩码。',
                  '实测：测试集 mAP@0.5 0.294；6 张演示图 GPU 平均 0.34 s/张。',
                  '体会：自训练让检测知道“这是连衣裙还是鞋”；像素级解析还要继续补数据。'],
              532, 164, 356, 212, size=16.5, spacing=1.45, after=10)
    panel(s, 50, 406, 860, 62, WARM)
    add_text(s, '分工：史博磊—数据 / 训练 / 代码；孙世全—调研 / 论文；匡宇—测试 / 可视化 / PPT / 仓库。',
             68, 416, 824, 24, size=15.5, bold=True, color=DARK)
    add_text(s, '谢谢各位老师，请批评指正。', 68, 441, 824, 24, size=16.5, bold=True, color=ORANGE)

    # 每页讲稿（可照读）
    notes = [
        '开场：各位老师好，我们小组做的是课程第 3 章的目标检测与服装解析。我们的题目是《基于自训练 18 类检测器的时尚图像服装检测与解析系统》。一句话说，就是输入一张时尚图片，系统自己训练的检测器会输出上衣、连衣裙、鞋、包等 18 类检测框，分割支路再给出衣着区域掩码，同时配了一个桌面界面。我们组的三位成员是史博磊、孙世全和匡宇。约 30 秒。',
        '先说为什么选这个题目。课程第 3 章讲了服装检测和服装解析，课件里也给了 Faster R-CNN 和 DeepLabV3 的调用示例。这一版我们不再只调用现成模型：数据侧整理了 1158 张时尚图、18 类、4680 个框；检测侧自己训练了 18 类 Faster R-CNN，验证集 mAP@0.5 是 0.330；解析侧保留 DeepLabV3 加后处理，并配了桌面界面和 6 张图测试。课程要求的论文、PPT、仓库和代码四项交付都已经完成。约 45 秒。',
        '这一页记两个模型的分工。检测侧是自己训练的 Faster R-CNN，主干是 MobileNetV3-Large 加 FPN，8 GB 显存就能跑；先加载 COCO 预训练权重，把分类头换成 18 类加背景，然后冻结主干训练 10 轮、解冻主干再训练 4 轮，最后输出 18 类检测框。分割侧仍然是 VOC 预训练的 DeepLabV3，它只分得清 person，所以我们用头肩裁切加纹理感知肤色过滤，把人体区域收缩成衣着掩码。一句话，检测回答“这是什么服饰”，分割后处理回答“哪些像素是衣着”。约 55 秒。',
        '流程可以概括成一句话：一张图进来，两路并行，最后汇合。第一步统一预处理，分割支路额外做 ImageNet 标准化；第二步用自己训练的 18 类 Faster R-CNN 输出检测框；第三步用 DeepLabV3 取 person，再做头肩裁切和纹理感知肤色过滤；最后把 18 类框、半透明掩码和轮廓叠在一起，输出一张结果图。约 35 秒。',
        '这一页是数据准备。图片池一共 1164 张，其中 1158 张是 Fashionpedia 验证集，采用 CC BY 4.0 公开许可；原始有 46 类，我们归并成 18 个主要服饰和配饰类别，保留 4680 个检测框，并按 926、116、116 划分训练、验证和测试集。鞋最多，有 1566 个框；上衣 634 个、连衣裙 508 个；连体裤、手套、围巾比较少。另外 6 张演示图只做最终测试，不参与训练，和 1158 张训练池没有重复。标注继承公开数据，我们没有手工重标，只对 6 张演示图逐张核对。约 50 秒。',
        '这一页讲检测器自己怎么训练。在 RTX 4070 Laptop 8 GB 上，输入短边 640、长边不超过 960，批大小 4，开混合精度：第一阶段冻结主干训练 10 轮，学习率 0.002；第二阶段解冻主干、冻结 BN 统计量，再微调 4 轮，主干学习率 3e-5、检测头 2e-4。一共 14 轮，大约 13 分钟，损失从 1.075 降到 0.605。最终验证集 mAP@0.5 是 0.330，116 张独立测试集 mAP@0.5 是 0.294。表现最好的是连衣裙 0.780、裤子 0.704、鞋 0.627、上衣 0.531、包 0.415；连体裤、手套、手表训练框太少，测试 AP 还是 0，这是后面要改进的地方。约 50 秒。',
        '这一页看关键代码。第一，检测支路加载我们自己训练的 18 类权重，置信度阈值取 0.5，直接输出 18 类英文标签，不再过滤 COCO 的 person 和 handbag。第二，分割输入按 ImageNet 的均值和方差标准化，然后做两步后处理：先按头肩宽度轮廓去掉头部，再对肤色候选做局部纹理判断，保留带纹理的同色系衣物，最后做形态学清理。检测框来自自己训练的模型，掩码来自 DeepLabV3 加规则后处理。约 40 秒。',
        '这一页是 6 张演示图的实测结果，都是用自己训练的模型在 GPU 上跑的。01 号图检出 6 个框，包括鞋 0.945、上衣 0.712、连衣裙 0.534，衣着占比 0.682，耗时 0.50 秒；02 号检出鞋、连衣裙和裤子；03 号礼服检出两个连衣裙框，占比 0.439，耗时 0.74 秒；04 号检出包 0.947 和连衣裙 0.682；05 号检出鞋 0.994、包 0.987，还有上衣和裤子；06 号检出鞋、包、裤子和上衣，衣着占比最高 0.874。六张图 GPU 平均 0.34 秒，纯 CPU 跑 01 号图大约 1.62 秒。约 45 秒。',
        '先看 01 号街头西装图的四宫格。左上是原图；右上是检测结果，自己训练的模型检出 6 个框，包括 3 个鞋、2 个上衣和 1 个连衣裙，最高置信度是 shoe 0.945；左下是 DeepLabV3 的分割结果，紫色区域是 person，覆盖整具身体；右下是融合结果，白西装、黑裙和黑鞋被橙色掩码覆盖，脸部、头发和腿基本没有被涂色。说明在换成 18 类检测器之后，原来的头肩裁切和纹理感知肤色过滤仍然能保住衣着区域。约 35 秒。',
        '这一页把 01 到 06 六张图横着排在一起。检测方面，6 张图一共检出 30 个 18 类框；04、05、06 三张含包的图都检出了 bag，其中 05 号有两个；鞋在 01、02、05、06 都稳定检出。解析方面，六张图的衣着占比在 0.439 到 0.874 之间，06 号黑色套装最高，03 号亮片礼服最低；03 号上半身覆盖正常，但下摆漏检，原因是 DeepLabV3 的 person 掩码本身只到裙身上半，后处理补不回来。05 号的手提包也会被当作非皮肤区域留在掩码里。速度方面，GPU 平均 0.34 秒，比旧版的 CPU 推理快很多。约 40 秒。',
        '这一页是 GitHub 公开仓库和桌面界面。仓库地址是 github.com/suibinlan231545/-，main 分支，老师不需要申请权限就能打开；里面已经放好自训练脚本 train_detector.py、finetune_detector.py，主程序 detect_and_parse.py，界面 gui_app.py，1158 张数据说明、训练权重和全部结果图。右边是界面截图，用 Python 自带的 tkinter 写，三步就能用：装依赖、运行 python gui_app.py、选图后点开始检测；结果可以在融合结果、四宫格对比和衣着掩码三种视图之间切换，并自动保存到 results 文件夹。约 40 秒。',
        '最后说不足和改进。第一，语义还是不完全对齐：检测侧有 18 类框，但分割侧只取 person，要真正做到 18 类像素级解析，需要换 LIP、ATR 或 Mask R-CNN。第二，稀有类别弱，连体裤、手套、手表 AP 为 0，需要过采样和数据增强。第三，后处理仍有残留，02 号胸口、05 号包、03 号下摆都是例子，可以引入人体解析先验。第四，边界有一到三像素抖动，多人遮挡会粘连，需要边缘细化或实例掩码。总结一下，我们在 1158 张、18 类数据上自己训练了检测器，验证 mAP 0.330、测试 mAP 0.294，再配合 DeepLabV3 后处理得到衣着掩码；6 张演示图 GPU 平均 0.34 秒。分工上，史博磊负责数据、训练和代码，孙世全负责调研和论文，匡宇负责测试、可视化、PPT 和仓库。我的汇报就到这里，谢谢各位老师。约 60 秒。',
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