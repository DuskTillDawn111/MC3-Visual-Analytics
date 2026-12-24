"""Read-only investigation workspace, tied to the same archive as /api/evidence."""
from functools import lru_cache
from typing import Annotated
from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from .conversations import candidates, examples, number
from .data import dataset as d
from .graph import graph
from .quality import audit
from .topics import topics
from .briefs import briefs, rankings

router = APIRouter(prefix='/api')


@router.get('/conversations')
def discover(minutes: Annotated[int, Query(ge=1, le=30)] = 10):
    return JSONResponse(candidates(minutes))


@router.get('/investigation')
@lru_cache(maxsize=1)
def investigation():
    model = topics({})
    groups = [dict(names=g['representatives'], members=g['members'], topics=[[] for _ in model['topics']])
              for g in graph({})['communities']]
    membership = {n:i for i,g in enumerate(groups) for n in g['members']}
    labels = {a['message_id']: a['topic_id'] for a in model['assignments']}
    days = []
    for date in d.days:
        rows = [r for r in d.messages if r['date']==date]
        buckets = [[] for _ in groups]
        bridges = []
        for r in rows:
            i = membership[r['sender']]
            if i == membership[r['receiver']]:
                buckets[i].append(number(r))
                if (label := labels[r['id']]) is not None:
                    groups[i]['topics'][label].append(number(r))
            else:
                bridges.append(number(r))
        days.append(dict(date=date, first=number(rows[0]), first_sender=rows[0]['sender'],
                         internal=buckets, bridges=bridges, total=len(rows)))
    weeks = []
    for start,end in [(d.days[0],d.days[6]),(d.days[7],d.days[-1])]:
        partition = graph(dict(start=start, end=end))['communities']
        weeks.append(dict(start=start, end=end, members=[g['members'] for g in partition]))
    return JSONResponse(dict(**audit(), days=days, groups=groups, weeks=weeks, cases=examples(),
                             briefs=briefs(days, groups), rankings=rankings(), terms=[t['keywords'][:4] for t in model['topics']]))
