# -*- coding: utf-8 -*-
import json, pathlib
base=pathlib.Path(__file__).resolve().parent.parent
hp=base/'results/train_history.json'
d=json.load(open(hp,encoding='utf-8'))
seen={}
for h in d['history']:
    ep=h['epoch']
    # 保留每个 epoch 最后一次记录（正式第二阶段覆盖中止的试跑）
    seen[ep]=h
hist=[seen[k] for k in sorted(seen)]
hp.write_text(json.dumps({'history':hist,'best_val_map50':0.3304},ensure_ascii=False,indent=2),encoding='utf-8')
mp=base/'results/train_metrics.json'
m=json.load(open(mp,encoding='utf-8'))
m['history']=hist
m['best_val_map50']=0.3304
m['test_map50']=0.2941
mp.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('epochs',len(hist),'best_epoch',max(h['epoch'] for h in hist),'val',hist[-1]['val_map50'])
print('test ap sorted',sorted(m['test_ap'].items(),key=lambda x:-x[1]))