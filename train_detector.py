# -*- coding: utf-8 -*-
"""在 1158 张 Fashionpedia 子集上微调 18 类 Faster R-CNN 检测模型（MobileNetV3-Large + FPN）。

用法：
    python train_detector.py --epochs 10 --batch-size 4 --lr 0.002
"""
import argparse, json, os, random, time, copy, pathlib
from collections import defaultdict

import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from PIL import Image
import torchvision.transforms.functional as TF
from torchvision.ops import box_iou

from fashion_model import CLASSES, NAME_CN, build_detector

BASE = pathlib.Path(__file__).resolve().parent
DATA = BASE / 'data' / 'fp1158'


class DetectionDataset(Dataset):
    def __init__(self, split='train', augment=False):
        coco = json.loads((DATA / 'annotations_coco.json').read_text(encoding='utf-8'))
        self.img_dir = DATA / 'images'
        self.images = {im['id']: im for im in coco['images']}
        self.anns = defaultdict(list)
        for a in coco['annotations']:
            self.anns[a['image_id']].append(a)
        ids = [int(x) for x in (DATA / 'splits' / f'{split}_ids.txt').read_text().split()]
        # 只保留至少有一个 18 类框的图片
        self.ids = [i for i in ids if self.anns.get(i)]
        self.augment = augment
        self.cat_names = {c['id']: c['name'] for c in coco['categories']}

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, idx):
        iid = self.ids[idx]
        meta = self.images[iid]
        img = Image.open(self.img_dir / meta['file_name']).convert('RGB')
        W, H = img.size
        anns = self.anns[iid]
        boxes = []
        labels = []
        for a in anns:
            x, y, w, h = a['bbox']
            boxes.append([x, y, x + w, y + h])
            labels.append(a['category_id'])
        boxes = torch.tensor(boxes, dtype=torch.float32)
        labels = torch.tensor(labels, dtype=torch.int64)
        # 过滤越界/过小框
        boxes[:, 0::2].clamp_(0, W)
        boxes[:, 1::2].clamp_(0, H)
        keep = (boxes[:, 2] > boxes[:, 0] + 1) & (boxes[:, 3] > boxes[:, 1] + 1)
        boxes, labels = boxes[keep], labels[keep]
        if self.augment and random.random() < 0.5:
            img = TF.hflip(img)
            if boxes.numel():
                x1 = boxes[:, 0].clone()
                x2 = boxes[:, 2].clone()
                boxes[:, 0] = W - x2
                boxes[:, 2] = W - x1
        img_t = TF.to_tensor(img)
        target = {
            'boxes': boxes, 'labels': labels,
            'image_id': torch.tensor([iid]), 'area': (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1]),
            'iscrowd': torch.zeros((len(labels),), dtype=torch.int64),
        }
        return img_t, target


def collate_fn(batch):
    return tuple(zip(*batch))


def compute_map50(model, loader, device, score_thr=0.05):
    """计算验证集 IoU=0.5 的 mAP。"""
    model.eval()
    gts = defaultdict(list)     # img_id -> list of (class_id, box)
    preds = defaultdict(list)   # class_id -> list (score, img_id, box)
    with torch.no_grad():
        for images, targets in loader:
            images = [im.to(device) for im in images]
            outputs = model(images)
            for out, tgt in zip(outputs, targets):
                iid = int(tgt['image_id'].item())
                for b, l in zip(tgt['boxes'].cpu(), tgt['labels'].cpu()):
                    gts[iid].append((int(l), b))
                for b, s, l in zip(out['boxes'].cpu(), out['scores'].cpu(), out['labels'].cpu()):
                    if float(s) < score_thr:
                        continue
                    preds[int(l)].append((float(s), iid, b))
    aps = {}
    for cid in range(1, len(CLASSES) + 1):
        n_gt = sum(1 for iid in gts for c, _ in gts[iid] if c == cid)
        if n_gt == 0:
            continue
        plist = sorted(preds.get(cid, []), key=lambda x: -x[0])
        matched = defaultdict(set)
        tp, fp = [], []
        for score, iid, box in plist:
            gt_boxes = [b for c, b in gts[iid] if c == cid]
            if not gt_boxes:
                tp.append(0); fp.append(1); continue
            ious = box_iou(box.unsqueeze(0), torch.stack(gt_boxes))[0]
            best_j = int(torch.argmax(ious).item())
            best_iou = float(ious[best_j].item())
            if best_iou >= 0.5 and best_j not in matched[iid]:
                matched[iid].add(best_j); tp.append(1); fp.append(0)
            else:
                tp.append(0); fp.append(1)
        if not tp:
            aps[CLASSES[cid - 1]] = 0.0
            continue
        tp = np.cumsum(tp); fp = np.cumsum(fp)
        rec = tp / n_gt
        prec = tp / np.maximum(tp + fp, 1e-9)
        mrec = np.concatenate(([0.0], rec, [1.0]))
        mpre = np.concatenate(([0.0], prec, [0.0]))
        for i in range(len(mpre) - 2, -1, -1):
            mpre[i] = max(mpre[i], mpre[i + 1])
        idx = np.where(mrec[1:] != mrec[:-1])[0]
        ap = float(np.sum((mrec[idx + 1] - mrec[idx]) * mpre[idx + 1]))
        aps[CLASSES[cid - 1]] = ap
    mAP = float(np.mean(list(aps.values()))) if aps else 0.0
    return mAP, aps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--epochs', type=int, default=10)
    ap.add_argument('--batch-size', type=int, default=4)
    ap.add_argument('--lr', type=float, default=0.002)
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--min-size', type=int, default=640)
    ap.add_argument('--max-size', type=int, default=960)
    ap.add_argument('--out', default='models/fashion_detector_18class.pth')
    args = ap.parse_args()

    random.seed(42); np.random.seed(42); torch.manual_seed(42)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print('device:', device, torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU', flush=True)

    train_ds = DetectionDataset('train', augment=True)
    val_ds = DetectionDataset('val', augment=False)
    test_ds = DetectionDataset('test', augment=False)
    print(f'train {len(train_ds)} val {len(val_ds)} test {len(test_ds)}', flush=True)
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True,
                              collate_fn=collate_fn, num_workers=args.workers,
                              pin_memory=torch.cuda.is_available(), drop_last=False)
    val_loader = DataLoader(val_ds, batch_size=2, shuffle=False,
                            collate_fn=collate_fn, num_workers=args.workers,
                            pin_memory=torch.cuda.is_available())
    test_loader = DataLoader(test_ds, batch_size=2, shuffle=False,
                             collate_fn=collate_fn, num_workers=args.workers,
                             pin_memory=torch.cuda.is_available())

    # 加载 COCO 预训练权重，替换为 18 类 + 背景 = 19 类检测头
    model = build_detector(num_classes=len(CLASSES) + 1, pretrained_coco=True)
    model.transform.min_size = (args.min_size,)
    model.transform.max_size = args.max_size
    model.to(device)
    # 冻结 backbone 参数，只训练 RPN/ROI 头，节省显存、加速收敛
    for p in model.backbone.parameters():
        p.requires_grad = False

    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.SGD(params, lr=args.lr, momentum=0.9, weight_decay=5e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))

    out_path = BASE / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    hist_path = BASE / 'results' / 'train_history.json'
    hist_path.parent.mkdir(parents=True, exist_ok=True)
    history = []
    best_map = -1.0
    t0 = time.time()
    for ep in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0; n_batches = 0
        ep_t0 = time.time()
        for images, targets in train_loader:
            images = [im.to(device) for im in images]
            targets = [{k: v.to(device) for k, v in t.items()} for t in targets]
            optimizer.zero_grad(set_to_none=True)
            with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                loss_dict = model(images, targets)
                loss = sum(loss_dict.values())
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(params, 10.0)
            scaler.step(optimizer)
            scaler.update()
            total_loss += float(loss.item()); n_batches += 1
        scheduler.step()
        avg_loss = total_loss / max(n_batches, 1)
        val_map, val_aps = compute_map50(model, val_loader, device)
        row = {'epoch': ep, 'train_loss': round(avg_loss, 4), 'val_map50': round(val_map, 4),
               'seconds': round(time.time() - ep_t0, 1), 'val_ap': {k: round(v, 4) for k, v in val_aps.items()}}
        history.append(row)
        print(f"epoch {ep}/{args.epochs} loss={avg_loss:.4f} val_mAP50={val_map:.4f} "
              f"time={time.time()-ep_t0:.1f}s", flush=True)
        if val_map > best_map:
            best_map = val_map
            ckpt = {
                'model_state_dict': copy.deepcopy(model.state_dict()),
                'classes': CLASSES, 'name_cn': NAME_CN,
                'num_classes': len(CLASSES) + 1, 'val_map50': float(val_map),
                'best_epoch': ep, 'min_size': args.min_size, 'max_size': args.max_size,
            }
            torch.save(ckpt, out_path)
            print(f'  saved best -> {out_path} (val_mAP50={best_map:.4f})', flush=True)
        hist_path.write_text(json.dumps({'history': history, 'best_val_map50': best_map}, ensure_ascii=False, indent=2), encoding='utf-8')

    # 载入最佳权重在测试集上评估
    ckpt = torch.load(out_path, map_location=device, weights_only=False)
    model.load_state_dict(ckpt['model_state_dict'])
    test_map, test_aps = compute_map50(model, test_loader, device)
    print(f'TEST mAP@0.5 = {test_map:.4f}', flush=True)
    for k, v in sorted(test_aps.items(), key=lambda x: -x[1]):
        print(f'  {k}: {v:.4f}', flush=True)
    result = {
        'best_val_map50': best_map, 'test_map50': test_map,
        'test_ap': {k: round(v, 4) for k, v in test_aps.items()},
        'train_images': len(train_ds), 'val_images': len(val_ds), 'test_images': len(test_ds),
        'total_seconds': round(time.time() - t0, 1), 'history': history,
    }
    (BASE / 'results' / 'train_metrics.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print('done total_seconds=', round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    main()