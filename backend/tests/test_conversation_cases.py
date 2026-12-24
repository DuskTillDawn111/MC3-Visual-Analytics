import json
from backend.app.data import ROOT, dataset as d


def test_examples_use_original_order_and_distinct_text():
    cases = json.loads((ROOT / 'data/annotations/conversation_cases.json').read_text('utf8'))
    assert len(cases) >= 7
    for case in cases:
        rows = [d.message_index[f'Event_Communication_{i}'] for i in case['ids']]
        assert rows == sorted(rows, key=lambda r: r['timestamp'])
        assert len({r['content'] for r in rows}) == len(rows)
        assert all(d.nodes[a]['sub_type'] == d.nodes[b]['sub_type'] for a,b in case['pairs'])


def test_birdwatching_case_preserves_report_of_conservation_boats():
    cases = json.loads((ROOT / 'data/annotations/conversation_cases.json').read_text('utf8'))
    case = next(c for c in cases if c['ids'][:2] == [159,160])
    assert 'conservation boats' in d.message_index['Event_Communication_159']['content']
    assert 'just reported' in d.message_index['Event_Communication_160']['content']
    assert '#159' in case['summary'] and '转述' in case['summary']
