from backend.app.conversations import candidates
from scripts.study import partition_check, changes, review_set, rank_cases


def test_study_outputs():
    assert len(partition_check()) >= 6
    results=changes('Sam','The Intern')
    assert 0 < results['dedup'] <= results['raw']
    assert sum(results['days']) == results['raw']
    assert results['min_leave_day'] == results['raw'] - max(results['days'])
    pairs=review_set()
    assert len(pairs)==60 and len(set(pairs))==60
    assert set(pairs) <= {(p['a'],p['b']) for p in candidates()}
    assert len(rank_cases())>=4


def test_review_scoring_uses_frozen_text_and_sampling_weights(tmp_path):
    import csv
    import pytest
    from scripts.score_reviews import LABELS, INDEX, agreement, score
    pairs = review_set()
    left, right = tmp_path/'a.csv', tmp_path/'b.csv'
    def write(path, first, swap=False):
        with path.open('w', encoding='utf8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['序号','前文','后文','/'.join(LABELS),'依据'])
            for i, (x,y) in enumerate(pairs, 1):
                writer.writerow([i, INDEX[y if swap else x]['content'], INDEX[y]['content'],
                                 first if i==1 else LABELS[i%4], 'test'])
    write(left,'同一事项')
    write(right,'同一事项')
    assert score(left,right)['population_weighted']['kappa']==1
    write(right,'待核')
    report=score(left,right)
    assert sum(s['population'] for s in report['strata'])==1551
    assert report['sample']['agreement']==round(59/60,5)
    assert report['disagreements'][0]['pair']==pairs[0]
    assert agreement(['待核'],['待核'],[1])['kappa'] is None
    with pytest.raises(ValueError,match='独立答卷'):
        score(left,left)
    write(right,'')
    with pytest.raises(ValueError,match='有效分类'):
        score(left,right)
    write(right,'无关',True)
    with pytest.raises(ValueError,match='原文错位'):
        score(left,right)
