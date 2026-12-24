"""Score two independently completed copies of the frozen MC3 pair worksheet."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from scripts.study import INDEX, d, review_set, review_strata

LABELS = ('同一事项', '背景相同', '无关', '待核')


def read_sheet(path, pairs):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.reader(stream)
        if next(rows, []) != ['序号', '前文', '后文', '/'.join(LABELS), '依据']:
            raise ValueError(f'{path.name}：请保留模板表头')
        labels = {}
        for line, row in enumerate(rows, 2):
            if len(row) != 5 or not row[0].isdecimal() or not 1 <= int(row[0]) <= len(pairs):
                raise ValueError(f'{path.name} 第 {line} 行：序号或列数有误')
            i = int(row[0])
            if i in labels or row[1:3] != [INDEX[n]['content'] for n in pairs[i-1]]:
                raise ValueError(f'{path.name} 序号 {i}：重复或原文错位')
            if row[3].strip() not in LABELS or not row[4].strip():
                raise ValueError(f'{path.name} 序号 {i}：请填写有效分类和依据')
            labels[i] = row[3].strip()
        if len(labels) != len(pairs):
            raise ValueError(f'{path.name}：仅有 {len(labels)}/{len(pairs)} 条')
        return [labels[i+1] for i in range(len(pairs))]


def agreement(a, b, weights):
    joint = Counter()
    for x, y, w in zip(a, b, weights, strict=True):
        joint[x, y] += w
    total = sum(joint.values())
    observed = sum(joint[x, x] for x in LABELS) / total
    chance = sum(sum(joint[x, y] for y in LABELS)*sum(joint[y, x] for y in LABELS)
                 for x in LABELS) / total**2
    return dict(agreement=round(observed, 5),
                kappa=round((observed-chance)/(1-chance), 5) if chance < 1-1e-12 else None)


def score(left, right):
    if left.samefile(right):
        raise ValueError('请分别提供两份独立答卷')
    pairs = review_set()
    a, b = (read_sheet(path, pairs) for path in (left, right))
    strata, weights = [], {}
    for linked, lo, hi, pool in review_strata():
        selected = set(pool).intersection(pairs)
        for pair in selected:
            weights[pair] = len(pool) / len(selected)
        strata.append(dict(linked=linked, similarity=[lo, hi], population=len(pool), sample=len(selected)))
    return dict(source=d.source_hash, n=len(pairs), strata=strata, sample=agreement(a,b,[1]*len(a)),
                population_weighted=agreement(a,b,[weights[p] for p in pairs]),
                disagreements=[dict(row=i, pair=pair, left=x, right=y)
                               for i, (pair,x,y) in enumerate(zip(pairs,a,b), 1) if x != y])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('left', type=Path)
    cli.add_argument('right', type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(score(args.left, args.right), ensure_ascii=False, indent=2))
    except (OSError, ValueError, csv.Error) as error:
        cli.error(str(error))
