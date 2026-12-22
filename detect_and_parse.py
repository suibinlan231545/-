# -*- coding: utf-8 -*-
"""
基于预训练模型的时尚图像服装检测与解析演示系统
================================================

输入一张时尚图片，输出同时包含：
  1) 目标检测边界框（Faster R-CNN + ResNet-50-FPN，COCO 预训练权重）
  2) 服装区域分割掩码（DeepLabV3 + ResNet-50，VOC 预训练权重 + 头肩裁切/纹理感知肤色过滤后处理）

用法：
    python detect_and_parse.py --input examples --output results
    python detect_and_parse.py --input examples/01_street.jpg --output results
"""

import argparse
import os
import sys
import time
import glob

import cv2
import numpy as np
import torch
import torchvision
from torchvision.transforms import functional as F

# ----------------------------------------------------------------------------
# COCO 80 类名称（Faster R-CNN 输出索引 -> 类别名）
# ----------------------------------------------------------------------------
COCO_CLASSES = [
    '__background__', 'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus',
    'train', 'truck', 'boat', 'traffic light', 'fire hydrant', 'N/A', 'stop sign',
    'parking meter', 'bench', 'bird', 'cat', 'dog', 'horse', 'sheep', 'cow',
    'elephant', 'bear', 'zebra', 'giraffe', 'N/A', 'backpack', 'umbrella', 'N/A', 'N/A',
    'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball',
    'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
    'bottle', 'N/A', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana',
    'apple', 'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut',
    'cake', 'chair', 'couch', 'potted plant', 'bed', 'N/A', 'dining table', 'N/A', 'N/A',
    'toilet', 'N/A', 'tv', 'laptop', 'mouse', 'remote', 'keyboard', 'cell phone',
    'microwave', 'oven', 'toaster', 'sink', 'refrigerator', 'N/A', 'book',
    'clock', 'vase', 'scissors', 'teddy bear', 'hair drier', 'toothbrush',
]

# 与“时尚/穿着”相关的类别索引：人、背包、雨伞、手提包、领带、行李箱、瓶子
FASHION_CLASS_IDS = [1, 27, 28, 31, 32, 33, 44]

# 每个类别固定一种颜色，便于多图之间对照
CLASS_COLORS = {
    'person': (0, 200, 0),
    'backpack': (0, 140, 255),
    'handbag': (255, 128, 0),
    'tie': (200, 0, 200),
    'suitcase': (255, 0, 0),
    'umbrella': (128, 0, 255),
    'bottle': (0, 255, 255),
}

# VOC 20 类的调色板（DeepLabV3 输出索引 -> 颜色），0 为背景
VOC_PALETTE = np.array([
    [0, 0, 0], [128, 0, 0], [0, 128, 0], [128, 128, 0], [0, 0, 128],
    [128, 0, 128], [0, 128, 128], [128, 128, 128], [64, 0, 0], [192, 0, 0],
    [64, 128, 0], [192, 128, 0], [64, 0, 128], [192, 0, 128], [64, 128, 128],
    [192, 128, 128], [0, 64, 0], [128, 64, 0], [0, 192, 0], [128, 192, 0],
    [0, 64, 128],
], dtype=np.uint8)


def load_detector(device):
    """加载 COCO 预训练的 Faster R-CNN（ResNet-50 + FPN 主干）。"""
    try:
        # torchvision >= 0.13 的新接口
        model = torchvision.models.detection.fasterrcnn_resnet50_fpn(
            weights='DEFAULT', weights_backbone='DEFAULT')
    except (TypeError, ValueError):
        # 兼容旧版本接口
        model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
    model.eval().to(device)
    return model


def load_segmenter(device):
    """加载 VOC 预训练的 DeepLabV3（ResNet-50 主干）。"""
    try:
        model = torchvision.models.segmentation.deeplabv3_resnet50(
            weights='DEFAULT', weights_backbone='DEFAULT')
    except (TypeError, ValueError):
        model = torchvision.models.segmentation.deeplabv3_resnet50(pretrained=True)
    model.eval().to(device)
    return model


def detect_objects(model, image_bgr, device, score_thresh=0.5, fashion_only=True):
    """目标检测：返回 [[x1,y1,x2,y2,label,score], ...]"""
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    input_tensor = F.to_tensor(image_rgb).to(device)
    with torch.no_grad():
        predictions = model([input_tensor])[0]

    boxes = predictions['boxes'].cpu().numpy()
    scores = predictions['scores'].cpu().numpy()
    labels = predictions['labels'].cpu().numpy()

    results = []
    for box, score, label in zip(boxes, scores, labels):
        if score < score_thresh:
            continue
        if fashion_only and int(label) not in FASHION_CLASS_IDS:
            continue
        results.append([int(box[0]), int(box[1]), int(box[2]), int(box[3]),
                        COCO_CLASSES[int(label)], float(score)])
    return results


def segment_image(model, image_bgr, device):
    """语义分割：返回与原图同尺寸的类别索引图（0=背景，15=person）。"""
    h, w = image_bgr.shape[:2]
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    input_tensor = F.to_tensor(image_rgb).unsqueeze(0).to(device)
    # 与 ImageNet 一致的标准化参数
    input_tensor = F.normalize(input_tensor, mean=[0.485, 0.456, 0.406],
                               std=[0.229, 0.224, 0.225])

    with torch.no_grad():
        output = model(input_tensor)['out'][0]

    pred = output.argmax(0).byte().cpu().numpy()
    # 模型输出为原图尺寸，这里显式缩放保证对齐
    if pred.shape != (h, w):
        pred = cv2.resize(pred, (w, h), interpolation=cv2.INTER_NEAREST)
    return pred


def build_clothing_mask(pred_mask, person_class_id=15):
    """
    从 VOC 语义分割结果中取出 person 区域，作为后续服装掩码细化的输入。

    说明：VOC 预训练模型只有 person 一个与人体相关的类，无法直接区分上衣/裤子/鞋，
    真正的衣着提取在 refine_with_skin_filter() 中完成。
    """
    person = (pred_mask == person_class_id).astype(np.uint8)
    return person


def _find_head_cut(person_mask):
    """根据人物掩码的逐行宽度变化估计头肩分界，返回头部裁切线 y 坐标。"""
    h, w = person_mask.shape
    ys = np.where(person_mask.any(axis=1))[0]
    if len(ys) == 0:
        return 0
    y1, y2 = int(ys.min()), int(ys.max())
    ph = y2 - y1 + 1
    widths = np.zeros(ph, dtype=np.float32)
    for i, y in enumerate(range(y1, y2 + 1)):
        xs = np.where(person_mask[y] > 0)[0]
        if len(xs):
            widths[i] = xs.max() - xs.min() + 1
    k = max(3, int(round(ph * 0.015)) | 1)
    pad = np.pad(widths, k // 2, mode='edge')
    smooth = np.array([np.median(pad[i:i + k]) for i in range(ph)])
    lo, hi = int(0.10 * ph), int(0.32 * ph)
    if hi <= lo + 1:
        return min(h, y1 + int(0.16 * ph))
    neck_idx = lo + int(np.argmin(smooth[lo:hi]))   # 颈部通常是头部下方最窄处
    neck_w = smooth[neck_idx]
    cut_idx = int(0.16 * ph)
    for i in range(neck_idx + 1, min(ph, int(0.45 * ph))):
        if smooth[i] > 1.45 * neck_w:               # 宽度明显变宽即到达肩部
            cut_idx = max(neck_idx + 1, i - 2)
            break
    return min(h, y1 + cut_idx)


def refine_with_skin_filter(person_mask, image_bgr,
                            tex_thr=8.0, halo_f=0.010, min_frac=0.05):
    """
    在 person 区域内部去除头部/肤色区域，得到衣着掩码。

    改进点：
      1) 不再只对“头顶 20%”内的肤色/发色做过滤，而是用头肩宽度轮廓自动定位颈部，
         整块去掉头部，避免浅色头发、眼镜和五官残留；
      2) 身体上的肤色候选先做局部纹理判断：皮肤通常平滑，带印花/亮片/纹理的同色系
         衣服纹理更强，因此皮肤被去掉，而米白西装、银色礼服、波点长裙等能保留；
      3) 只保留面积足够大的“肤色衣物”连通块，并清理细边，避免手臂、腿被整片保留。
    """
    if person_mask.sum() == 0:
        return person_mask

    h, w = person_mask.shape
    ys = np.where(person_mask.any(axis=1))[0]
    y1 = int(ys.min())
    head_y2 = _find_head_cut(person_mask)
    head_remove = np.zeros((h, w), np.uint8)
    head_remove[y1:head_y2, :] = 1

    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    hh, s, v = cv2.split(hsv)
    skin = (((hh <= 25) | (hh >= 160)) & (s >= 40) & (s <= 180) & (v >= 90))

    # 局部纹理强度（窗口随图像宽度缩放，保证不同分辨率下尺度一致）
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    k = max(3, int(round(w * 0.009)) | 1)
    mean = cv2.boxFilter(gray, -1, (k, k))
    sq = cv2.boxFilter(gray * gray, -1, (k, k))
    std = np.sqrt(np.maximum(sq - mean * mean, 0))

    body_skin = (skin & (person_mask > 0) & (head_remove == 0)).astype(np.uint8)
    textured = (std >= tex_thr).astype(np.uint8)
    keep = body_skin & textured
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) & body_skin

    # 去掉平滑皮肤边缘一圈的细碎残留（腿部/手臂轮廓）
    r_halo = max(2, int(round(halo_f * w)))
    kh = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_halo + 1, 2 * r_halo + 1))
    smooth = (body_skin & (1 - textured)).astype(np.uint8)
    halo = cv2.dilate(smooth, kh) & body_skin
    keep = keep & (1 - halo)

    # 只保留面积足够大的同色系衣物（如整条礼服/长裙），碎块直接当作皮肤去掉
    n, labels, stats, _ = cv2.connectedComponentsWithStats(keep, connectivity=8)
    clean = np.zeros_like(keep)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= max(120, int(min_frac * person_mask.sum())):
            clean[labels == i] = 1
    keep = clean

    body_remove = body_skin & (keep == 0)
    cloth = ((person_mask > 0) & (head_remove == 0) & (body_remove == 0)).astype(np.uint8)
    cloth = cv2.morphologyEx(cloth, cv2.MORPH_OPEN,
                             cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    cloth = cv2.morphologyEx(cloth, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    return cloth


def colorize_mask(pred_mask):
    """把类别索引图映射为彩色图，便于肉眼观察不同语义区域。"""
    return VOC_PALETTE[pred_mask % len(VOC_PALETTE)]


def draw_detections(image, detections, thickness=None):
    """在图像副本上绘制检测框与“类别: 置信度”标签，线宽/字号随图像尺寸自适应。"""
    out = image.copy()
    h, w = out.shape[:2]
    scale = max(0.35, min(0.85, h / 1100.0))
    th = thickness or max(1, int(1 + 2 * scale))
    fs = 0.28 + 0.42 * scale
    for x1, y1, x2, y2, label, score in detections:
        color = CLASS_COLORS.get(label, (0, 255, 0))
        cv2.rectangle(out, (x1, y1), (x2, y2), color, th)
        text = f"{label}: {score:.2f}"
        ty = y1 - int(8 * scale) if y1 - int(8 * scale) > int(14 * scale) else y1 + int(18 * scale)
        cv2.putText(out, text, (x1, ty), cv2.FONT_HERSHEY_SIMPLEX, fs, color,
                    max(1, int(1 + scale)))
    return out


def draw_legend(image, detections, anchor='bottom-left'):
    """图例：统计各类别数量。默认放左下角，字号随图像尺寸自适应。"""
    if not detections:
        return image
    counts = {}
    for d in detections:
        counts[d[4]] = counts.get(d[4], 0) + 1

    out = image.copy()
    h = out.shape[0]
    scale = max(0.35, min(0.75, h / 1300.0))
    line_h = int(22 * scale * 1.6 + 6)
    fs = 0.3 + 0.5 * scale
    box_h = int(8 * scale + 6 + line_h * len(counts))
    box_w = int(110 * fs / 0.55 * 1.6)
    x0 = int(6 * scale + 3)
    y0 = h - box_h - int(6 * scale + 3)
    cv2.rectangle(out, (x0, y0), (x0 + box_w, y0 + box_h), (255, 255, 255), -1)
    y = y0 + int(8 * scale + 12)
    for label, n in counts.items():
        cv2.putText(out, f"{label} x{n}", (x0 + int(5 * scale + 3), y),
                    cv2.FONT_HERSHEY_SIMPLEX, fs, CLASS_COLORS.get(label, (0, 0, 0)),
                    max(1, int(1 + scale)))
        y += line_h
    return out


def fuse_result(image_bgr, detections, cloth_mask, alpha=0.35):
    """
    融合可视化：检测框 + 服装掩码半透明填充 + 掩码轮廓。
    这是系统最终输出的“检测 + 解析”一张图。
    """
    out = draw_detections(image_bgr, detections)

    overlay = np.zeros_like(out)
    overlay[cloth_mask > 0] = (0, 80, 255)      # 服装区域用橙色高亮
    out = cv2.addWeighted(out, 1.0, overlay, alpha, 0)

    contours, _ = cv2.findContours(cloth_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    lw = max(1, int(1 + out.shape[0] / 700.0))
    cv2.drawContours(out, contours, -1, (0, 140, 255), lw)

    return draw_legend(out, detections)


def make_panel(image_bgr, det_out, seg_color, fused):
    """拼一张 2x2 对比图：原图 / 检测 / 分割 / 融合。"""
    h, w = image_bgr.shape[:2]
    tile_w, tile_h = 480, int(480 * h / w)
    def rs(img):
        return cv2.resize(img, (tile_w, tile_h))
    blank = np.full((tile_h, tile_w, 3), 255, np.uint8)
    top = np.hstack([rs(image_bgr), rs(det_out if det_out is not None else blank)])
    bot = np.hstack([rs(seg_color), rs(fused)])
    panel = np.vstack([top, bot])
    # 四个角标注（带白色底衬，避免与图例、检测框重叠）
    labels = [("(a) Original", 8, 20), ("(b) Detection", tile_w + 8, 20),
              ("(c) Segmentation", 8, tile_h + 20), ("(d) Fused", tile_w + 8, tile_h + 20)]
    for text, x, y in labels:
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(panel, (x - 4, y - th - 6), (x + tw + 4, y + 6), (255, 255, 255), -1)
        cv2.putText(panel, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
    return panel


def process_one(image_path, out_dir, detector, segmenter, device,
                score_thresh=0.5, save_panel=True):
    image = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        print(f"[跳过] 无法读取：{image_path}")
        return None

    t0 = time.time()
    detections = detect_objects(detector, image, device, score_thresh)
    pred_mask = segment_image(segmenter, image, device)
    person = build_clothing_mask(pred_mask)
    cloth_mask = refine_with_skin_filter(person, image)
    t1 = time.time()

    det_out = draw_detections(image, detections)
    seg_color = colorize_mask(pred_mask)
    fused = fuse_result(image, detections, cloth_mask)

    stem = os.path.splitext(os.path.basename(image_path))[0]
    fused_path = os.path.join(out_dir, f"{stem}_fused.jpg")
    cv2.imencode('.jpg', fused, [int(cv2.IMWRITE_JPEG_QUALITY), 95])[1].tofile(fused_path)

    if save_panel:
        panel = make_panel(image, det_out, seg_color, fused)
        panel_path = os.path.join(out_dir, f"{stem}_panel.jpg")
        cv2.imencode('.jpg', panel, [int(cv2.IMWRITE_JPEG_QUALITY), 92])[1].tofile(panel_path)

    mask_path = os.path.join(out_dir, f"{stem}_mask.png")
    cv2.imencode('.png', (cloth_mask * 255))[1].tofile(mask_path)

    info = {
        'image': os.path.basename(image_path),
        'detections': [(d[4], round(d[5], 3)) for d in detections],
        'person_pixels': int(person.sum()),
        'cloth_pixels': int(cloth_mask.sum()),
        'ratio': round(float(cloth_mask.sum()) / max(1, person.sum()), 3),
        'time_s': round(t1 - t0, 2),
    }
    print(f"[完成] {info['image']}  检测={len(detections)}个  衣着占比={info['ratio']}  "
          f"耗时={info['time_s']}s")
    return info


def main():
    parser = argparse.ArgumentParser(description='时尚图像服装检测与解析演示系统')
    parser.add_argument('--input', default='examples', help='输入图片或图片目录')
    parser.add_argument('--output', default='results', help='结果输出目录')
    parser.add_argument('--score-thresh', type=float, default=0.5, help='检测置信度阈值')
    parser.add_argument('--device', default='auto', help='auto / cpu / cuda')
    parser.add_argument('--no-panel', action='store_true', help='不输出 2x2 对比图')
    args = parser.parse_args()

    if args.device == 'auto':
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    else:
        device = torch.device(args.device)
    print(f'运行设备：{device}')

    os.makedirs(args.output, exist_ok=True)

    if os.path.isdir(args.input):
        files = set()
        for ext in ('*.jpg', '*.jpeg', '*.png', '*.bmp', '*.webp'):
            # Windows 下 glob 默认不区分大小写，用 set 去重避免同一图片被处理两次
            files.update(glob.glob(os.path.join(args.input, ext)))
        files = sorted(files)
    else:
        files = [args.input]

    if not files:
        print('未找到图片，请把测试图片放入 examples/ 目录')
        sys.exit(1)

    detector = load_detector(device)
    segmenter = load_segmenter(device)

    infos = []
    for f in files:
        r = process_one(f, args.output, detector, segmenter, device,
                        args.score_thresh, not args.no_panel)
        if r:
            infos.append(r)

    print('\n========== 汇总 ==========')
    for i in infos:
        print(f"{i['image']}: 目标={i['detections']} 衣着像素占比={i['ratio']} 用时={i['time_s']}s")
    print(f'结果已保存到：{os.path.abspath(args.output)}')


if __name__ == '__main__':
    main()
