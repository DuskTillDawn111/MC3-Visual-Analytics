"""Chronological leads and reversible counterfactuals over the original projection."""
from datetime import datetime
from functools import lru_cache
from itertools import pairwise
import json
from .data import ROOT, dataset as d
from .topics import topic_features


def number(row):
    return int(row['id'].rsplit('_', 1)[1])


INDEX = {number(m): m for m in d.messages}


@lru_cache(maxsize=1)
def _leads():
    matrix, terms = topic_features()
    scores = (matrix @ matrix.T).toarray()
    weights = [dict(zip(v.indices, v.data)) for v in matrix]
    times = [datetime.fromisoformat(m['timestamp']) for m in d.messages]
    rows = []
    for i, a in enumerate(d.messages):
        for j in range(i+1, len(times)):
            gap = (times[j] - times[i]).total_seconds() / 60
            if gap > 30:
                break
            b = d.messages[j]
            if not gap or a['content'] == b['content']:
                continue
            link = a['receiver'] == b['sender']
            answer = '?' in a['content'] and '?' not in b['content']
            common = sorted(weights[i].keys() & weights[j].keys(), key=lambda k: (-weights[i][k]*weights[j][k], k))
            lexical = float(scores[i,j])
            score = .65*lexical + .15*link + .12/(1+gap/5) + .08*answer
            rows.append(dict(a=number(a), b=number(b), minutes=gap, linked=link, question=answer,
                             shared=[str(terms[k]) for k in common[:5]], similarity=round(lexical, 5), score=round(score, 5)))
    return sorted(rows, key=lambda p: (-p['score'], p['minutes'], p['a'], p['b']))


def candidates(minutes=10):
    return [p for p in _leads() if p['minutes'] <= minutes]


@lru_cache(maxsize=1)
def text_pairs():
    # Hold candidate selection fixed when testing alternate endpoint assignments.
    return [(INDEX[p['a']], INDEX[p['b']]) for p in candidates() if p['similarity'] >= .10]


def compare(ids, pairs):
    mapping = dict(pairs)
    def project(name):
        return mapping.get(name, name)
    def linked(a,b):
        return project(a['receiver']) == project(b['sender'])
    links = [linked(INDEX[a], INDEX[b]) for a,b in pairwise(ids)]
    changed = [i for i,(a,b) in enumerate(pairwise(ids)) if links[i] and INDEX[a]['receiver'] != INDEX[b]['sender']]
    conflicts = [number(r) for r in d.messages if r['sender'] != r['receiver'] and project(r['sender']) == project(r['receiver'])]
    daily = {day: [] for day in d.days}
    for a,b in text_pairs():
        if a['receiver'] != b['sender'] and linked(a,b):
            daily[a['date']].append([number(a),number(b)])
    return dict(connected=sum(links), links=links, changed=changed, conflicts=conflicts, daily=list(daily.values()))


@lru_cache(maxsize=1)
def examples():
    cases = json.loads((ROOT / 'data/annotations/conversation_cases.json').read_text('utf8'))
    for case in cases:
        variants = []
        for mask in range(1 << len(case['pairs'])):
            pairs = [p for i,p in enumerate(case['pairs']) if mask & (1 << i)]
            if len({n for pair in pairs for n in pair}) == 2*len(pairs):
                variants.append(dict(mask=mask, **compare(case['ids'], pairs)))
        case['variants'] = variants
    return cases
