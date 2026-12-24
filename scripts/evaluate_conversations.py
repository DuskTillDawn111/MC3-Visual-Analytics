"""Descriptive controls on curated examples, plus an out-of-case day check."""
from itertools import pairwise
import random
from statistics import mean
from backend.app.conversations import INDEX, examples, candidates, text_pairs
from backend.app.data import dataset as d


def evaluate():
    rng = random.Random(42)
    people = sorted({r[k] for r in d.messages for k in ('sender','receiver') if d.nodes[r[k]]['sub_type']=='Person'})
    results = []
    for case in examples():
        ids = case['ids']
        day = INDEX[ids[0]]['date']
        def count(seq, pairs):
            aliases = dict(pairs)
            def f(key):
                return aliases.get(key, key)
            return sum(f(INDEX[a]['receiver']) == f(INDEX[b]['sender']) for a,b in pairwise(seq))
        for variant in case['variants'][1:]:
            pairs = [p for i,p in enumerate(case['pairs']) if variant['mask'] & (1<<i)]
            null, shuffle = [], []
            for _ in range(500):
                names = rng.sample(people, len(pairs)*2)
                null.append(count(ids, zip(names[::2], names[1::2])))
                shuffle.append(count(rng.sample(ids, len(ids)), pairs))
            other = [len(v) for day_key,v in zip(d.days,variant['daily']) if day_key != day]
            results.append(dict(case=case['name'], mask=variant['mask'], observed=variant['connected'],
                                random_mean=mean(null), shuffled_mean=mean(shuffle), other_days=sum(n>0 for n in other),
                                other_links=sum(other), direct=len(variant['conflicts'])))
    return results


if __name__ == '__main__':
    print('text pairs', len(text_pairs()))
    for window in (3, 5, 10, 20, 30):
        pool = candidates(window)
        print(window, len(pool), sum(p['similarity'] >= .10 for p in pool))
    for row in evaluate():
        print(*row.values())
