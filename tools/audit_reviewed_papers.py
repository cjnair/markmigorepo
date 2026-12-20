"""Check the 2026–27 quality release and refresh its CSV evidence. Requires Pillow."""
if not __debug__:
    raise RuntimeError("Run without -O to enable all checks")
from pathlib import Path
import sys,json,collections,re,itertools,unicodedata,hashlib
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'app'))
import papers,blueprints as b
from PIL import Image
C=collections.Counter
D=collections.defaultdict
docs={}
seen={}
uses=D(list)
for num,vs in sorted(papers.catalog().items()):
 d=vs[max(vs)]
 qs=papers.load(papers.location(d['subject'],papers.MODES[d['paperType']],d['paperId'],d['version']))[1]
 docs[d['paperId']]=qs
 for i,q in enumerate(qs,1):
  seen[q['id']]=q
  uses[q['id']].append((d['paperId'],q.get('examSlot',{}).get('number',str(i))))
def parts(q):
 yield b.content(q)
 if q.get('promptFormat')!='source-images':
  for v in q.get('parts',[])+q.get('alternatives',[]): yield from parts(v)
def imgs(q):return [im['path'] for p in parts(q) for im in p.get('images',[])]
def txt(q):return ' '.join(p.get('text') or p.get('question') or '' for p in parts(q)).strip()
def opts(q):return [o['text'] for o in q.get('options',[])]
def norm(t):return re.sub(r'\s+',' ',unicodedata.normalize('NFC',t).replace('−','-').strip().lower())
def scan(q):return q.get('promptFormat')=='source-images'
import csv
out=root/'docs/audit/paper-quality/recheck'
out.mkdir(exist_ok=True,parents=True)
def write(name,fields,rows):
 with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fields.split('|'));w.writerows(rows)
qs=list(seen.values())
ids=list(seen)
assets={}
papersets=set()
for p,group in docs.items():
 key=frozenset(q['id'] for q in group)
 assert len(key)==len(group) and key not in papersets
 papersets.add(key)
sigs=D(list)
for i,q in enumerate(qs):
 assert txt(q)
 if scan(q):assert imgs(q) and [im['page'] for im in b.content(q)['images']]==q['source']['pages']
 if b.kind(q)=='MCQ':
  assert [o['key'] for o in q['options']]==list('ABCD') and q['answer'] in 'ABCD' and len(set(v.strip() for v in opts(q)))==4 and all(map(norm,opts(q)))
 for el in parts(q):
  for t in el.get('tables',[]):assert t['rows'] and all(len(row)==len(t['columns']) for row in t['rows'])
 hashes=[]
 for path in imgs(q):
  folder=b.FOLDERS[q['subject']]
  f=(folder/path).resolve()
  assert f.is_relative_to(folder/'images') and f.suffix.lower() in ('.webp','.jpg','.jpeg')
  if f not in assets:
   with Image.open(f) as im:
    im.load()
    lo,hi=im.convert('L').getextrema()
    assert hi-lo>25
    assets[f]=(im.width,im.height,hashlib.sha256(f.read_bytes()).hexdigest())
  hashes.append(assets[f][-1])
 sigs[q['subject'],' '.join(txt(q).split()),tuple(sorted(v.strip() for v in opts(q))),json.dumps([v.get('tables',[]) for v in parts(q)],sort_keys=True),tuple(hashes)].append(i)
assert all(len(x)==1 for x in sigs.values())

checks=[]
revisions=papers.catalog()
baseline=list(csv.DictReader((out.parent/'findings.csv').open(encoding='utf-8-sig')))
expected={(r['Paper'],r['Question']):r for r in baseline}
for number,versions in sorted(revisions.items()):
 original=versions[2 if number==21 else 1]
 d=versions[max(versions)]
 paper=d['paperId']
 group=docs[paper]
 for key in ('durationMinutes','totalMarks','totalQuestions','access','subject','title','paperType'):
  assert original[key]==d[key]
 prior=papers.load(papers.location(d['subject'],papers.MODES[d['paperType']],paper,original['version']))[1]
 keys={q['id'] for q in group}
 for pos,(a,z) in enumerate(zip(prior,group),1):
  assert b.allowed(z,keys-{z['id']})
  if b.kind(z)=='GRAMMAR':
   assert 'writing' not in txt(z)[-220:].lower()
   for im in imgs(z):assert (b.FOLDERS['184']/im).is_file()
   for im in z['images']:
    if 'viewport' in im:
     v=im['viewport']
     assert (v['width'],v['height'])==assets[b.FOLDERS['184']/im['path']][:2]
     assert 0<v['visible']<v['height']
  n=z.get('examSlot',{}).get('number',str(pos))
  if (paper,n) not in expected:
   old=papers.original(z)
   assert a==(dict(old,examSlot=z['examSlot']) if 'examSlot' in z else old)
   continue
  r=expected.pop((paper,n))
  assert r['Question ID']==a['id']!=z['id']
  assert z['id']==b.QUALITY['corrections'][paper][a['id']]
  assert a['marks']==z['marks'] and b.kind(a)==b.kind(z) and a['curriculumGroup']==z['curriculumGroup']
  action='Replacement'
  if b.kind(z)=='GRAMMAR':
   action='Limit last scan to grammar' if len(imgs(z))==len(imgs(a)) else 'Drop writing-only page'
  checks.append([paper,n,r['Category'],action,a['id'],z['id'],a['chapter'],z['chapter'],a['difficulty'],z['difficulty'],d['version']])
assert not expected and len(checks)==57 and len(docs)==195
write('changes','Paper|Question|Finding|Action|Previous ID|Current ID|Previous chapter|Current chapter|Previous difficulty|Current difficulty|Version',checks)
write('papers','Paper|Slots|Distinct IDs|Image references|Missing or unreadable|Shared IDs with other sets|Corrected slots',([p,len(group),len(set(q['id']for q in group)),sum(len(imgs(q)) for q in group),0,sum(len(uses[q['id']])>1 for q in group),' | '.join('Q'+n for r,n,*_ in checks if p==r)] for p,group in docs.items()))
write('reuse','Question ID|Uses|Locations',([k,len(v),' | '.join(p+' Q'+n for p,n in v)]for k,v in sorted(uses.items(),key=lambda e:-len(e[1])) if len(v)>1))
write('images','Project path|Width|Height|SHA256',([str(f.relative_to(root)),*v]for f,v in sorted(assets.items())))

print(len(docs),'sets',len(seen),'IDs',len(assets),'images',sum(len(v)>1 for v in uses.values()),'shared IDs')
print(C(r[3] for r in checks),sum(r[8]==r[9]for r in checks),'same difficulty')
