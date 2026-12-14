#!/usr/bin/env python3
"""Validation de cohérence et de traçabilité, bibliothèque standard uniquement."""
from pathlib import Path
from datetime import date
import json, re
ROOT=Path(__file__).resolve().parent
L=lambda p: json.loads((ROOT/p).read_text(encoding='utf-8'))
a,c,e,r,s,t=[L(f'data/{x}.json') for x in ('actors','claims','evidence','relations','sources','timeline')]
m,ct,cc,tax=[L(p) for p in ('data/meta.json','data/content.json','data/cards-content.json','config/taxonomy.json')]
cutoff=date.fromisoformat(m['last_updated'])
def index(items):
 out={x['id']:x for x in items};assert len(out)==len(items),'Identifiants dupliqués';return out
A,C,E,R,S,T=map(index,(a,c,e,r,s,t))
def proofs(ids,label):
 assert ids and set(ids)<=E.keys(),f'Preuves absentes ou inconnues : {label}'
 for x in ids:
  assert E[x]['source_id'] in S and re.match(r'^https://', S[E[x]['source_id']]['url']),f'Source non résolue : {x}'
assert m['id']==m['network_center_id'] and m['id'] in A
assert len(c)==len(a)-1 and {x['subject_id'] for x in c}==set(A)-{m['id']}
assert len(t)==len(c) and {x['actor_id'] for x in t}=={x['subject_id'] for x in c}
assert len({x['url'] for x in s})==len(s),'URLs dupliquées'
for x in a:
 assert x['categories'] and set(x['categories'])<=tax['categories'].keys();proofs(x['evidence_ids'],x['id'])
for x in c:
 assert x['subject_id'] in A and x['project_id']==m['id'] and x['value'] in tax['stances'] and x['value']!='all' and x['certainty'] in tax['certainty_levels'];proofs(x['evidence_ids'],x['id'])
for x in r:
 assert x['source_id'] in A and x['target_id'] in A and x['type'] in tax['relation_types'];proofs(x['evidence_ids'],x['id'])
for x in e:
 assert x['source_id'] in S and x['text'] and x['location'];assert set(x.get('source_ids',[]))<=S.keys()
for x in s:
 assert x['url'].startswith('https://') and x['title']
 if x.get('published_at'): assert date.fromisoformat(x['published_at'])<=cutoff
for x in t:
 assert x['event_type']==tax['timeline']['event_type'] and x['category'] in {v['id'] for v in tax['timeline']['categories']}
 assert x['scope'] in ('direct','context','excluded') and x['stance']==next(y['value'] for y in c if y['subject_id']==x['actor_id'])
 assert set(x['source_ids'])<=S.keys() and x['source_ids'];proofs(x['evidence_ids'],x['id'])
 if x['status']=='confirmed':assert x['date_precision'] in ('day','month') and date.fromisoformat(x['date'])<=cutoff
 else:assert x['status']=='undated' and x['date'] is None
for x in ct['milestones']:
 proofs(x['evidence_ids'],x['id']);assert x['status'] in ('documented','forecast');assert x['period_precision'] in ('day','month','quarter','year')
 if x['status']=='documented':assert date.fromisoformat(x['date'])<=cutoff
for x in ct['fact_sheet']+cc['griefs']+cc['vigilance']:
 proofs(x['evidence_ids'],x['id']);assert set(x.get('source_ids',[]))<=S.keys()
for path in ('index.html','apps/cards/index.html','apps/network/index.html','assets/js/cards.js','assets/js/network.js','assets/js/data-loader.js','assets/js/evolution.js','assets/css/cards.css','assets/css/common.css','assets/css/network.css','assets/css/evolution.css','.nojekyll'):
 assert (ROOT/path).is_file(),path
html=(ROOT/'apps/cards/index.html').read_text()
for tab in ('carto','griefs','vigilance','timeline','evolution'):assert f'data-tab="{tab}"' in html and f'id="tab-{tab}"' in html
for path in ROOT.glob('data/qualification-audit-*.json'):
 audit=json.loads(path.read_text());assert audit['resources_reviewed']==len(audit['review']);assert len({x['excel_row'] for x in audit['review']})==len(audit['review']);assert all(x['source_id'] in S for x in audit['review'])
 # Audit de création : les comptes correspondent à son instantané ; ne bloque pas les futures mises à jour.
 if audit['date']==m['last_updated']:
  for k,v in {'entities':len(A),'claims':len(C),'evidence':len(E),'sources':len(S),'relations':len(R),'milestones':len(ct['milestones']),'griefs':len(cc['griefs']),'vigilance':len(cc['vigilance'])}.items():assert audit['counts'][k]==v,k
print(f'VALIDATION OK : {len(A)} entités, {len(C)} fiches, {len(R)} relations, {len(E)} preuves, {len(S)} sources, 5 onglets.')
print(f'Chronologie : {sum(x["status"]=="confirmed" for x in t)} entrées datées, {len(ct["milestones"])} jalons, {len(ct["fact_sheet"])} repères.')
