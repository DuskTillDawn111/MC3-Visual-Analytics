"""Run from root: python -m scripts.audit_messages"""
import json
from backend.app.data import ROOT
from backend.app.quality import audit

if __name__ == '__main__':
    report = audit()
    path = ROOT / 'work' / 'message-audit.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    print(path, len(report['rows']), report['counts'])
