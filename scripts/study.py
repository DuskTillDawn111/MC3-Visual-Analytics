"""Deterministic robustness checks and an unlabelled pair-review worksheet."""
from collections import Counter
import csv
import json
import random
import networkx as nx
from sklearn.metrics import adjusted_rand_score
from backend.app.data import ROOT, dataset as d
from backend.app.conversations import INDEX, candidates, text_pairs, number
from backend.app.graph import graph
from scripts.evaluate_conversations import evaluate


def partition_check():
    base = {n['id']:n['community'] for n in graph({})['nodes']}
    results = []
    for mode in ('all','dedup','no_loops'):
        edges = Counter((r['sender'],r['receiver']) for r in d.messages
                        if (mode!='dedup' or d.content_message_ids[r['content']][0]==r['id'])
                        and (mode!='no_loops' or r['sender']!=r['receiver']))
        net = nx.Graph()
        for (a,b),w in sorted(edges.items()):
            net.add_edge(a,b,weight=w+net.get_edge_data(a,b,{}).get('weight',0))
        for seed in (0,7,42,99):
            groups = nx.community.louvain_communities(net,seed=seed,weight='weight')
            pred = {n:i for i,g in enumerate(groups) for n in g}
            names = sorted(pred)
            ari = adjusted_rand_score([base[n] for n in names],[pred[n] for n in names])
            results.append(dict(mode=mode,seed=seed,groups=len(groups),entities=len(names),ari=round(float(ari),4)))
    return results


def changes(a,b):
    rows = [(u,v) for u,v in text_pairs() if {u['receiver'],v['sender']}=={a,b}]
    days = [sum(u['date']==day for u,v in rows) for day in d.days]
    dedup = [(u,v) for u,v in rows if all(r['id']==d.content_message_ids[r['content']][0] for r in (u,v))]
    return dict(pair=[a,b],raw=len(rows),dedup=len(dedup),days=days,min_leave_day=len(rows)-max(days),
                ids=[[number(u),number(v)] for u,v in rows])


def rank_cases():
    methods = {'综合':lambda r:r['score'], '正文':lambda r:r['similarity'], '端点':lambda r:int(r['linked']),
               '仅时间':lambda r:-r['minutes'], '移除端点':lambda r:r['score']-.15*r['linked'],
               '移除问句':lambda r:r['score']-.08*r['question'], '移除正文':lambda r:r['score']-.65*r['similarity']}
    results = []
    for a,b in [(2,3),(161,162),(369,370),(370,371),(371,372),(442,443),(443,446),(728,730),(795,796),(862,864)]:
        pool = [r for r in candidates() if r['a']==a]
        target = next(r for r in pool if r['b']==b)
        ranks = {}
        for name,fn in methods.items():
            vals = [round(fn(r)-fn(target),4) for r in pool]
            ranks[name] = 1 + sum(v>0 for v in vals)+(vals.count(0)-1)/2
        results.append(dict(pair=[a,b],choices=len(pool),ranks=ranks))
    return results


def review_strata():
    for link in (False, True):
        for lo,hi in [(0,.05),(.05,.15),(.15,1.01)]:
            pool = [(p['a'],p['b']) for p in candidates() if p['linked']==link and lo<=p['similarity']<hi]
            yield link, lo, hi, pool


def review_set():
    rng = random.Random(42)
    pairs = []
    for _, _, _, pool in review_strata():
        pairs.extend(rng.sample(pool,10))
    rng.shuffle(pairs)
    return pairs


if __name__=='__main__':
    out = ROOT / 'work' / 'study'
    out.mkdir(parents=True,exist_ok=True)
    pairs = review_set()
    keys = [('Sam','The Intern'), ('Kelly','The Lookout'), ('Liam Thorne','The Middleman'),
            ('Nadia Conti','Boss'), ('Elise','Boss'), ('Elise','Mrs. Money'), ('Elise','The Accountant')]
    result = dict(source=d.source_hash, partitions=partition_check(), changes=[changes(*p) for p in keys],
                  controls=evaluate(), ranking=rank_cases(), review_keys=pairs)
    (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    with (out/'review-blank.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['序号','前文','后文','同一事项/背景相同/无关/待核','依据'])
        for i,(a,b) in enumerate(pairs,1):
            writer.writerow([i,INDEX[a]['content'],INDEX[b]['content'],'',''])
    print(out)
