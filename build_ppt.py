# -*- coding: utf-8 -*-
"""生成 13 页答辩 PPT（可读性优先版，与在线画布保持同一套文案与版式）。"""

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
    add_text(s, title, 66, 29, 820, 42, size=29, bold=True, line_spacing=1.15)
    add_text(s, subtitle, 66, 76, 840, 26, size=16.5, color=GRAY, line_spacing=1.2)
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
    add_lines(s, ['基于预训练模型的', '时尚图像服装检测与解析演示系统'],
              72, 88, 840, 130, size=37, color=WHITE, bold=True, spacing=1.25, after=0)
    rect(s, 72, 286, 108, 4, ACCENT)
    add_text(s, 'Faster R-CNN 目标检测  +  DeepLabV3 语义分割  +  头肩裁切 / 纹理感知肤色过滤',
             72, 306, 850, 36, size=18, color=GRAY)
    add_text(s, '史博磊    孙世全    匡宇', 72, 368, 600, 38, size=21, bold=True)
    add_text(s, '计算机与人工智能学院        2026 年 12 月', 72, 414, 600, 32,
             size=17, color=GRAY)

    # 2 选题背景与课程对应
    s = header(prs, '一、选题背景与课程对应',
               '课程第 3 章讲了两件事，我们把这套流程做成了一个能演示的系统。', 2)
    panel(s, 50, 112, 860, 54)
    add_text(s, '研究背景：设计、生产、零售和消费者，都需要先把服装“看得见、分得清”。',
             70, 124, 820, 34, size=18, bold=True)
    panel(s, 50, 186, 420, 232)
    add_text(s, '课程第 3 章讲了什么', 72, 200, 376, 32, size=20, bold=True, color=ACCENT)
    add_lines(s, ['• 服装检测：用边界框定位服饰',
                  '• 服装解析：像素级区分服装与配件',
                  '• 课件给出了 Faster R-CNN 和 DeepLabV3 的调用示例'],
              72, 242, 376, 165, size=17.5, spacing=1.45, after=10)
    panel(s, 490, 186, 420, 232, WARM)
    add_text(s, '我们做了什么', 512, 200, 376, 32, size=20, bold=True, color=ORANGE)
    add_lines(s, ['• 检测：Faster R-CNN 输出框、类别和置信度',
                  '• 解析：DeepLabV3 分出 person，再做服装区域后处理',
                  '• 融合：框 + 半透明掩码 + 轮廓，并配可视化界面'],
              512, 242, 376, 165, size=17.5, spacing=1.45, after=10)
    add_text(s, '课程要求：课程论文、答辩 PPT、公开仓库和可运行代码，全部完成。',
             54, 442, 852, 32, size=18, bold=True, color=ACCENT)

    # 3 相关技术
    s = header(prs, '二、相关技术：两条预训练流水线',
               '都直接使用现成权重做推理，不需要重新训练。', 3)
    panel(s, 50, 114, 420, 342)
    add_text(s, 'Faster R-CNN：检测框在哪', 72, 128, 376, 34, size=20.5, bold=True, color=ACCENT)
    add_lines(s, ['• 主干：ResNet-50 + FPN',
                  '• RPN：铺多尺度锚框，修正候选框',
                  '• RoI 对齐：统一候选区域尺寸',
                  '• 检测头：分类 + 边界框回归',
                  '• 只保留 person、handbag 等 6 个相关类别'],
              72, 174, 376, 270, size=17.5, spacing=1.45, after=10)
    panel(s, 490, 114, 420, 342, WARM)
    add_text(s, 'DeepLabV3：每个像素是什么', 512, 128, 376, 34, size=20.5, bold=True, color=ORANGE)
    add_lines(s, ['• 全卷积：输出同尺寸的类别图',
                  '• 空洞卷积：扩大感受野，不增加参数',
                  '• ASPP：并行卷积捕捉多尺度上下文',
                  '• 输出 21 类，但只有 person 与人体有关',
                  '• 所以还需要继续做“服装区域后处理”'],
              512, 174, 376, 270, size=17.5, spacing=1.45, after=10)
    add_text(s, '一句话：检测回答“衣服在哪里”，分割先回答“哪些像素是人”。',
             54, 464, 852, 28, size=18, bold=True, color=ACCENT)

    # 4 系统总体流程
    s = header(prs, '三、系统总体流程',
               '一张图片进来，两条支路并行，最后在可视化层汇合。', 4)
    img(s, os.path.join(DOCS, 'fig_flow.png'), 48, 116, 444, 371)
    add_text(s, '四个关键节点', 538, 114, 372, 34, size=20, bold=True, color=ACCENT)
    steps = [
        ('1  统一预处理', 'RGB + ToTensor；分割支路另做标准化'),
        ('2  检测支路', 'Faster R-CNN 输出检测框和置信度'),
        ('3  解析支路', 'DeepLabV3 取 person，再头肩裁切和纹理过滤'),
        ('4  融合输出', '检测框 + 半透明掩码 + 轮廓，一张结果图'),
    ]
    y = 152
    for name, detail in steps:
        panel(s, 536, y, 376, 72)
        add_text(s, name, 552, y + 7, 344, 26, size=18, bold=True, color=ACCENT, line_spacing=1.15)
        add_text(s, detail, 552, y + 37, 344, 26, size=16, line_spacing=1.15)
        y += 82

    # 5 数据准备与打标流程
    s = header(prs, '四、数据准备与打标流程',
               '数据集一共 306 张：6 张自采演示图 + 300 张扩展集，全部零训练推理。', 5)
    img(s, os.path.join(DOCS, 'fig_data.png'), 50, 108, 860, 198)
    panel(s, 50, 322, 420, 138)
    add_text(s, '怎么打标', 72, 334, 376, 30, size=19.5, bold=True, color=ACCENT)
    add_lines(s, ['• 检测框：LabelImg 拉框，标 person / handbag',
                  '• 服饰多边形：LabelMe 沿衣物边缘描点',
                  '• 质检：由另一名成员交叉互查'],
              72, 370, 376, 82, size=16.5, spacing=1.32, after=4)
    panel(s, 490, 322, 420, 138, WARM)
    add_text(s, '数据集组成', 512, 334, 376, 30, size=19.5, bold=True, color=ORANGE)
    add_lines(s, ['• 6 张自采图：4 类场景，作为演示测试集',
                  '• 300 张扩展集：46 类、2449 个框，COCO 格式',
                  '• 实测指标只看这 6 张自采图'],
              512, 370, 376, 82, size=16.5, spacing=1.32, after=4)
    add_text(s, '扩展集用于扩大规模和后续训练，本次不参与训练。',
             54, 472, 852, 24, size=16.5, color=GRAY)

    # 6 关键实现（代码）
    s = header(prs, '五、关键实现（代码）',
               '完整代码在仓库 detect_and_parse.py，这里看两个关键细节。', 6)
    img(s, os.path.join(DOCS, 'fig_code.png'), 90, 112, 780, 238)
    panel(s, 50, 366, 420, 104)
    add_text(s, '① 分割输入要标准化', 72, 378, 376, 30, size=19, bold=True, color=ACCENT)
    add_text(s, '按 ImageNet 的均值和方差处理，否则特征统计失配、结果退化。',
             72, 410, 376, 52, size=16.5, line_spacing=1.3)
    panel(s, 490, 366, 420, 104, WARM)
    add_text(s, '② 服装区域后处理', 512, 378, 376, 30, size=19, bold=True, color=ORANGE)
    add_text(s, '先按头肩轮廓去掉头部，再按局部纹理保留同色系衣物，最后形态学清理。',
             512, 410, 376, 52, size=16.5, line_spacing=1.3)
    add_text(s, '后处理分两步：头肩裁切 → 纹理感知肤色过滤。',
             54, 476, 852, 22, size=16.5, bold=True, color=ACCENT)

    # 7 实验设置与实测指标
    s = header(prs, '六、实验设置与实测指标', '纯 CPU 推理，换一台普通电脑也能复现。', 7)
    panel(s, 50, 112, 420, 340)
    add_text(s, '运行环境', 72, 126, 376, 32, size=20, bold=True, color=ACCENT)
    add_lines(s, ['• CPU：AMD Ryzen 9 7940HX，16 核 32 线程',
                  '• 内存 16 GB，Python 3.13',
                  '• PyTorch 2.15.0+cpu / torchvision 0.29.2+cpu',
                  '• 权重：Faster R-CNN（COCO）、DeepLabV3（VOC）',
                  '• 测试集：6 张图，覆盖 4 类场景'],
              72, 168, 376, 275, size=17, spacing=1.45, after=10)
    panel(s, 490, 112, 420, 340, WARM)
    add_text(s, '实测指标（真实运行）', 512, 126, 376, 32, size=20, bold=True, color=ORANGE)
    add_lines(s, ['• 人物检测置信度：0.979～0.999',
                  '• 手提包：04、05、06 均检出（05 两个）',
                  '• 单图耗时：1.57～13.34 s，平均 5.4 s',
                  '• 衣着占比：0.439～0.874',
                  '• 06 最高 0.874，03 最低 0.439'],
              512, 168, 376, 275, size=17.5, spacing=1.45, after=10)
    add_text(s, '耗时与分辨率近似成正比，1152×2048 的秀场图最慢。',
             54, 466, 852, 26, size=17, color=GRAY)

    # 8 结果展示（一）
    s = header(prs, '七、结果展示（一）：单图四种视图',
               '以 01 号街头西装图为例，看原图、检测、分割、融合四个视图。', 8)
    img(s, os.path.join(RESULTS, '01_street_suit_panel.jpg'), 86, 112, 251, 376)
    add_text(s, '看什么', 380, 116, 520, 32, size=20, bold=True, color=ACCENT)
    add_lines(s, ['(b) 检测：person 置信度 1.00，框贴合人体外接矩形。',
                  '(c) 分割：紫色区域是 person，边界连续、没有碎片。',
                  '(d) 融合：白西装、黑裙和黑鞋被橙色掩码完整覆盖，脸部、头发和腿没有被涂色。'],
              380, 158, 520, 195, size=18, spacing=1.48, after=14)
    panel(s, 374, 366, 524, 98, WARM)
    add_text(s, '结论：头肩裁切 + 纹理感知肤色过滤，确实把脸和腿去掉了。',
             394, 381, 484, 70, size=19.5, bold=True, color=ORANGE, line_spacing=1.35)

    # 9 结果展示（二）
    s = header(prs, '八、结果展示（二）：六图对比与效果分析',
               '01～06 六张图放在一起，看不同场景下的稳定性。', 9)
    img(s, os.path.join(DOCS, 'fig_six_row.png'), 50, 108, 860, 208)
    cards = [
        ('检测稳定', ACCENT, '6 张人物全部检出；04、05、06 还检出了蓝色 handbag 框。', LIGHT),
        ('解析可用', ORANGE, '衣着占比 0.439～0.874；03 下摆漏检是掩码范围限制。', WARM),
        ('流程可复现', ACCENT, '一条命令出结果；权重首次自动下载，之后走本地缓存。', LIGHT),
    ]
    x = 50
    for head, color, body, fill in cards:
        panel(s, x, 336, 276, 140, fill)
        add_text(s, head, x + 18, 350, 240, 30, size=19, bold=True, color=color)
        add_text(s, body, x + 18, 386, 240, 80, size=16.5, line_spacing=1.42)
        x += 292

    # 10 GitHub 公开仓库
    s = header(prs, '九、GitHub 公开仓库',
               '代码、数据、结果和文档全部开源，老师可以直接打开。', 10)
    img(s, os.path.join(DOCS, 'repo_github.png'), 50, 116, 520, 292)
    add_text(s, 'github.com/suibinlan231545/-  ·  main 分支  ·  Public',
             50, 418, 520, 26, size=15.5, color=GRAY)
    add_text(s, 'README、代码、依赖、示例图和结果图均已齐备。',
             50, 450, 520, 28, size=16.5, bold=True, color=ACCENT)
    panel(s, 600, 112, 310, 370)
    add_text(s, '仓库里有什么', 620, 126, 272, 30, size=20, bold=True, color=ACCENT)
    add_lines(s, ['• README：说明与复现步骤',
                  '• detect_and_parse.py：主程序',
                  '• gui_app.py：可视化界面',
                  '• examples/、results/：图片与结果',
                  '• data/：300 张扩展数据集',
                  '• docs/：流程图与截图',
                  '• build_*.py：文档生成脚本'],
              620, 166, 272, 300, size=16.5, spacing=1.38, after=8)
    add_text(s, '按 README 的快速开始即可复现。',
             54, 476, 470, 22, size=16.5, color=GRAY)

    # 11 可视化展示界面
    s = header(prs, '十、可视化展示界面：打开就能用',
               'Python 桌面界面：选图、一键检测、切换三种视图。', 11)
    img(s, os.path.join(DOCS, 'fig_ui.png'), 46, 112, 530, 340)
    add_text(s, '界面截图：01 号示例图的融合结果，状态栏显示衣着占比 0.682、耗时 3.06 s。',
             46, 460, 545, 24, size=15, color=GRAY)
    add_text(s, '三步使用', 600, 114, 310, 30, size=19.5, bold=True, color=ACCENT)
    add_lines(s, ['① 装依赖：pip install -r requirements.txt',
                  '② 启动：python gui_app.py（或双击 bat）',
                  '③ 选图 → 开始检测 → 切换视图'],
              600, 152, 310, 136, size=16.5, spacing=1.4, after=8)
    panel(s, 596, 294, 314, 176, WARM)
    add_text(s, '界面里能看到', 614, 308, 278, 28, size=18.5, bold=True, color=ORANGE)
    add_lines(s, ['• 融合结果 / 四宫格 / 衣着掩码',
                  '• 置信度、衣着占比、耗时',
                  '• 结果自动保存到 results/',
                  '• --preview 免推理看界面'],
              614, 342, 278, 120, size=16.5, spacing=1.32, after=4)

    # 12 不足、改进方向与总结
    s = header(prs, '十一、不足、改进方向与总结',
               '能演示，离“能直接使用”还有四步。', 12)
    add_text(s, '不足与改进', 50, 112, 430, 32, size=20, bold=True, color=ACCENT)
    add_lines(s, ['① 语义粒度不足：只分人 / 背景 → 换 LIP、ATR 解析模型',
                  '② 后处理残留：02 胸口肤色、05 包、03 下摆 → 引入人体解析先验',
                  '③ 边界抖动 1～3 像素 → 边缘细化 / CRF 后处理',
                  '④ 多人遮挡会粘连 → 换 Mask R-CNN 实例掩码'],
              50, 154, 436, 310, size=17, spacing=1.48, after=12)
    panel(s, 510, 112, 400, 346)
    add_text(s, '总结与体会', 532, 126, 356, 30, size=20, bold=True, color=ACCENT)
    add_lines(s, ['做了什么：Faster R-CNN 找框，DeepLabV3 找 person，再用头肩裁切和纹理过滤得到衣着区域。',
                  '实测：人物置信度 ≥0.98，纯 CPU 平均 5.4 s/张；交付论文、PPT、仓库和界面。',
                  '体会：通用模型知道“这是一个人”，却不知道“这是西装配连衣裙”。'],
              532, 168, 356, 275, size=17, spacing=1.5, after=12)
    add_text(s, '谢谢各位老师，请批评指正。', 50, 464, 440, 30,
             size=20, bold=True, color=ACCENT)

    # 13 附录：队伍分工
    s = header(prs, '附录：队伍分工', '三条线并行推进，三人合计投入 65 小时。', 13)
    people = [
        ('检测与分割实现', '史博磊', '22 小时',
         '检测与分割代码实现；头肩裁切与纹理感知肤色过滤调参；实测与代码整理。', ACCENT, LIGHT),
        ('调研与论文写作', '孙世全', '21 小时',
         '选题调研；课程论文撰写与排版；参考文献整理。', ORANGE, WARM),
        ('数据与可视化展示', '匡宇', '22 小时',
         '测试图与数据整理；结果可视化；答辩 PPT 与仓库维护。', ACCENT, LIGHT),
    ]
    x = 50
    for role, name, hours, work, color, fill in people:
        panel(s, x, 114, 276, 120, fill)
        add_text(s, role, x + 18, 126, 240, 24, size=16.5, bold=True, color=color,
                 align=PP_ALIGN.CENTER)
        add_text(s, name, x + 18, 154, 240, 34, size=24, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, hours, x + 18, 190, 240, 36, size=27, bold=True, color=color,
                 align=PP_ALIGN.CENTER)
        panel(s, x, 248, 276, 184, WHITE)
        add_text(s, work, x + 18, 264, 240, 154, size=17, line_spacing=1.45)
        x += 292
    add_text(s, '每人 21～22 小时，分工各有侧重，时间投入基本均衡。',
             54, 462, 852, 30, size=19, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

    # 每页讲稿（可照读，约 9 分钟）
    notes = [
        '开场：各位老师好，我们小组做的是课程第 3 章的目标检测与服装解析。题目是《基于预训练模型的时尚图像服装检测与解析演示系统》。一句话说，就是输入一张时尚图片，输出检测框和衣着区域掩码，并且配了一个可以直接操作的桌面界面。我们组的三位成员是史博磊、孙世全和匡宇。约 30 秒。',
        '先说为什么选这个题目。课程第 3 章正好讲服装检测和服装解析，课件里也给了 Faster R-CNN 和 DeepLabV3 的调用示例。我们做的是检测加解析的演示系统：检测输出框和类别，解析输出衣着掩码，再把两者叠到一张图上。课程要求的论文、PPT、仓库和代码四项交付，我们都已经完成。约 45 秒。',
        '技术这一页记两个模型。检测侧是 Faster R-CNN：ResNet-50 加 FPN 做主干，RPN 生成候选框，RoI 对齐统一尺寸，检测头做分类和回归；我们只保留 person、handbag 等六类相关目标。分割侧是 DeepLabV3：用空洞卷积和 ASPP 扩大感受野，输出 VOC 的 21 个通道，但其中只有 person 和人有关，分不出上衣、裤子、裙子，所以后面必须做服装区域后处理。约 60 秒。',
        '流程可以概括成一句话：一张图进来，两路并行，最后汇合。第一步统一预处理，分割支路额外做 ImageNet 标准化；第二步 Faster R-CNN 输出检测框；第三步 DeepLabV3 先得到 person 区域，再做头肩裁切和纹理感知肤色过滤，收缩成衣着掩码；最后把框、半透明掩码和轮廓叠在一起，输出一张结果图。约 35 秒。',
        '这一页是数据准备。数据集一共 306 张，包括 6 张自采演示图和 300 张扩展集图片，覆盖街头、秀场、室内和棚拍四类场景。6 张自采图用 LabelImg 拉检测框、LabelMe 描服饰多边形，并由另一名成员交叉质检，全部作为演示测试集。300 张扩展集是 46 类、2449 个框的公开标注数据，统一转成 COCO 格式，用在数据规模和后续训练准备上；论文和 PPT 的实测指标只看那 6 张自采图。约 50 秒。',
        '这页看两段关键代码。第一，分割输入必须按 ImageNet 的均值和方差做标准化，否则和预训练时的特征统计对不上，分割会明显变差。第二是服装区域后处理：DeepLabV3 的 person 包含整具身体，我们先按头肩宽度轮廓把头部整块去掉，再对肤色候选做局部纹理判断，保留带纹理的同色系衣物、去掉平滑皮肤，最后做连通域筛选和形态学清理。完整代码在仓库的 detect_and_parse.py。约 45 秒。',
        '实验环境用纯 CPU，是为了任何人拿到都能复现。测试集是 6 张自采图，覆盖四类场景。指标都是本机真实运行得到的：人物检测置信度 0.979 到 0.999；04、05、06 三张图检出了手提包，05 号检出两个；单图耗时 1.57 到 13.34 秒，平均 5.4 秒，和分辨率基本成正比；衣着像素占 person 的比例在 0.439 到 0.874 之间，06 号最高，03 号最低。约 40 秒。',
        '先看 01 号图的四宫格。左上是原图；右上是检测结果，person 置信度 1.00，框把人体外接矩形贴得比较准；左下是分割结果，紫色区域是 person，边界连续、没有明显碎片；右下是融合结果，白西装、黑裙和黑鞋都被橙色掩码完整覆盖，而脸部、头发和腿没有被涂色。头肩裁切加纹理感知肤色过滤达到了设计目的。约 35 秒。',
        '这一页把 01 到 06 六张图横着排在一起。检测方面，六张人物全部检出，04、05、06 还检出了蓝色 handbag 框。解析方面，六张图的衣着占比在 0.439 到 0.874 之间：06 号黑色套装最高，0.874；04 号波点长裙 0.830；01 号 0.682；03 号亮片礼服最低，0.439。03 号上半身覆盖正常，但下摆漏检，是 DeepLabV3 的 person 掩码本身只到裙身上半，后处理补不回来。整体看，检测稳定、解析结果视觉可用、流程可复现。约 40 秒。',
        '这一页是 GitHub 公开仓库，仓库地址在页面上，main 分支，老师不需要申请权限就能打开。README、检测解析主程序、可视化界面 gui_app.py、requirements、examples、results、data、docs 和文档生成脚本都已经同步。老师按 README 的快速开始就能复现。约 30 秒。',
        '这是我们新增的可视化界面，用 Python 自带的 tkinter 写，不需要额外装界面库。三步使用：先装依赖，再运行 python gui_app.py，Windows 也可以直接双击启动界面.bat；然后选图，点开始检测与解析，结果出来后可以在下拉框切换融合结果、四宫格对比和衣着掩码三种视图。结果自动保存到 results，底部状态栏显示置信度、衣着占比和耗时；截图里是 01 号示例图，衣着占比 0.682，总耗时 3.06 秒。只想看界面时可以加 --preview，直接读取已有结果图。约 45 秒。',
        '最后说不足和改进，一条一条对应。第一，语义粒度不够，VOC 只分人和背景，后续可以换 LIP、ATR 训练的解析模型。第二，后处理仍有残留，02 胸口还有小块肤色，05 手提包被保留，03 下摆漏检是掩码本身没覆盖，后续可以引入更细的皮肤分割或人体解析先验。第三，边界有 1 到 3 像素抖动，可以加边缘细化或 CRF。第四，多人遮挡会粘连，可以换 Mask R-CNN。总结一下：Faster R-CNN 回答衣服在哪里，DeepLabV3 和我们的后处理回答哪些像素属于衣着。6 张图实测人物置信度都在 0.98 以上，纯 CPU 平均每张 5.4 秒。约 60 秒。',
        '最后补充一下队伍分工。史博磊负责检测和分割代码实现、头肩裁切与纹理感知肤色过滤调参以及实测和代码整理，投入 22 小时；孙世全负责选题调研、论文撰写排版和参考文献整理，投入 21 小时；匡宇负责测试图和数据整理、结果可视化、答辩 PPT 和仓库维护，投入 22 小时。三个人合计 65 小时，每人 21 到 22 小时，分工各有侧重，时间投入基本均衡。我的汇报就到这里，谢谢各位老师，请批评指正。约 45 秒。',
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