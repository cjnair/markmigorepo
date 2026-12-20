"""Rebuild the six-subject review from local JSON and recorded batch decisions."""
from pathlib import Path
if not __debug__:
 raise RuntimeError('Run without -O to enable all audit checks')
import csv, json, sys, hashlib, re, collections
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'app'))
from bank import SUBJECTS,FOLDERS,EXCLUDED
from PIL import Image,ImageDraw
import papers
out=root/'docs/audit/mcq-keys'
out.mkdir(parents=True,exist_ok=True)
records={}
batches=[]
for c in SUBJECTS:
 items=json.loads((FOLDERS[c]/'master-mcq.json').read_text())
 items.sort(key=lambda q:(q['chapter'],q['topic'] or '',q['id']))
 for i in range(0,len(items),100):
  batches.append(items[i:i+100])
 for q in items:
  assert q['id'] not in records
  records[q['id']]=q
def pick(q):
 return next(o['text'] for o in q['options'] if o['key']==q['answer'])
def digest(batch):
 return hashlib.sha256(json.dumps(batch,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def show(n):
 batch=batches[n-1]
 figures=[]
 for i,q in enumerate(batch,1):
  t=q['question'].replace('\n',' ')
  options=[o['text'] for o in q['options']]
  ans=pick(q)
  if 'assertion' in t.lower() and len(ans)>33:ans=q['answer']+' '+ans[:35]
  print(str(i)+('!' if q['images'] else ''),t,'|',ans,'|',q['explanation'])
  for im in q['images']:figures.append((i,FOLDERS[q['subject']]/im['path']))
 if figures:
  result=Image.new('RGB',(960,185*((len(figures)+3)//4)),'#eee')
  d=ImageDraw.Draw(result)
  for j,(i,p) in enumerate(figures):
   im=Image.open(p).convert('RGB');im.thumbnail((237,166))
   x=j%4*240;y=j//4*185
   result.paste(im,(x,y+16));d.text((x,y),str(i),fill='black')
  result.save('/tmp/markmigo-key-%d.png'%n)
def refresh():
 uses=collections.defaultdict(list)
 catalog=papers.catalog()
 for versions in catalog.values():
  doc=versions[max(versions)]
  data=papers.load(papers.location(doc['subject'],papers.MODES[doc['paperType']],doc['paperId'],doc['version']))[1]
  for i,q in enumerate(data,1):
   if 'options' in q:
    assert q['id'] in records and all(q[k]==records[q['id']][k] for k in ['question','options','answer','explanation'])
    uses[q['id']].append(doc['paperId']+' Q'+q.get('examSlot',{}).get('number',str(i)))
 legacy={}
 for f in (root.parent/'mock-exams/content/papers').glob('*/*/*/answers.json'):
  legacy.update(json.loads(f.read_text())['answers'])
 rows=[];summary=[];notes=[];resolved=[]
 for n,batch in enumerate(batches,1):
  file=out/f'batch-{n:02}.json'
  decision=json.loads(file.read_text()) if file.exists() else None
  if decision:assert digest(batch)==decision['sha256']
  issues=decision['issues'] if decision else {}
  fixes=decision.get('resolved',{}) if decision else {}
  if fixes:
   assert decision['previousSha256']==digest([papers.original(q) for q in batch])
   assert not set(fixes).intersection(issues)
  if decision:notes.append(f"- **{n:02} · {batch[0]['subject']}** {decision['note']}")
  for i,q in enumerate(batch,1):
   k=q['id'];o=q['options'];a=q['answer'];e=q['explanation']
   assert q['question'].strip() and [v['key'] for v in o]==list('ABCD') and a in 'ABCD' and len(set(v['text'].strip() for v in o))==4 and all(v['text'].strip() for v in o) and e.strip()
   for im in q['images']:
    with Image.open(FOLDERS[q['subject']]/im['path']) as image:image.verify()
   source=legacy.get(k)
   old='Unavailable' if not source else ('Matches' if source['answer']==ord(a)-65 and source['explanation']==e else 'Differs')
   status,reason=issues.get(str(i),['Reviewed' if decision else 'Pending',''])
   if str(i) in fixes:
    before=papers.RELEASE['originals'][k]
    fields=[f for f in ('question','options','explanation','images') if before[f]!=q[f]]
    assert fields and before['version']+1==q['version'] and before['answer']==a
    assert q['source']['adapted'] and q['id']==before['id']
    status,reason='Corrected',', '.join(fields)
    choices=lambda item:' | '.join(v['key']+'. '+v['text'] for v in item['options'])
    resolved.append([n,i,q['subject'],k,*fixes[str(i)],reason,before['question'],q['question'],choices(before),choices(q),a,before['explanation'],e,' | '.join(uses.get(k,[]))])
   rows.append([n,i,q['subject'],k,q['source']['year'],q['chapter'],q['question'],a,pick(q),e,status,reason,old,len(q['images']),k in EXCLUDED,' | '.join(uses.get(k,[]))])
  summary.append([n,batch[0]['subject'],len(batch),len(batch) if decision else 0,len(issues),len(fixes)])
 def save(name,header,data):
  with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(header.split('|'));w.writerows(data)
 header='Batch|Row|Subject|ID|Year|Chapter|Question|Key|Selected answer|Explanation|Review|Finding or action|Prior JSON|Images|Excluded|Paper locations'
 header+='|Next check'
 for r in rows:
  if r[10]=='Ambiguous':r[10]='Ambiguity'
  action={'Reviewed':'','Pending':'Pending','Explanation':'Explanation','Source':'Source evidence'}.get(r[10],'Scoring or wording')
  if (r[0],r[1]) in {(22,15),(21,76),(25,3),(25,9),(30,6),(32,52),(33,100),(34,29),(34,45),(34,59),(35,92)}:
   action='Editorial'
  r.append('' if r[10]=='Corrected' else action)
 findings=[r for r in rows if r[10] not in ('Reviewed','Pending','Corrected')]
 assert {r[3] for r in resolved}==set(papers.RELEASE['originals'])
 resolved.sort(key=lambda r:not r[-1])
 affected={loc.split(' Q')[0] for r in resolved for loc in r[-1].split(' | ') if loc}
 assert affected==set(papers.RELEASE['papers'])
 for versions in catalog.values():
  base=papers.RELEASE['papers'].get(versions[1]['paperId'])
  if base:assert versions[base+1]==papers.mcq_revision(versions[base])
 save('resolved.csv','Batch|Row|Subject|ID|Original category|Original finding|Changed fields|Original question|Revised question|Original options|Revised options|Key|Original explanation|Revised explanation|Paper locations',resolved)
 order=['Scoring or wording','Source evidence','Explanation','Editorial']
 findings.sort(key=lambda r:(not r[15],order.index(r[16]),r[0],r[1]))
 save('questions.csv',header,rows)
 save('findings.csv',header,findings)
 save('batches.csv','Batch|Subject|Count|Reviewed|Flagged|Corrected',summary)
 lines=['# MCQ answer and explanation review','',f"{sum(r[3]for r in summary):,} of {len(rows):,} reviewed · {sum(r[4]for r in summary)} flagged · {len(uses):,} distinct IDs in current papers",'','[Questions](questions.csv) · [Findings](findings.csv) · [Batches](batches.csv)','', '| Subject | Bank | Reviewed | Flagged | Pending |','|---|---:|---:|---:|---:|']
 for c in SUBJECTS:
  cnt,done,flags=[sum(r[i]for r in summary if r[1]==c)for i in (2,3,4)]
  lines.append(f'| {c} {SUBJECTS[c]} | {cnt} | {done} | {flags} | {cnt-done} |')
 lines+=['','Review uses the adapted JSON prompt, selected answer, explanation and linked figures. Review flags include doubts, editorial issues and possible errors. Prior JSON comparisons check consistency only. They are not independent evidence. No official PDF comparison or changes to scoring. Multiple uses of one ID are reviewed once. Batches are sorted by subject, chapter, topic and ID.','','## Batch notes','']+notes
 def locations(group):
  return {loc.split(' Q')[0] for r in group for loc in r[15].split(' | ') if loc}
 extra=['## Answer keys','',
  f"Checked {len(catalog)} latest paper versions. {len(locations(rows))} contain bank MCQs. {sum(bool(r[15]) for r in findings)} flagged items appear in {len(locations(findings))} papers.",
  '', f"{len(resolved)} corrections include {sum(bool(r[-1]) for r in resolved)} distinct questions in {len(affected)} revised papers. The remaining {len(catalog)-len(affected)} papers kept their previous revisions. Answer letters are unchanged. Older versions remain available for saved attempts.",
  '', '| Next check | Bank flags | Used in current papers |','|---|---:|---:|']
 for category in order:
  group=[r for r in findings if r[16]==category]
  extra.append(f'| {category} | {len(group)} | {sum(bool(r[15]) for r in group)} |')
 extra+=['','## Explanations','',
 'Each review considers whether the explanation supports the selected answer. Distractors were inspected selectively. Source evidence flags need supporting material beyond the supplied question. The findings file lists current paper locations first, with suggested action for each item.',
 '', '## Reproduce the checks','',
 'Run `python3 tools/audit_keys.py` from the project root with Pillow installed. The script validates options, keys, explanation presence, image files and agreement with current paper entries. It rebuilds the tables from saved review decisions. A changed master batch requires renewed review. The prior project is optional for the transfer comparison.','']
 lines[4]+=' · [Before and after](resolved.csv) · [Sources and adaptations](sources.md)'
 lines[6]=lines[6].replace('Pending |','Pending | Corrected |')
 lines[7]+='---:|'
 for index,c in enumerate(SUBJECTS,8):
  lines[index]+=f" {sum(r[2]==c for r in resolved)} |"
 lines[lines.index('## Batch notes')]='## Original batch notes (before corrections)'
 idx=lines.index('## Original batch notes (before corrections)')
 lines[idx:idx]=extra
 (out/'README.md').write_text('\n'.join(lines)+'\n')
 print(lines[2],collections.Counter(r[12] for r in rows))
if __name__=='__main__':
 if len(sys.argv)>1:show(int(sys.argv[1]))
 else:refresh()
