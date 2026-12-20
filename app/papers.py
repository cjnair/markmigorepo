"""Immutable paper files, their SQLite registry and one-time legacy conversion."""
import hashlib
import json
import os
import re
import tempfile
import blueprints as bp
from database import Postgres

from bank import BANK, CONFIG, DURATIONS, FOLDERS, MARKS, SUBJECTS, TEMPLATES, TYPES

MODES = {t['paperType']:mode for mode,t in TEMPLATES.items()}
RELEASE = json.loads((CONFIG/'mcq-revisions.json').read_text())


def original(q):
    return RELEASE['originals'].get(q['id'],q)


def at_version(q, version):
    item=q if version==q['version'] else original(q)
    check(item['version']==version,'Unknown question version for '+q['id'])
    return item


def check(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',',':'), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def paper_hash(items):
    # Published hashes identify the question and logical asset, independent of
    # lossless encoding. Preserve the original PNG spelling only when hashing.
    raw=re.sub(r'("path":"images/[^"]+)\.webp"',r'\1.png"',canonical(items))
    return hashlib.sha256(raw.encode()).hexdigest()


def draft_items(raw):
    return json.loads(re.sub(r'("path"\s*:\s*"images/[^"]+)\.png"',r'\1.webp"',raw))


def location(code, mode, key, version):
    kind = TEMPLATES[mode]['paperType']
    prefix = f'CBSE-10-{code}-{kind.upper()}-'
    check(key.startswith(prefix) and re.fullmatch(r'(?:ADMIN-)?[0-9]{3,}',key[len(prefix):]),
          'Invalid paper ID')
    suffix = key[len(prefix):].lower()
    name = suffix if suffix.startswith('admin-') else 'set-'+suffix
    if version != 1:
        name += f'-v{version:03}'
    return FOLDERS[code]/'papers'/kind/(name+'.json')


def definition(p, items, key, version):
    code,mode = p['code'],p['mode']
    template = TEMPLATES[mode]
    if items and 'examSlot' in items[0]:
        plan=bp.template(code,mode)
        raw=[at_version(bp.pool(code)[q['id']],q['version']) for q in items]
        check(items==bp.annotate(code,mode,raw),'Invalid master or slot')
        check(p['duration']==plan['durationMinutes'] and p['title'].strip() and not p['trial'],'Invalid mock settings')
        sections=[]
        start=0
        for letter,label,_,pattern,*limit in plan['sections']:
            group=items[start:start+len(pattern)]
            refs=[dict(questionId=q['id'],version=q['version']) for q in group]
            sections.append(dict(section=letter,label=label,required=limit[0] if limit else len(group),questions=refs))
            start+=len(group)
        return dict(paperId=key,registryId=p['id'],version=version,title=p['title'],subject=code,
                    paperType=template['paperType'],durationMinutes=p['duration'],totalQuestions=len(items),
                    totalMarks=bp.total(items),syllabusSession=bp.PLAN['session'],pattern=bp.SESSION,
                    access='registered',sections=sections,contentHash=paper_hash(items))
    check(p['duration']==DURATIONS[mode] and p['title'].strip(), 'Invalid title or duration')
    check(len({q['id'] for q in items})==len(items)>0,'Empty paper or repeated question')
    counts = template['counts']
    check(len(items)==sum(counts) or (template.get('allowShorter') and len(items)<sum(counts)),
          'Wrong question count')
    sections=[]
    start=0
    for i,count in enumerate(counts):
        group=items[start:start+count]
        refs=[]
        for q in group:
            check(q['id'] in BANK and q==at_version(BANK[q['id']],q['version']) and q['subject']==code and
                  q.get('type',q.get('containerType'))==TYPES[i] and q['marks']==MARKS[i],
                  f"Master mismatch or invalid section for {q['id']}")
            refs.append(dict(questionId=q['id'],version=q['version']))
        sections.append(dict(section=chr(65+i),type=TYPES[i],marksEach=MARKS[i],questions=refs))
        start+=count
    return dict(paperId=key,registryId=p['id'],version=version,title=p['title'],subject=code,
                paperType=template['paperType'],durationMinutes=p['duration'],totalQuestions=len(items),
                totalMarks=sum(q['marks'] for q in items),syllabusSession='2026-27',
                access='guest' if p['trial'] else 'registered',sections=sections,
                contentHash=paper_hash(items))


def load(path):
    try:
        doc=json.loads(path.read_text(encoding='utf-8'))
        code=doc['subject']
        mode=MODES[doc['paperType']]
        for field in ('registryId','version'):
            check(type(doc[field]) is int and 0<doc[field]<2**63,'Invalid '+field)
        check(path==location(code,mode,doc['paperId'],doc['version']),'Unexpected paper path')
        patterned=doc.get('pattern')==bp.SESSION
        bank=bp.pool(code) if patterned else BANK
        items=[at_version(bank[ref['questionId']],ref['version']) for s in doc['sections'] for ref in s['questions']]
        if patterned:
            items=bp.annotate(code,mode,items)
        row=dict(id=doc['registryId'],code=code,mode=mode,title=doc['title'],
                 duration=doc['durationMinutes'],trial=int(doc['access']=='guest'))
        expected=definition(row,items,doc['paperId'],doc['version'])
        check(canonical(doc)==canonical(expected),'Invalid metadata, section, version or master content')
        return doc,items
    except (KeyError,AttributeError,TypeError,ValueError,OSError) as err:
        raise ValueError(f'{path.name}: {err}') from err


def write(doc):
    """Install a complete file without overwriting any earlier version."""
    path=location(doc['subject'],MODES[doc['paperType']],doc['paperId'],doc['version'])
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=path.parent,encoding='utf-8',delete=False) as out:
        json.dump(doc,out,indent=2,ensure_ascii=False)
        out.write('\n')
    try:
        os.link(out.name,path)
    except FileExistsError:
        check(canonical(load(path)[0])==canonical(doc),'Paper version already exists with different content')
    finally:
        os.unlink(out.name)
    return path


def export_legacy(db):
    """Export the original numbered sets, preserving their existing numeric UI IDs."""
    docs=[]
    for p in db.execute('SELECT * FROM papers WHERE id BETWEEN 1 AND 71 ORDER BY id'):
        if not p['items']:
            continue
        kind=TEMPLATES[p['mode']]['paperType']
        serial=int(p['title'].split()[-1])
        key=f"CBSE-10-{p['code']}-{kind.upper()}-{serial:03}"
        docs.append(definition(p,draft_items(p['items']),key,1))
    check(len(docs)==len({d['paperId'] for d in docs})==71,'Expected 71 distinct legacy sets')
    for doc in docs:
        write(doc)


def catalog():
    records={}
    owners={}
    for code in SUBJECTS:
        for path in sorted((FOLDERS[code]/'papers').rglob('*.json')):
            doc,_=load(path)
            key,number=doc['paperId'],doc['registryId']
            check(owners.setdefault(key,number)==number,'Duplicate paper ID')
            versions=records.setdefault(number,{})
            check(all(d['paperId']==key for d in versions.values()) and doc['version'] not in versions,
                  'Duplicate registry ID or version')
            versions[doc['version']]=doc
    check(set(range(1,72))<=records.keys(),'Missing one or more original papers')
    for versions in records.values():
        check(min(versions)==1 and max(versions)==len(versions),'Missing paper version')
    return records


def corrected(doc):
    """Build the reviewed successor of a specific immutable baseline."""
    key=doc['paperId']
    changes=bp.QUALITY['corrections'][key]
    code,mode=doc['subject'],MODES[doc['paperType']]
    ids=[r['questionId'] for s in doc['sections'] for r in s['questions']]
    check(set(changes)<=set(ids),'Incorrect source revision for '+key)
    bank=bp.pool(code)
    items=[original(bank[changes.get(k,k)]) for k in ids]
    check(all(bp.allowed(q,{x['id'] for x in items if x!=q}) for q in items),'Excluded question or pair in '+key)
    if doc.get('pattern'):
        items=bp.annotate(code,mode,items)
    row=dict(id=doc['registryId'],code=code,mode=mode,title=doc['title'],
             duration=doc['durationMinutes'],trial=int(doc['access']=='guest'))
    return definition(row,items,key,doc['version']+1)


def mcq_revision(doc):
    """Keep the exact order and layout while updating reviewed MCQ references."""
    key=doc['paperId']
    check(RELEASE['papers'].get(key)==doc['version'],'Unexpected MCQ baseline')
    code,mode=doc['subject'],MODES[doc['paperType']]
    bank=bp.pool(code)
    refs=[r for s in doc['sections'] for r in s['questions']]
    items=[bank[r['questionId']] for r in refs]
    changed=[q for q,r in zip(items,refs) if q['version']!=r['version']]
    check(changed and all(q['id'] in RELEASE['originals'] for q in changed),'Unexpected MCQ changes')
    if doc.get('pattern'):
        items=bp.annotate(code,mode,items)
    row=dict(id=doc['registryId'],code=code,mode=mode,title=doc['title'],
             duration=doc['durationMinutes'],trial=int(doc['access']=='guest'))
    return definition(row,items,key,doc['version']+1)


def sync(db):
    """Run inside a transaction. Keep publication decisions and private drafts."""
    records=catalog()
    columns={r['name'] for r in db.execute(
        "SELECT column_name AS name FROM information_schema.columns WHERE table_schema=current_schema() AND table_name='papers'"
        if isinstance(db,Postgres) else 'PRAGMA table_info(papers)')}
    legacy='paper_key' not in columns
    if legacy:
        db.execute('ALTER TABLE papers ADD COLUMN paper_key TEXT')
        db.execute('ALTER TABLE papers ADD COLUMN revision INTEGER DEFAULT 0')
        db.execute('ALTER TABLE papers ADD COLUMN file_hash TEXT')
        db.execute('CREATE UNIQUE INDEX unique_paper_key ON papers(paper_key)')
    for p in db.execute('SELECT * FROM papers WHERE paper_key IS NOT NULL'):
        doc=records.get(p['id'],{}).get(p['revision'])
        check(doc and p['file_hash']==digest(doc),f"Missing or changed registered paper {p['id']}")
    for number,versions in sorted(records.items()):
        doc=versions[max(versions)]
        p=db.execute('SELECT * FROM papers WHERE id=?',(number,)).fetchone()
        baseline=2 if number==21 else 1
        upgrade=number==21 and doc['version']==2 and doc.get('pattern')==bp.SESSION
        if doc['paperId'] in bp.QUALITY['corrections'] and doc['version']==baseline+1:
            check(doc==corrected(versions[baseline]),'Unexpected quality revision')
            upgrade=True
        base=RELEASE['papers'].get(doc['paperId'])
        if base and doc['version']==base+1:
            check(doc==mcq_revision(versions[base]),'Unexpected MCQ revision')
            upgrade=True
        if p and p['paper_key']:
            # Advance the registered baseline without replacing private draft items.
            if upgrade and p['revision']<doc['version'] and (p['items'] is None or not p['published']):
                db.execute('UPDATE papers SET revision=?,file_hash=? WHERE id=?',(doc['version'],digest(doc),number))
                continue
            check(p['revision']==doc['version'],f'Unregistered revision for {number}')
            continue
        if p:
            check(legacy and number<=71 and (len(versions)==1 or upgrade) and
                  definition(p,draft_items(p['items']),doc['paperId'],1)==versions[1],
                  f'Existing database paper {number} conflicts with JSON')
            db.execute('UPDATE papers SET items=NULL,paper_key=?,revision=?,file_hash=? WHERE id=?',
                       (doc['paperId'],doc['version'],digest(doc),number))
        else:
            db.execute("""INSERT INTO papers(id,title,code,mode,duration,trial,published,paper_key,revision,file_hash)
                        VALUES(?,?,?,?,?,?,1,?,?,?)""",
                       (number,doc['title'],doc['subject'],MODES[doc['paperType']],doc['durationMinutes'],
                        int(doc['access']=='guest'),doc['paperId'],doc['version'],digest(doc)))


def resolve(p):
    if p['items'] is not None:
        return draft_items(p['items'])
    doc,items=load(location(p['code'],p['mode'],p['paper_key'],p['revision']))
    check(digest(doc)==p['file_hash'],'Registered paper was modified')
    return items


def toggle(db,number):
    p=db.execute('SELECT * FROM papers WHERE id=?',(number,)).fetchone()
    check(p is not None,'Unknown paper')
    if not p['published'] and p['items'] is not None:
        draft=resolve(p)
        check(all(bp.allowed(q,{x['id'] for x in draft if x!=q}) for q in draft),
              'Replace excluded or overlapping questions before publishing.')
        kind=TEMPLATES[p['mode']]['paperType']
        key=p['paper_key'] or f"CBSE-10-{p['code']}-{kind.upper()}-ADMIN-{p['id']:03}"
        doc=definition(p,resolve(p),key,p['revision']+1)
        try:
            path=write(doc)
        except OSError as err:
            raise ValueError('Could not write the paper file. Your draft is still saved.') from err
        check(load(path)[0]==doc,'Could not verify the new paper')
        db.execute('UPDATE papers SET items=NULL,paper_key=?,revision=?,file_hash=? WHERE id=?',
                   (key,doc['version'],digest(doc),number))
    elif not p['published']:
        resolve(p)
    db.execute('UPDATE papers SET published=1-published WHERE id=?',(number,))
