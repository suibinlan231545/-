# -*- coding: utf-8 -*-
import json, pyarrow.parquet as pq, pathlib, collections
base=pathlib.Path(__file__).resolve().parent.parent
d=json.load(open(base/'data/fp300/annotations_coco.json',encoding='utf-8'))
src_ids={im['source_image_id'] for im in d['images']}
rows=pq.read_table(base/'_retrain/fashionpedia_val.parquet').to_pylist()
print('rows',len(rows),'unique image_ids',len({r['image_id'] for r in rows}),'src_ids',len(src_ids))
sub=[r for r in rows if r['image_id'] in src_ids]
print('matched',len(sub))
c=collections.Counter()
for r in sub: c.update(r['objects']['category'] or [])
print('parquet subset shoe(23)=',c[23],'sock(22)=',c[22],'top(1)=',c[1],'dress(10)=',c[10],'total',sum(c.values()))
cd=collections.Counter(a['category_id'] for a in d['annotations'])
print('existing shoe=24:',cd[24],'sock=23:',cd[23],'top=2:',cd[2],'dress=11:',cd[11],'total',sum(cd.values()))
# print image 1 parquet cats vs existing
print('img1 parquet cats', [r for r in rows if r['image_id']==18212][0]['objects']['category'])
print('img1 existing cats', [a['category_id'] for a in d['annotations'] if a['image_id']==1])