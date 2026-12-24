from backend.app.data import dataset as d
from backend.app.quality import audit, annotate, clocks


def test_full_audit():
    a = audit()
    assert a['source'] == d.source_hash and len(a['rows']) == 584
    assert a['counts']['self_loop'] == 31 and a['counts']['duplicate_content'] == 8
    assert a['counts']['no_target'] == 81
    assert sum('CR-7844' in r['permits'] for r in a['rows']) == 19
    for r in a['rows']:
        assert all(s['quote'] in r['content'] for s in r['signals'] + r['times'])
        assert d.message_index[r['id']]['sender'] == r['sender']
    assert 'speaker_mismatch' in annotate(d.message_index['Event_Communication_521'])['flags']


def test_reference_dates_are_local_to_clause():
    row = annotate(d.message_index['Event_Communication_528'])
    assert row['times'][0]['day'] == '2040-10-09' and row['times'][0]['clock'] == '05:00'
    assert clocks('Meet 2100. Tomorrow at 10AM. Permit CR-7844, 40%.', '2040-10-12') == [
        dict(quote='2100', day=None, clock='21:00'), dict(quote='10AM', day='2040-10-13', clock='10:00')]


def test_progress_is_not_completion():
    assert '完成自述' not in [s['label'] for s in annotate(d.message_index['Event_Communication_378'])['signals']]
    assert '完成自述' in [s['label'] for s in annotate(d.message_index['Event_Communication_535'])['signals']]
    assert clocks('Meet at 7 a.m. tomorrow. Permit NR-1045.', '2040-10-08')[0]['day']=='2040-10-09'


def test_named_harbors_exclude_verbs_and_articles():
    for i, phrase in [(529, 'ensure Harbor'), (535, 'redirected Harbor'), (441, 'the harbor')]:
        assert phrase not in annotate(d.message_index[f'Event_Communication_{i}'])['places']
    assert 'Haacklee Harbor' in annotate(d.message_index['Event_Communication_330'])['places']
