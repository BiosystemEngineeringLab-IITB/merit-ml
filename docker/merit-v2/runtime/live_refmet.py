"""Chemical reference inputs fetched directly for a new local assessment.

No study identifiers, metabolite queries or user edits are sent to these global
endpoints. Bodies exist only in the user's temporary run, never release assets.
"""
from __future__ import annotations
import json
import hashlib
import csv
from pathlib import Path

REQUESTS = (
    ('https://www.metabolomicsworkbench.org/rest/refmet/all/', 'reference/refmet_all.json'),
    ('https://www.metabolomicsworkbench.org/rest/refmet/all_ids', 'reference/refmet_all_ids.json'),
    ('https://www.metabolomicsworkbench.org/databases/refmet/refmet_download.php', 'reference/refmet_download.csv'),
)


def compact_names(fetcher):
    """Retain only membership names; explicitly distinguish this from the raw body."""
    p=Path(fetcher.root)/'reference/refmet_all.json'
    r=next((x for x in reversed(fetcher.entries) if x['file']=='reference/refmet_all.json'),None)
    if not r or r.get('http_status')!=200 or r.get('error') or not p.exists():return
    value=json.loads(p.read_text())
    rows=list(value.values()) if isinstance(value,dict) else value
    if not isinstance(rows,list) or not rows:raise ValueError('Empty or malformed RefMet name reference')
    if not r.get('retained_view') and any(not isinstance(x,dict) or not str(x.get('name') or '').strip() for x in rows):
        raise ValueError('Unexpected RefMet name record schema')
    names=[str(x.get('name') or '') if isinstance(x,dict) else str(x) for x in rows]
    raw=json.dumps(names,ensure_ascii=False,separators=(',',':')).encode()
    p.write_bytes(raw)
    r.update(retained_view='RefMet name-only lookup; not the raw response body',
             retained_sha256=hashlib.sha256(raw).hexdigest(),retained_bytes=len(raw))


def finish(fetcher, *, required=True):
    """Record success/failure explicitly. Never substitute an older database."""
    latest = {r['file']: r for r in fetcher.entries}
    if required:
        for _,name in REQUESTS:
            r=latest.get(name,{})
            if r.get('http_status')!=200 or r.get('error'):continue
            try:
                p=Path(fetcher.root)/name
                if name.endswith('.csv'):
                    with p.open() as f:columns=set(csv.DictReader(f).fieldnames or [])
                    if not {'refmet_name','super_class','main_class','sub_class'}<=columns:raise ValueError('Unexpected RefMet class fields')
                else:
                    v=json.loads(p.read_text());rows=list(v.values()) if isinstance(v,dict) else v
                    if not isinstance(rows,list) or not rows:raise ValueError('Empty RefMet reference')
                    valid=(all(isinstance(x,str) and x.strip() for x in rows) if name.endswith('refmet_all.json') else
                           all(isinstance(x,dict) and str(x.get('name') or '').strip() for x in rows))
                    if not valid:raise ValueError('Unexpected RefMet record schema')
            except (OSError,ValueError,TypeError) as e:
                r['error']='Current RefMet reference unavailable: '+str(e)
    files = {}
    for url, name in REQUESTS:
        r = latest.get(name, {})
        files[name] = {k: r.get(k) for k in ('url', 'sha256', 'bytes', 'http_status', 'started_utc', 'finished_utc', 'error', 'retained_view', 'retained_sha256', 'retained_bytes')}
    ok = all(r['http_status'] == 200 and not r['error'] and r['sha256'] for r in files.values()) if required else False
    policy = {'policy': 'live_refmet', 'status': 'complete' if ok else 'not_assessed',
              'scope': 'RefMet fetched directly from Workbench for this assessment; no bundled reference fallback',
              'reason': None if ok else 'Current RefMet reference was not requested or could not be retrieved completely.',
              'files': files}
    target = Path(fetcher.root) / 'reference/reference_policy.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(policy, indent=2))
    fetcher.save()
    return policy


def fetch(fetcher, *, required=True):
    if required:
        for url, name in REQUESTS:
            fetcher.get(url, name)
            if name=='reference/refmet_all.json':
                try:compact_names(fetcher)
                except (OSError,ValueError,TypeError) as e:
                    fetcher.entries[-1]['error']='Current RefMet reference unavailable: '+str(e)
    return finish(fetcher, required=required)
