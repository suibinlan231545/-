# -*- coding: utf-8 -*-
import json, pyarrow.parquet as pq, pathlib, collections
base=pathlib.Path(__file__).resolve().parent.parent
d=json.load(open(base/'data/fp300/annotations_coco.json',encoding='utf-8'))
cats={c['id']:c['name'] for c in d['categories']}
im1=[im for im in d['images'] if im['id']==1][0]
anns=[a for a in d['annotations'] if a['image_id']==1]
print('fp image',im1,'anns',len(anns))
print([(cats[a['category_id']],a['bbox']) for a in anns])
t=pq.read_table(base/'_retrain/fashionpedia_val.parquet').to_pylist()
r=[x for x in t if x['image_id']==18212][0]
print('parquet',r['image_id'],r['width'],r['height'],'n',len(r['objects']['category']))
print([(i,c,list(b)) for i,c,b in zip(r['objects']['bbox_id'],r['objects']['category'],r['objects']['bbox'])][:20])
# compare image bytes hash
b0=r['image']['bytes']
imgs=base/'data/fp300/images/fp_0001.jpg'
print('bytes eq', b0==imgs.read_bytes(), len(b0), imgs.stat().st_size)