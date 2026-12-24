"""Extract verbatim cues. Raw endpoints and observed timestamps remain immutable."""
from collections import Counter
from datetime import date, timedelta
from functools import lru_cache
import re
from .data import dataset as d


RULES = {
    '请求': r'\b(?:please|request\w*|need|could you|can you|bring|move|redirect|destroy|ensure)\b',
    '建议': r'\b(?:recommend\w*|suggest\w*|should|propose)\b',
    '计划': r"\b(?:will|meet(?:ing)?|plan\w*|scheduled|tomorrow|tonight)\b|['’]ll\b",
    '完成自述': r"\b(?:i|we)(?:['’]ve| have) (?:already )?(?!been\b)\w+(?:ed|en)\b|\b(?:i|we) (?:completed|finished|implemented|redirected|confirmed)\b",
    '观察': r'\b(?:spotted|noticed|observed|saw|detected|witnessed|photographed)\b',
    '转述': r'\b(?:reported|mentioned|told|said|according to|informed|says|confirms)\b',
    '疑问': r'\?', '保密': r'\b(?:discreet\w*|confidential\w*|under (?:the )?radar|destroy|untraceable|disguised|cover story)\b',
    '许可': r'\b(?:permits?|authoriz\w+|approv\w+|clearance)\b',
}
OBJECTS = r'\b(?:[\w-]+ (?:crates?|equipment|tools|microphones|structures)|crates?|documents?|documentation|manifests?|permits?|patrols?|corridors?|payments?|evidence|photos?|lighting|operations|transponders?|ROV)\b'
PLACES = r'\b(?:Nemo Reef|(?:Haacklee|Paackland|Himark) Harbor|Himark|marina(?: office)?|southwest|northwest|southeast|northeast|(?:south|north|east|west) dock|lighthouse)\b'
CLOCK = re.compile(r'(?<![\w#-])(?:(1[0-2]|0?[1-9])(?::([0-5]\d))?\s*([ap])\.?m\.?|(2[0-3]|[01]\d):?([0-5]\d))(?!\w)', re.I)


def clocks(content: str, sent: str) -> list[dict]:
    found = []
    for clause in re.split(r'(?<![aApP]\.[mM])[.!?;]+\s+', content):
        for match in CLOCK.finditer(clause):
            h, m, suffix, hh, mm = match.groups()
            if suffix:
                hh, mm = int(h) % 12 + 12 * (suffix.lower() == 'p'), m or '00'
            markers = {offset for word, offset in [('tomorrow', 1), ('today', 0), ('tonight', 0), ('yesterday', -1)]
                       if re.search(rf'\b{word}\b', clause, re.I)}
            day = (date.fromisoformat(sent) + timedelta(days=markers.pop())).isoformat() if len(markers) == 1 and len(list(CLOCK.finditer(clause))) == 1 else None
            found.append(dict(quote=match[0], day=day, clock=f'{int(hh):02}:{mm}'))
    return found


def annotate(row: dict) -> dict:
    text = row['content']
    flags = [c['code'] for c in d.message_checks(row)]
    if not row['evidence_ids']:
        flags.append('no_target')
    signals = [dict(label=k, quote=m[0]) for k, pattern in RULES.items() if (m := re.search(pattern, text, re.I))]
    def unique(pattern):
        return list(dict.fromkeys(re.findall(pattern, text, re.I)))
    return dict(**row, flags=flags, signals=signals, review='自动提取', times=clocks(text, row['date']),
                places=unique(PLACES), objects=unique(OBJECTS), permits=unique(r'\b[A-Z]{2}-\d{4}\b'),
                relatives=unique(r'\b(?:tomorrow|today|tonight|yesterday|next week)\b'),
                copies=[i for i in d.content_message_ids[text] if i != row['id']])


@lru_cache(maxsize=1)
def audit():
    rows = [annotate(r) for r in d.messages]
    return dict(source=d.source_hash, rows=rows, counts=dict(Counter(k for r in rows for k in r['flags'])))
