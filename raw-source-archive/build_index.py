#!/usr/bin/env python3
"""Index a locally acquired Hudra snapshot, retaining exact text and HTML."""
import argparse, hashlib, json, sqlite3, unicodedata
from pathlib import Path
from collections import Counter
def sha(b): return hashlib.sha256(b).hexdigest()
def unpoint(t): return ''.join(c for c in t if unicodedata.category(c) not in ('Mn','Me'))
def build(root,out):
 out.mkdir(parents=True,exist_ok=True);tmp=out/'hudra.sqlite.tmp'
 if tmp.exists(): tmp.unlink()
 c=sqlite3.connect(tmp)
 c.executescript('''
 CREATE TABLE records(kind TEXT NOT NULL,id TEXT PRIMARY KEY,title TEXT,season TEXT,week TEXT,day TEXT,office TEXT,tradition TEXT,number INTEGER,source_path TEXT,source_sha256 TEXT,body TEXT,html TEXT,unpointed TEXT);
 CREATE INDEX by_office ON records (office,season,week,day);
 CREATE INDEX by_kind_number ON records(kind,number);
 CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT);
 ''')
 manifest=[];office=Counter();tradition=Counter();psnums=Counter()
 for kind in ('prayers','psalms'):
  for f in sorted((root/'data'/kind).glob('*.json')):
   b=f.read_bytes();j=json.loads(b);i=j['itemId'];assert i==f.stem
   body=j['text'];html=j['html'];p=f.relative_to(root).as_posix()
   h=sha(b);t=j.get('tradition',[]);n=j.get('number')
   c.execute('INSERT INTO records VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(kind,i,j.get('itemName'),j.get('itemRelatedHoliday'),j.get('week'),j.get('day'),j.get('prayerTime'),json.dumps(t),n,p,h,body,html,unpoint(body)))
   manifest.append({'kind':kind,'id':i,'source_path':p,'source_sha256':h,'text_sha256':sha(body.encode()),'html_sha256':sha(html.encode()),'characters':len(body),'office':j.get('prayerTime'),'tradition':t,'number':n})
   if kind=='prayers':office[j.get('prayerTime')]+=1;tradition.update(t)
   else:psnums[n]+=1
 counts=dict(Counter(x['kind'] for x in manifest));assert counts=={'prayers':3314,'psalms':188};assert len({x['id'] for x in manifest})==len(manifest)
 for m in manifest:
  t,h=c.execute('SELECT body,html FROM records WHERE id=?',(m['id'],)).fetchone()
  assert sha(t.encode())==m['text_sha256'] and sha(h.encode())==m['html_sha256']
 canon=set(psnums)&set(range(1,151)); parts=sum(psnums[n] for n in range(11801,11823)); canon.add(118) if parts==22 else None
 meta={'upstream':'https://github.com/gbinu42/hudra','commit':'bdbe6d7ccdede9857aafe00790e1698ebd4ded2e','counts':counts,'offices':dict(office),'tradition_counts':dict(tradition),'canonical_psalm_numbers_represented':len(canon),'missing_canonical_numbers':sorted(set(range(1,151))-canon),'canonical_psalm_records':sum(psnums[n] for n in range(1,151))+parts,'other_psalter_records':sum(v for n,v in psnums.items() if n not in range(1,151))-parts,'psalm_118_parts':parts}
 for k,v in meta.items():c.execute('INSERT INTO metadata VALUES (?,?)',(k,json.dumps(v,ensure_ascii=False)))
 c.commit();assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok';c.close();tmp.replace(out/'hudra.sqlite')
 (out/'manifest.jsonl').write_text(''.join(json.dumps(m,ensure_ascii=False)+'\n' for m in manifest),encoding='utf-8')
 (out/'summary.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args();build(a.source,a.output)
