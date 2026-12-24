from backend.app.conversations import candidates, compare, examples


def test_projection_and_conflicts():
    case = examples()[0]
    assert [s['connected'] for s in case['variants']] == [0, 2, 1, 3]
    assert case['variants'][3]['changed'] == [0, 1, 2]
    assert [s['mask'] for s in examples()[5]['variants']] == [0, 1, 2]
    assert all(len(v['daily']) == 14 for v in case['variants'])
    assert compare([441,442], [])['connected'] == 0


def test_ranked_pairs():
    rows = candidates(10)
    assert all(0 < p['minutes'] <= 10 for p in rows)
    assert all({p['a'],p['b']} != {866,867} for p in rows)
    assert next(p for p in rows if (p['a'],p['b']) == (442,443))['shared']
    assert not any(p['minutes'] > 2 for p in candidates(2))
