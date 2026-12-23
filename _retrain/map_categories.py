# -*- coding: utf-8 -*-
import json, pyarrow.parquet as pq, pathlib, collections
base=pathlib.Path(__file__).resolve().parent.parent
d=json.load(open(base/'data/fp300/annotations_coco.json',encoding='utf-8'))
cats={c['id']:c['name'] for c in d['categories']}
rows=pq.read_table(base/'_retrain/fashionpedia_val.parquet').to_pylist()
raw=collections.Counter()
for r in rows:
    raw.update(i+1 for i in (r['objects']['category'] or []))
for i in sorted(cats):
    print(i, raw[i], cats[i])
print('total images',len(rows),'total raw anns',sum(raw.values()))
mapping={
 'top':[1,2,3,4,6],
 'jacket':[5],
 'coat':[10,13],
 'dress':[11],
 'jumpsuit':[12],
 'pants':[7],
 'shorts':[8],
 'skirt':[9],
 'shoe':[24],
 'socks_tights':[21,22,23],
 'bag':[25],
 'belt':[20],
 'hat':[15,16],
 'glasses':[14],
 'tie':[17],
 'scarf':[26],
 'glove':[18],
 'watch':[19],
}
print('--- mapped ---')
for k,ids in mapping.items():
    print(k, sum(raw[i] for i in ids))
# image coverage of mapped classes
cover=collections.Counter()
box_total=0
for r in rows:
    ms={k for k,ids in mapping.items() if set(i+1 for i in (r['objects']['category'] or [])) & set(ids)}
    for k in ms: cover[k]+=1
    box_total+=sum(1 for i in (r['objects']['category'] or []) if (i+1) in {x for v in mapping.values() for x in v})
print('mapped boxes',box_total)
print('image coverage',dict(cover))