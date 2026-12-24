from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_lab():
    r = client.get('/api/investigation')
    assert r.status_code == 200
    a = r.json()
    assert len(a['rows']) == 584 and len(a['cases']) == 7
    assert len(a['days']) == 14 and sum(len(day['bridges']) for day in a['days']) == 120
    assert sum(day['first_sender']=='The Lookout' for day in a['days']) == 13
    assert sum(sum(len(g) for g in day['internal']) for day in a['days']) == 464
    assert sum(sum(len(t) for t in g['topics']) for g in a['groups']) == 464
    assert len(a['weeks']) == 2 and all(w['members'] for w in a['weeks'])
    assert len(a['rows'][0]['flags']) >= 0


def test_discover():
    assert client.get('/api/conversations?minutes=31').status_code == 422
    r = client.get('/api/conversations?minutes=5').json()
    assert len(r) == 908 and all(p['minutes'] <= 5 for p in r)


def test_briefs_ground_every_claim_and_compare_weeks():
    a = client.get('/api/investigation').json()
    assert len(a['briefs']) == 4
    ids = {int(r['id'].split('_')[-1]) for r in a['rows']}
    for b in a['briefs']:
        assert len(b['points']) >= 3
        for p in b['points']:
            assert p['text'] and p['ids'] and set(p['ids']) <= ids
    boss = a['rankings'][0]
    assert boss['alias']=='Boss'
    assert [x[0]['candidate'] for x in boss['periods']] == ['Nadia Conti','Samantha Blake','Nadia Conti']
    assert a['rankings'][-1]['periods'][0][0]['candidate']=='Neptune'
