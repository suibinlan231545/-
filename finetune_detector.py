# -*- coding: utf-8 -*-
"""在第一阶段冻结主干训练之后，解冻 MobileNetV3 主干继续微调若干轮。"""
import argparse, copy, json, random, time
import numpy as np
import torch
from torch.utils.data import DataLoader
from fashion_model import CLASSES, NAME_CN, build_detector
from train_detector import DetectionDataset, collate_fn, compute_map50, BASE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--epochs', type=int, default=6)
    ap.add_argument('--batch-size', type=int, default=4)
    ap.add_argument('--lr-backbone', type=float, default=0.0002)
    ap.add_argument('--lr-head', type=float, default=0.001)
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--ckpt', default='models/fashion_detector_18class.pth')
    args = ap.parse_args()

    random.seed(42); np.random.seed(42); torch.manual_seed(42)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print('device:', device, flush=True)

    ckpt_path = BASE / args.ckpt
    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
    model = build_detector(num_classes=len(CLASSES) + 1, pretrained_coco=False)
    model.load_state_dict(ckpt['model_state_dict'])
    model.transform.min_size = (640,)
    model.transform.max_size = 960
    model.to(device)
    for p in model.parameters():
        p.requires_grad = True

    train_ds = DetectionDataset('train', augment=True)
    val_ds = DetectionDataset('val', augment=False)
    test_ds = DetectionDataset('test', augment=False)
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, collate_fn=collate_fn,
                              num_workers=args.workers, pin_memory=True)
    val_loader = DataLoader(val_ds, batch_size=2, shuffle=False, collate_fn=collate_fn,
                            num_workers=args.workers, pin_memory=True)
    test_loader = DataLoader(test_ds, batch_size=2, shuffle=False, collate_fn=collate_fn,
                             num_workers=args.workers, pin_memory=True)

    backbone_params = list(model.backbone.parameters())
    backbone_ids = {id(p) for p in backbone_params}
    head_params = [p for p in model.parameters() if id(p) not in backbone_ids]
    optimizer = torch.optim.SGD([
        {'params': backbone_params, 'lr': args.lr_backbone},
        {'params': head_params, 'lr': args.lr_head},
    ], momentum=0.9, weight_decay=5e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))

    hist_path = BASE / 'results' / 'train_history.json'
    old = json.loads(hist_path.read_text(encoding='utf-8')) if hist_path.exists() else {'history': []}
    best_map = float(ckpt.get('val_map50', -1.0))
    start_ep = int(ckpt.get('best_epoch', 10))
    history = old.get('history', [])
    t0 = time.time()
    for step in range(1, args.epochs + 1):
        ep = start_ep + step
        model.train()
        # 冻结 BatchNorm 统计量，避免小 batch 破坏预训练特征
        for m in model.modules():
            if isinstance(m, torch.nn.BatchNorm2d):
                m.eval()
        total_loss = 0.0; n = 0; ep_t0 = time.time()
        for images, targets in train_loader:
            images = [im.to(device) for im in images]
            targets = [{k: v.to(device) for k, v in t.items()} for t in targets]
            optimizer.zero_grad(set_to_none=True)
            with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                loss_dict = model(images, targets)
                loss = sum(loss_dict.values())
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 10.0)
            scaler.step(optimizer)
            scaler.update()
            total_loss += float(loss.item()); n += 1
        scheduler.step()
        avg_loss = total_loss / max(n, 1)
        val_map, val_aps = compute_map50(model, val_loader, device)
        row = {'epoch': ep, 'stage': 'unfreeze', 'train_loss': round(avg_loss, 4),
               'val_map50': round(val_map, 4), 'seconds': round(time.time() - ep_t0, 1),
               'val_ap': {k: round(v, 4) for k, v in val_aps.items()}}
        history.append(row)
        print(f"epoch {ep} loss={avg_loss:.4f} val_mAP50={val_map:.4f} time={time.time()-ep_t0:.1f}s", flush=True)
        if val_map > best_map:
            best_map = val_map
            ckpt = {
                'model_state_dict': copy.deepcopy(model.state_dict()),
                'classes': CLASSES, 'name_cn': NAME_CN, 'num_classes': len(CLASSES) + 1,
                'val_map50': float(val_map), 'best_epoch': ep,
                'min_size': 640, 'max_size': 960,
            }
            torch.save(ckpt, ckpt_path)
            print(f'  saved best -> {ckpt_path} (val_mAP50={best_map:.4f})', flush=True)
        hist_path.write_text(json.dumps({'history': history, 'best_val_map50': best_map}, ensure_ascii=False, indent=2), encoding='utf-8')

    ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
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
        'best_epoch': int(ckpt.get('best_epoch', 0)),
    }
    (BASE / 'results' / 'train_metrics.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print('done elapsed=', round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    main()