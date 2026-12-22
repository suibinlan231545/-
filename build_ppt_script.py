# -*- coding: utf-8 -*-
"""生成《时尚智能-答辩PPT讲解稿.docx》：按 13 页 PPT 顺序整理逐页口语化讲稿与备答问题。"""
import os

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, '时尚智能-答辩PPT讲解稿.docx')


def set_run_font(run, name='宋体', size=12, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def set_cell_borders(cell, sz=4):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn('w:tcBorders'))
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tcPr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(sz))
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '000000')
        borders.append(el)


def body(doc, text, size=12, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before=0, after=0, line=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(size * 2)
    r = p.add_run(text)
    set_run_font(r, '宋体', size)
    return p


def heading(doc, text, size=14, before=12, after=4):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.3
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, '黑体', size, bold=False)
    return p


def make_table(doc, rows, widths):
    table = doc.add_table(rows=len(rows), cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.width = Cm(widths[j])
            set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            set_run_font(r, '黑体' if i == 0 else '宋体', 10.5, bold=False)
    return table


SLIDES = [
    ("第 1 页｜封面", "约 30 秒",
     "各位老师好，我们组做的是课程第 3 章的“基础时尚智能技术”。我们的题目是《基于预训练模型的时尚图像服装检测与解析演示系统》。简单说，就是输入一张时尚图片，系统会给出人物的检测框和衣着区域的分割掩码，同时配了一个可以直接操作的桌面界面。我们组的三位成员是史博磊、孙世全和匡宇。"),
    ("第 2 页｜选题背景与课程对应", "约 45 秒",
     "先说为什么选这个题目。讲义 1.4 节提到“时尚＋智能”的协同发展，设计、生产、零售和消费者几个环节，都需要先把“看得见、分得清”这件事做好。课程第 3 章正好讲了服装检测和服装解析：3.1 节是基于边界框的检测，3.2 节是像素级的服装解析，课件里也给了 Faster R-CNN 和 DeepLabV3 的调用示例。所以我们用这两个预训练模型搭了一个检测加解析的演示系统：检测输出框、类别和置信度，解析输出衣着的像素掩码，再把两者叠加到一张结果图上。课程要求的论文、PPT、公开仓库和可运行代码这四项，我们都已经完成。"),
    ("第 3 页｜相关技术：两条预训练流水线", "约 60 秒",
     "这一页是两条预训练流水线，都是直接拿现成权重做推理，没有重新训练。\n检测这边用的是 Faster R-CNN，主干是 ResNet-50 加 FPN。它先通过 RPN 在每个位置生成不同尺度的候选框，判断有没有目标，并对框做修正；然后通过 RoI 对齐把候选区域变成统一尺寸的特征；最后由检测头完成分类和边界框回归，训练时的损失是分类损失加回归损失。我们只保留了 COCO 里和穿着、配饰相关的六类，包括 person、backpack、handbag、tie、suitcase 和 umbrella。\n分割这边用的是 DeepLabV3，主干也是 ResNet-50，核心是空洞卷积和 ASPP，可以在不增加参数的情况下扩大感受野，多尺度地提取上下文。它输出 21 个通道，对应 VOC 的 20 类加背景，但其中和人体有关的只有 person 一类，没办法区分上衣、裤子、裙子和鞋。这也是我们后面要做服装区域后处理的原因。"),
    ("第 4 页｜系统总体流程", "约 35 秒",
     "流程可以概括成一句话：一张图片进来，两条支路并行，最后在可视化层汇合。\n第一步是统一预处理，检测支路做 RGB 转换和 ToTensor，分割支路另外做 ImageNet 均值方差标准化。\n第二步，检测支路用 Faster R-CNN 得到检测框、类别和置信度。\n第三步，解析支路用 DeepLabV3 得到 person 区域，先按头肩宽度轮廓整块去掉头部，再对肤色候选做局部纹理判断，收缩成衣着掩码。\n最后把检测框、半透明掩码和轮廓线叠在一起，输出一张结果图。"),
    ("第 5 页｜数据准备与打标流程", "约 50 秒",
     "这一页是数据准备与打标流程。数据集合计 306 张，包括 6 张自采演示图和 300 张扩展数据集图片，覆盖 4 类场景。\n数据准备分五步：第一步收集图片；第二步统一命名和格式，逐张核对可读、无重复；第三步是打标。检测框用 LabelImg，按 W 拉矩形框，框紧目标、贴边不留白，人物标 person、手提包标 handbag，存成 VOC XML；服饰多边形用 LabelMe，沿着衣物边缘描点，标外套、连衣裙、连体裤、下装、鞋和包，导出掩码 PNG。质检时由另一名成员交叉互查。第四步把检测框转成 VOC 或 COCO 格式，多边形转成掩码 PNG。第五步，6 张自采图全部作为演示测试集。\n补充的 300 张扩展数据集来自公开时尚标注数据，包含 46 类、2449 个检测框，标注统一转换为 COCO 格式。因为整个系统是零训练推理，这些标注主要用于测试集整理和人工核对。"),
    ("第 6 页｜关键实现（代码）", "约 45 秒",
     "这一页看两段关键代码。第一个工程细节是分割输入的颜色标准化，必须按 ImageNet 的均值和方差处理，不然和预训练时的特征统计对不上，分割结果会明显变差。\n第二个是服装区域后处理。DeepLabV3 输出的 person 覆盖整具身体，脸和腿也在里面，直接当服装掩码会把皮肤也涂上。我们的做法分两步：先统计人物掩码每一行的宽度，找颈部最窄处，再向下等肩部变宽，整块去掉头部；然后在身体区域内用 HSV 阈值找肤色候选，但不再一刀切删掉，而是看局部纹理——皮肤通常平滑，带印花、亮片或纹理的同色系衣服局部起伏更大，所以保留带纹理的候选，去掉平滑皮肤和边缘碎块，再只保留面积足够大的连通区域，最后做一次开运算和闭运算整理边界。完整代码在仓库的 detect_and_parse.py 里。"),
    ("第 7 页｜实验设置与实测指标", "约 40 秒",
     "实验部分我们特意用纯 CPU 推理，这样换一台普通电脑也能复现，有显卡时程序会自动切到 CUDA。环境是 AMD Ryzen 9 7940HX、16 GB 内存，Python 3.13，PyTorch 2.15.0+cpu 和 torchvision 0.29.2+cpu。\n测试集是 6 张自采图，覆盖街头通勤、街头连体工装、秀场礼服、室内长裙、街头球衣和棚拍西装 6 种画面。\n下面这些数字都是本机真实运行得到的：人物检测置信度在 0.979 到 0.999 之间；04、05、06 三张图检出了 handbag，其中 05 检出两个；单张耗时 1.57 到 13.34 秒，平均 5.4 秒，耗时基本和分辨率成正比；衣着像素占人物的比例在 0.439 到 0.874 之间。"),
    ("第 8 页｜结果展示（一）：单图四种视图", "约 35 秒",
     "先看 01 号街头西装这张图的四宫格。第一个是原图；第二个是检测结果，person 的置信度是 1.00，框把人物外接矩形贴得比较准；第三个是分割结果，紫色区域是 person，边界连续，没有明显的碎片；第四个是融合图，白西装、黑裙和黑鞋都被橙色掩码完整覆盖，而脸、头发和腿没有被涂色。头肩裁切加纹理感知的肤色过滤达到了我们设计的目的。"),
    ("第 9 页｜结果展示（二）：六图对比与效果分析", "约 40 秒",
     "这一页把 01 到 06 六张图横着排在一起。检测方面，6 张图的人物全部检出，置信度在 0.979 到 0.999 之间；04、05、06 还检出了蓝色的 handbag 框，05 号图检出两个。解析方面，六张图的衣着占比在 0.439 到 0.874 之间：06 号黑色套装最高，0.874；04 号波点长裙 0.830；01 号米白西装 0.682；02 号连体工装 0.611；05 号球衣 0.522；03 号亮片礼服 0.439。03 号上半身覆盖正常，但下摆还是漏了，这是 DeepLabV3 的 person 掩码本身只到裙身上半，后处理补不回来；02 号胸口还有一小块肤色，05 号的手提包也被保留进了掩码，这些在不足里会讲。\n复现方面，装完 requirements.txt 里的依赖后一条命令就能出结果，权重第一次会自动下载，之后走本地缓存。程序也支持 GPU、阈值调整，以及界面里的三种视图切换。"),
    ("第 10 页｜GitHub 公开仓库", "约 30 秒",
     "这一页是 GitHub 公开仓库。仓库地址是 github.com/suibinlan231545/- ，main 分支，老师可以不用申请权限直接打开。PPT 里的截图是仓库刚公开时的页面，后来我们又整理了内容：现在仓库里有 README、检测解析主程序、可视化界面 gui_app.py、requirements.txt、examples 测试图、results 全部结果图、data 数据清单与 300 张扩展集、docs 流程图和界面截图，还有论文、PPT 和这份讲稿的生成脚本。按 README 的快速开始就能跑起来。"),
    ("第 11 页｜可视化展示界面：打开就能用", "约 45 秒",
     "这是我们新增的可视化界面，用 Python 自带的 tkinter 写的，不需要额外装界面库。\n用法分三步：第一步执行 pip install -r requirements.txt 安装依赖，只需要装一次；第二步运行 python gui_app.py，Windows 下也可以直接双击“启动界面.bat”；第三步，点“选择图片”选一张图，或者直接用默认的示例图，再点“开始检测与解析”，等结果出来后用下拉框切换“融合结果”“四宫格对比”“衣着掩码”三种视图。\n结果会自动保存到 results 文件夹，底部状态栏会显示检测到的类别、置信度、衣着占比和耗时，截图里是 01 号示例图，衣着占比 0.682，总耗时 3.06 秒。如果要先看界面效果，可以加 --preview 参数，直接读取已有的结果图，不用等模型加载。"),
    ("第 12 页｜不足、改进方向与总结", "约 60 秒",
     "最后说不足和改进，我们是一条一条对应的。\n第一，语义粒度不够。VOC 只有 person 一类，没法输出上衣、裤子、鞋，后续可以换成用 LIP、ATR 或 CIHP 训练的 SCHP、Graphonomy 这类解析模型。\n第二，后处理仍受限于颜色假设和分割掩码质量。改进之后，米白、亮片和波点这些同色系衣物已经能保住，但 02 号胸口还有一小块肤色，05 号手提包也被当成非皮肤区域保留；03 号下摆漏检则是模型 person 掩码本身没覆盖到，后处理补不回来。后续可以引入更细的皮肤分割或人体解析先验。\n第三，边界还有 1 到 3 个像素的抖动，因为 DeepLabV3 输出步长是 8，可以加边缘细化或 CRF 后处理。\n第四，多人遮挡时会粘成一片，可以换成 Mask R-CNN，用实例掩码把每个人分开。\n总结一下，Faster R-CNN 回答“衣服在哪里”，DeepLabV3 回答“哪些像素属于人”，我们再通过头肩裁切和纹理感知的肤色过滤把它收缩成衣着区域，最后用框、半透明掩码和轮廓完成可视化。6 张图实测人物置信度都在 0.98 以上，纯 CPU 平均每张 5.4 秒。"),
    ("第 13 页｜附录：队伍分工", "约 45 秒",
     "最后补充一下队伍分工。史博磊负责检测和分割代码实现、头肩裁切与纹理感知肤色过滤调参以及实测和代码整理，投入 22 小时；孙世全负责选题调研、论文撰写排版和参考文献整理，投入 21 小时；匡宇负责测试图和数据整理、结果可视化、答辩 PPT 和仓库维护，投入 22 小时。三个人合计 65 小时，每人 21 到 22 小时，分工各有侧重，时间投入基本均衡。\n我的汇报就到这里，谢谢各位老师，请批评指正。"),
]

QA = [
    ('300 张扩展数据集是怎么整理的？',
     '这 300 张是从公开的时尚标注数据集中按条件筛选整理的，采用公开许可，筛选条件是目标数不少于 3 个、至少有 1 个服饰主体类、服饰／鞋／包至少 2 个，'
     '从候选图片中固定随机种子 2026 抽取，一共 2449 个检测框、46 个类别，已统一转换成 COCO 标注格式；'
     '详细的字段与许可说明见仓库里的 data/fp300/README.md。'),
    ('人工打标一般要多久？',
     '如果只拉检测框：熟手 20～40 秒一张，新手 1～2 分钟一张，300 张熟手大约 2～3.5 小时，新手 5～10 小时。'
     '如果只做 8 类服装多边形：熟手 2～4 分钟一张，新手 5～8 分钟一张，300 张大约 10～20 小时或 25～40 小时。'
     '如果检测框和多边形都做：熟手 2.5～4.5 分钟一张，新手 6～9 分钟一张，300 张约 12～22 小时或 30～45 小时；'
     '加上 20%～30% 的质检返工，大约 15～28 小时或 36～58 小时。三个人分担、每人 100 张的话，熟手每人 4～8 小时，新手 10～15 小时；'
     '用模型预标注再人工修正可以省 40%～60%，总计约 8～15 小时。'),
    ('为什么不用这 300 张重新训练模型？',
     '这门课的重点是检测和解析的完整流程演示。扩展集是 46 类细标签，和当前 COCO 检测加 VOC 分割的流水线标签并不完全对齐，'
     '而且纯 CPU 训练成本比较高。所以这次采用零训练推理，300 张主要用于展示数据规模和为后续训练做准备；'
     '论文和 PPT 里的实测指标仍然只对应 6 张自采图。'),
    ('这个项目的主要工作量在哪里？',
     '一是把 Faster R-CNN 和 DeepLabV3 两个预训练模型串起来，解决了“整具人体”到“衣着区域”的后处理问题；'
     '二是做了 tkinter 桌面可视化界面，选图、检测、切换视图和保存结果都能直接操作；'
     '三是整理了 306 张的数据集和标注规范，6 张自采图都做了人工核对。'),
]


def main():
    doc = Document()
    # 页面边距
    sec = doc.sections[0]
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.8)

    # 标题
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run('《时尚智能：理论、技术及应用》课程项目答辩讲解稿')
    set_run_font(r, '黑体', 16)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run('基于预训练模型的时尚图像服装检测与解析演示系统')
    set_run_font(r, '黑体', 13)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run('小组成员：史博磊　孙世全　匡宇　　配合 PPT 页码：共 13 页')
    set_run_font(r, '宋体', 11)

    body(doc, '这份讲稿按答辩 PPT 的 13 页顺序编写，每页对应一张幻灯片，正常语速大约 9 分钟。'
              '每页开头标了建议时长，照着念即可；页面切换处不用停顿太久。',
         size=11, indent=True, after=4)

    heading(doc, '一、时间分配', 14, before=6, after=4)
    rows = [['页码', '内容', '建议时长']]
    for title, dur, _ in SLIDES:
        left, right = title.split('｜', 1)
        rows.append([left.replace('第 ', '').replace(' 页', ''), right, dur])
    rows.append(['合计', '—', '约 9 分钟'])
    make_table(doc, rows, [1.4, 9.2, 3.2])

    heading(doc, '二、逐页讲稿', 14, before=14, after=4)
    for title, dur, text in SLIDES:
        heading(doc, f'{title}（{dur}）', 12.5, before=10, after=2)
        for para in text.split('\n'):
            body(doc, para, size=12, indent=True, after=0)

    heading(doc, '三、可能被问到的问题（备答）', 14, before=16, after=4)
    for i, (q, a) in enumerate(QA, 1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.space_before = Pt(3)
        pf.space_after = Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = 1.5
        r = p.add_run(f'问题 {i}：{q}')
        set_run_font(r, '黑体', 12)
        body(doc, '答：' + a, size=12, indent=True, after=2)

    doc.save(OUT)
    print('已保存：', OUT)


if __name__ == '__main__':
    main()