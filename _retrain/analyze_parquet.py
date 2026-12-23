# -*- coding: utf-8 -*-
import json, pyarrow.parquet as pq, collections, pathlib
base = pathlib.Path(__file__).resolve().parent.parent
d = json.load(open(base/'data/fp300/annotations_coco.json', encoding='utf-8'))
cats = {c['id']: c['name'] for c in d['categories']}
print('fp cats first', list(cats.items())[:6])
t = pq.read_table(base/'_retrain/fashionpedia_val.parquet')
rows = t.to_pylist()
c = collections.Counter(); empty = 0; ids = set()
for r in rows:
    o = r['objects'] or {}
    cl = o.get('category') or []
    n = len(cl)
    c.update(cl)
    empty += (n == 0)
    ids.update(cl)
print('rows', len(rows), 'empty', empty, 'uniq cats', len(ids), 'minmax', min(ids), max(ids))
for i, n in c.most_common():
    print(i, n, cats.get(i, cats.get(i+1, '?')))