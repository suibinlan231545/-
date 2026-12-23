# -*- coding: utf-8 -*-
"""把 Fashionpedia val 1158 张图片整理成 18 类检测数据集（COCO 格式）。"""
import json, pathlib, collections, random, shutil, hashlib
import pyarrow.parquet as pq

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / 'data' / 'fp1158'
IMG_DIR = OUT / 'images'
SPLIT_DIR = OUT / 'splits'
IMG_DIR.mkdir(parents=True, exist_ok=True)
SPLIT_DIR.mkdir(parents=True, exist_ok=True)

# 原始 Fashionpedia 46 类（1-based）到 18 个检测类别的映射
CLASS_MAP = {
    'top': [1, 2, 3, 4, 6],
    'jacket': [5],
    'coat': [10, 13],
    'dress': [11],
    'jumpsuit': [12],
    'pants': [7],
    'shorts': [8],
    'skirt': [9],
    'shoe': [24],
    'socks_tights': [21, 22, 23],
    'bag': [25],
    'belt': [20],
    'hat': [15],
    'glasses': [14],
    'headwear': [16],
    'glove': [18],
    'watch': [19],
    'scarf': [26],
}
NAME_CN = {
    'top': '上衣', 'jacket': '夹克', 'coat': '大衣/斗篷', 'dress': '连衣裙',
    'jumpsuit': '连体裤', 'pants': '裤子', 'shorts': '短裤', 'skirt': '裙子',
    'shoe': '鞋', 'socks_tights': '袜子/打底裤', 'bag': '包', 'belt': '腰带',
    'hat': '帽子', 'glasses': '眼镜', 'headwear': '头饰', 'glove': '手套',
    'watch': '手表', 'scarf': '围巾',
}
classes = list(CLASS_MAP.keys())
raw_to_new = {}
for new_id, name in enumerate(classes, start=1):
    for old in CLASS_MAP[name]:
        raw_to_new[old] = new_id

rows = pq.read_table(BASE / '_retrain' / 'fashionpedia_val.parquet').to_pylist()
# 为可复现实验固定顺序：按 image_id 排序
rows.sort(key=lambda r: r['image_id'])

images = []
annotations = []
ann_id = 1
for idx, r in enumerate(rows, start=1):
    fn = f'fp_{idx:04d}.jpg'
    p = IMG_DIR / fn
    img_bytes = r['image']['bytes']
    if not p.exists() or p.stat().st_size != len(img_bytes):
        p.write_bytes(img_bytes)
    images.append({
        'id': idx, 'file_name': fn, 'width': r['width'], 'height': r['height'],
        'source_image_id': r['image_id'],
    })
    obj = r['objects'] or {}
    cats = obj.get('category') or []
    bboxes = obj.get('bbox') or []
    areas = obj.get('area') or []
    for old0, box, area in zip(cats, bboxes, areas):
        new_id = raw_to_new.get(int(old0) + 1)
        if new_id is None:
            continue
        x1, y1, x2, y2 = [float(v) for v in box]
        W, H = float(r['width']), float(r['height'])
        x1 = max(0.0, min(W - 1.0, x1)); y1 = max(0.0, min(H - 1.0, y1))
        x2 = max(x1 + 1.0, min(W, x2)); y2 = max(y1 + 1.0, min(H, y2))
        w, h = x2 - x1, y2 - y1
        if w <= 1 or h <= 1:
            continue
        annotations.append({
            'id': ann_id, 'image_id': idx, 'category_id': new_id,
            'bbox': [round(x1, 2), round(y1, 2), round(w, 2), round(h, 2)],
            'area': round(w * h, 2), 'iscrowd': 0,
        })
        ann_id += 1

# 随机划分 train/val/test = 80% / 10% / 10%，固定种子
random.seed(42)
ids = [im['id'] for im in images]
random.shuffle(ids)
n_test = round(len(ids) * 0.1)
n_val = round(len(ids) * 0.1)
test_ids = sorted(ids[:n_test])
val_ids = sorted(ids[n_test:n_test + n_val])
train_ids = sorted(ids[n_test + n_val:])
(SPLIT_DIR / 'train_ids.txt').write_text('\n'.join(map(str, train_ids)), encoding='utf-8')
(SPLIT_DIR / 'val_ids.txt').write_text('\n'.join(map(str, val_ids)), encoding='utf-8')
(SPLIT_DIR / 'test_ids.txt').write_text('\n'.join(map(str, test_ids)), encoding='utf-8')

coco = {
    'info': {
        'description': 'Fashionpedia val subset for course project, 18-class detection',
        'version': '1.0', 'license': 'CC BY 4.0',
    },
    'licenses': [{'id': 1, 'name': 'CC BY 4.0', 'url': 'https://creativecommons.org/licenses/by/4.0/'}],
    'categories': [
        {'id': i, 'name': name, 'name_cn': NAME_CN[name], 'supercategory': 'fashion'}
        for i, name in enumerate(classes, start=1)
    ],
    'images': images,
    'annotations': annotations,
}
(OUT / 'annotations_coco.json').write_text(json.dumps(coco, ensure_ascii=False, indent=1), encoding='utf-8')
# 清单
lines = ['编号,文件名,来源,原图ID,宽,高,目标数,类别']
cnt_by_img = collections.Counter(a['image_id'] for a in annotations)
cnt_by_img_cats = collections.defaultdict(list)
for a in annotations:
    cnt_by_img_cats[a['image_id']].append(classes[a['category_id'] - 1])
cat_names = {c['id']: c['name'] for c in coco['categories']}
for im in images:
    cats = '; '.join(sorted(set(cnt_by_img_cats[im['id']])))
    lines.append(f"{im['id']:04d},{im['file_name']},Fashionpedia val,{im['source_image_id']},{im['width']},{im['height']},{cnt_by_img[im['id']]},\"{cats}\"")
(OUT / 'dataset_manifest.csv').write_text('\n'.join(lines), encoding='utf-8')

# 统计
cnt = collections.Counter(a['category_id'] for a in annotations)
print('images', len(images), 'annotations', len(annotations), 'classes', len(classes))
print('split', len(train_ids), len(val_ids), len(test_ids))
for i, name in enumerate(classes, start=1):
    print(i, name, NAME_CN[name], cnt[i], 'imgs', len({a['image_id'] for a in annotations if a['category_id'] == i}))