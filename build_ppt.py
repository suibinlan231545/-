# -*- coding: utf-8 -*-
"""生成 12 页答辩 PPT。"""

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
        add_text(slide, subtitle, Inches(0.92), Inches(1.08), Inches(11.5), Inches(0.4),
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

    # ---------- 2 选题与课程对应 ----------
    s = slide_base(prs, '一、选题与课程内容的对应关系', 2, '题目直接落在第 3 章“基础时尚智能技术”')
    ridged_panel(s, Inches(0.7), Inches(1.7), Inches(5.9), Inches(4.6))
    add_text(s, '课程侧（第 3 章）', Inches(1.0), Inches(1.9), Inches(5), Inches(0.4),
             size=16, bold=True, color=ACCENT)
    add_bullets(s, [
        ('3.1  服装检测', '基于边界框的检测：一阶段（YOLO / FCOS）、二阶段（R-CNN）'),
        ('3.2  服装解析', '定位并描述所穿服装与配件，是“像素级”抠图与分类，本质上是语义分割的特例'),
        ('课程代码示例', '给出了 Faster R-CNN 与 DeepLabV3 的完整调用示例'),
    ], Inches(1.0), Inches(2.45), Inches(5.3), Inches(3.7), size=15, spacing=1.4)

    ridged_panel(s, Inches(6.9), Inches(1.7), Inches(5.7), Inches(4.6), RGBColor(0xFF, 0xF6, 0xEC))
    add_text(s, '本作业侧（可演示系统）', Inches(7.2), Inches(1.9), Inches(5), Inches(0.4),
             size=16, bold=True, color=RGBColor(0xC8, 0x6A, 0x00))
    add_bullets(s, [
        ('检测：输出框 + 类别 + 置信度', 'Faster R-CNN（ResNet-50 + FPN，COCO 预训练）'),
        ('解析：输出像素级衣着掩码', 'DeepLabV3（ResNet-50 + ASPP，VOC 预训练）'),
        ('融合：一张图看清“在哪 + 是衣服”', '框 + 半透明掩码 + 轮廓三层叠加'),
    ], Inches(7.2), Inches(2.45), Inches(5.1), Inches(3.7), size=15, spacing=1.4,
        bullet_color=RGBColor(0xC8, 0x6A, 0x00))

    add_text(s, '课程要求的四项交付：课程论文 Word、答辩 PPT、GitHub 公开仓库、可运行代码——全部完成',
             Inches(0.7), Inches(6.45), Inches(12), Inches(0.4), size=14, color=GRAY)

    # ---------- 3 研究背景 ----------
    s = slide_base(prs, '二、研究背景：为什么先做检测与解析', 3, '对应讲义 1.4“时尚+智能”的协同发展')
    add_bullets(s, [
        ('设计端', '从海量在线时尚图片中感知趋势，为设计师提供灵感与方向'),
        ('生产端', '通过收集与分析时尚数据实现精准市场定位，提高时尚行业利润'),
        ('零售端', '依据浏览与购买偏好，提供个性化、多样化的商品推荐'),
        ('消费者端', '“如何穿得合适又时尚”，依赖精美的服装搭配与高效的服装检索'),
    ], Inches(0.9), Inches(1.75), Inches(6.4), Inches(4.4), size=17, spacing=1.6)

    ridged_panel(s, Inches(7.6), Inches(1.8), Inches(5.0), Inches(4.4), RGBColor(0xEE, 0xF6, 0xF4))
    add_text(s, '共同的技术底座', Inches(7.95), Inches(2.05), Inches(4), Inches(0.4),
             size=15, bold=True, color=ACCENT)
    add_text(s, '“看得见”  —— 服装检测\n'
                 '回答：这张图里，人和包在哪里？\n\n'
                 '“分得清”  —— 服装解析\n'
                 '回答：这一片像素，属不属于衣服？',
             Inches(7.95), Inches(2.6), Inches(4.3), Inches(2.6),
             size=16, color=DARK, line_spacing=1.5)
    add_text(s, '两者是所有下游任务（属性预测、检索、虚拟试衣）的前置步骤',
             Inches(7.95), Inches(5.3), Inches(4.3), Inches(0.8), size=13, color=GRAY)

    # ---------- 4 相关技术 ----------
    s = slide_base(prs, '三、相关技术：两条预训练流水线', 4, '都是“拿现成权重直接推理”，不涉及训练')
    ridged_panel(s, Inches(0.7), Inches(1.7), Inches(6.0), Inches(4.9), RGBColor(0xFF, 0xF6, 0xEC))
    add_text(s, 'Faster R-CNN（二阶段检测）', Inches(1.0), Inches(1.88), Inches(5.4), Inches(0.4),
             size=16, bold=True, color=RGBColor(0xC8, 0x6A, 0x00))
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
             Inches(7.2), Inches(4.9), Inches(5.1), Inches(0.9), size=13, color=RGBColor(0xB0, 0x3A, 0x3A))
    add_text(s, '→ 这正是后面要做“服装区域后处理”的原因',
             Inches(7.2), Inches(5.6), Inches(5.1), Inches(0.5), size=14, bold=True, color=ACCENT)

    # ---------- 5 系统流程 ----------
    s = slide_base(prs, '四、系统总体流程', 5, '两条支路并行，最后在可视化层汇合')
    add_image_fit(s, os.path.join(DOCS, 'fig_flow.png'), Inches(0.6), Inches(1.5),
                  Inches(7.6), Inches(5.35))
    ridged_panel(s, Inches(8.3), Inches(1.8), Inches(4.4), Inches(4.6))
    add_text(s, '四个关键节点', Inches(8.6), Inches(2.0), Inches(3.9), Inches(0.4),
             size=15, bold=True, color=ACCENT)
    add_text(s, '1  统一预处理：RGB + ToTensor（分割另做 ImageNet 标准化）\n\n'
                 '2  检测支路：Faster R-CNN → 框 + 置信度\n\n'
                 '3  解析支路：DeepLabV3 → person 区域 → 肤色/发色过滤 → 衣着掩码\n\n'
                 '4  融合：框 + 半透明掩码 + 轮廓，输出一张结果图',
             Inches(8.6), Inches(2.45), Inches(3.9), Inches(3.8),
             size=13.5, color=DARK, line_spacing=1.35)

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
             size=14, bold=True, color=RGBColor(0xC8, 0x6A, 0x00))
    add_text(s, 'HSV 肤色区间 ∪ 低亮度发丝区间 → 开运算去噪 → 从 person 掩码中减去。',
             Inches(7.05), Inches(5.7), Inches(5.3), Inches(0.85), size=12.5, color=GRAY)

    # ---------- 7 实验设置 ----------
    s = slide_base(prs, '六、实验设置与数据', 7, '纯 CPU 推理，保证任意电脑可复现')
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
             size=15, bold=True, color=RGBColor(0xC8, 0x6A, 0x00))
    add_text(s, '人物检测置信度：0.979 ～ 0.999\n'
                 '手提包目标：0.959 / 0.976 / 0.979（均可检出）\n'
                 '单图耗时：1.57 ～ 13.34 s，平均 5.4 s\n'
                 '衣着像素占 person 比例：0.027 ～ 0.557',
             Inches(7.2), Inches(2.5), Inches(5.1), Inches(2.6),
             size=15, color=DARK, line_spacing=1.7)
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
                 '(d) 融合：白衣、黑裙、黑鞋被橙色掩码覆盖；脸、手臂、腿未被涂色',
             Inches(8.7), Inches(2.45), Inches(3.8), Inches(3.0),
             size=13.5, color=DARK, line_spacing=1.4)
    add_text(s, '结论：肤色过滤达到了设计目的。',
             Inches(8.7), Inches(5.5), Inches(3.8), Inches(0.5), size=14, bold=True, color=ACCENT)

    # ---------- 9 结果 2 ----------
    s = slide_base(prs, '八、结果展示（二）：六张图横向对比', 9, '不同风格与背景下的稳定性')
    add_image_fit(s, os.path.join(RESULTS, 'gallery_fused.jpg'),
                  Inches(0.5), Inches(1.45), Inches(12.3), Inches(4.85))
    add_text(s, '左上→右下：街头西装、街头工装、秀场礼服、室内长裙、街头球衣、棚拍套装'
                 '（04、06 图中另有蓝色 handbag 框）',
             Inches(0.6), Inches(6.4), Inches(12.2), Inches(0.35), size=12, color=GRAY)

    # ---------- 10 效果分析 ----------
    s = slide_base(prs, '九、效果分析：做到了什么', 10, '三个可复述的结论')
    add_bullets(s, [
        ('检测稳定', '6 张图人物全部以 ≥0.979 置信度检出，无漏检；两张含包图正确检出手提包，'
                     '说明 COCO 特征对“人 + 配饰”组合迁移能力强。'),
        ('解析视觉可用', '01、02、05、06 四图掩码与衣着轮廓重合度高；02 号连体工装衣着占比 0.557（最高），'
                         '因全身被工装覆盖且与背景色差大，边界干净。'),
        ('流程可复现', 'pip install -r requirements.txt 后一条命令出结果；权重首次自动下载（约 160 MB + 230 MB），'
                       '之后走本地缓存。'),
        ('可扩展', 'device=auto 自动选 GPU；加 --score-thresh 可调阈值；make_gallery.py 一键出总览图。'),
    ], Inches(0.9), Inches(1.7), Inches(11.5), Inches(4.9), size=16, spacing=1.5)

    # ---------- 11 不足与改进 ----------
    s = slide_base(prs, '十、不足与改进方向', 11, '把“能演示”升级为“能使用”的差距')
    ridged_panel(s, Inches(0.7), Inches(1.7), Inches(5.9), Inches(4.6), RGBColor(0xFF, 0xF2, 0xF2))
    add_text(s, '四个不足', Inches(1.0), Inches(1.9), Inches(5), Inches(0.4),
             size=15, bold=True, color=RGBColor(0xB0, 0x3A, 0x3A))
    add_text(s, '① 语义粒度不足：VOC 只有 20 类，只能分“人 / 背景”，'
                 '不能输出上衣、裤子、鞋\n\n'
                 '② 肤色过滤误伤：香槟金礼服的高光接近肤色被误删，'
                 '掩码碎片化；04 图占比仅 0.027\n\n'
                 '③ 边界粗糙：输出步长 8，边缘有 1～3 像素抖动\n\n'
                 '④ 多人遮挡：VOC 模型对相互遮挡的人物易产生粘连掩码',
             Inches(1.0), Inches(2.4), Inches(5.3), Inches(3.7),
             size=13.5, color=DARK, line_spacing=1.35)

    ridged_panel(s, Inches(6.9), Inches(1.7), Inches(5.7), Inches(4.6), RGBColor(0xEE, 0xF6, 0xF4))
    add_text(s, '四条改进路径', Inches(7.2), Inches(1.9), Inches(5), Inches(0.4),
             size=15, bold=True, color=ACCENT)
    add_text(s, '① 换领域模型：LIP / ATR / CIHP 训练的解析模型（SCHP、Graphonomy），'
                 '直接输出 20 类以上服饰标签\n\n'
                 '② 换实例分割：Mask R-CNN，每个目标自带独立掩码，天然处理多人\n\n'
                 '③ 换后处理：颜色聚类 / GrabCut 替代固定 HSV 阈值\n\n'
                 '④ 串完整链路：检测 → 解析 → 属性预测，才是“穿得合适又时尚”',
             Inches(7.2), Inches(2.4), Inches(5.1), Inches(3.7),
             size=13.5, color=DARK, line_spacing=1.35)

    # ---------- 12 总结 ----------
    s = slide_base(prs, '十一、总结与体会', 12, '从“调一个模型”到“理解一条链路”')
    add_text(s, '做了什么', Inches(0.8), Inches(1.7), Inches(6), Inches(0.4),
             size=16, bold=True, color=ACCENT)
    add_text(s, '用两组预训练模型搭出一个可演示系统：Faster R-CNN 回答“衣服在哪里”，'
                 'DeepLabV3 回答“哪些像素属于人”，再用肤色/发色过滤把人体收缩为衣着，'
                 '最后以“框 + 半透明掩码 + 轮廓”完成可视化。6 张图实测，'
                 '检测置信度均 ≥0.98，平均单图 5.4 s（纯 CPU）。',
             Inches(0.8), Inches(2.2), Inches(5.6), Inches(3.0),
             size=14.5, color=DARK, line_spacing=1.5)

    add_text(s, '体会最深的一点', Inches(0.8), Inches(4.5), Inches(6), Inches(0.4),
             size=16, bold=True, color=ACCENT)
    add_text(s, '通用视觉模型知道“这是一个人”，却不知道“这是西装外套配黑色连衣裙”。'
                 '要把演示变成工具，必须引入领域数据集与更细的标签体系——'
                 '这也让我真正理解了讲义里“服装解析是语义分割特例”这句话的分量。',
             Inches(0.8), Inches(5.0), Inches(5.6), Inches(1.6),
             size=14, color=DARK, line_spacing=1.45)

    ridged_panel(s, Inches(6.9), Inches(1.8), Inches(5.7), Inches(4.7), RGBColor(0xEE, 0xF6, 0xF4))
    add_text(s, '交付物', Inches(7.2), Inches(2.0), Inches(5), Inches(0.4),
             size=15, bold=True, color=ACCENT)
    add_text(s, '· 课程论文 Word（5481 字、12 页，4 图 3 表 + 11 篇文献）\n\n'
                 '· 答辩 PPT（12 页）\n\n'
                 '· GitHub 仓库：README、可运行代码、requirements.txt、\n'
                 '   examples/（6 张测试图）、results/（结果图）、\n'
                 '   docs/（流程图与代码截图）\n\n'
                 '· 一键复现：python detect_and_parse.py --input examples\n'
                 '                            --output results',
             Inches(7.2), Inches(2.45), Inches(5.1), Inches(3.7),
             size=13, color=DARK, line_spacing=1.35)

    add_text(s, '谢谢各位老师，请批评指正。', Inches(0.8), Inches(6.4), Inches(8), Inches(0.4),
             size=15, bold=True, color=ACCENT)

    # 每页讲稿（控制在 6–10 分钟，约每页 35–50 秒）
    notes = [
        '开场：各位老师好，我们小组做的是课件第 3 章的目标检测与服装解析。'
        '题目叫“基于预训练模型的时尚图像服装检测与解析演示系统”，一句话概括就是：输入一张时尚图片，'
        '输出带检测框和服装分割掩码的图。约 30 秒。',
        '先说明选题为什么对得上课程：第 3 章讲服装检测和服装解析，课件里正好给了 Faster R-CNN 和 DeepLabV3 的调用示例，'
        '我们就是把这俩整合成一个能跑、能看的系统。四项交付——论文、PPT、仓库、代码都已完成。约 40 秒。',
        '背景部分对应讲义 1.4：设计端看趋势、生产端做定位、零售端做推荐，消费者关心“穿得合适又时尚”。'
        '这些环节的共同底座就是“看得见”和“分得清”。约 40 秒。',
        '技术这两页是重点也是老师可能追问的地方。检测侧讲清 RPN、RoI 对齐、检测头、多任务损失；'
        '分割侧讲全卷积、空洞卷积、ASPP。重点强调：VOC 只有 person 一类，所以直接拿它当服装掩码不行，'
        '这是后面后处理的动机。约 60 秒。',
        '流程一句话：一张图进来，两路并行，最后在可视化层汇合。四个节点分别是预处理、检测、解析、融合。约 35 秒。',
        '这一页放代码，突出两个工程细节：分割输入必须按 ImageNet 均值方差标准化；'
        '服装区域后处理是“肤色 ∪ 发丝”再相减。约 45 秒。',
        '实验环境说明用纯 CPU，是为了任何人拿到都能复现，有显卡把 device 设成 cuda 就行。'
        '测试集 6 张、4 类场景。指标都是本机真跑的，没有编。约 40 秒。',
        '这页看四宫格：检测框准、分割边界连续、融合后脸和腿没被涂色。结论是肤色过滤达到设计目的。约 35 秒。',
        '这页横向比 6 张，重点指出 04、06 还检出了手提包，说明 COCO 特征对“人+配饰”迁移得不错。约 30 秒。',
        '分析分四条：检测稳、解析视觉可用、流程可复现、参数可扩展。约 35 秒。',
        '不足要讲透，这是加分项：语义粒度不够（只有人/背景）、肤色过滤误伤金属色和米色、边界 1–3 像素抖动、多人遮挡没处理。'
        '对应四条改进：换 LIP/ATR 领域模型、换 Mask R-CNN、换 GrabCut、串属性预测。约 55 秒。',
        '总结一句话：通用模型知道“这是一个人”，但不知道“这是西装外套配黑色连衣裙”，所以领域数据集和细标签体系是必须的。'
        '谢谢老师，请批评指正。约 35 秒。',
    ]
    for slide, text in zip(prs.slides, notes):
        slide.notes_slide.notes_text_frame.text = text

    out = os.path.join(BASE, '时尚智能-答辩PPT.pptx')
    if len(sys.argv) > 1:
        out = sys.argv[1]
    prs.save(out)
    print('已保存：', out, '页数：', len(prs.slides.__iter__.__self__._sldIdLst))


if __name__ == '__main__':
    build()
