"""Session-specific paper layouts. Prepared mocks only, separate from free practice."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
import random
import re

from bank import BANK, CONFIG, FOLDERS, QUALITY, EXCLUDED, allowed

SESSION='cbse-2026-27'
PLAN=json.loads((CONFIG/'mock-patterns.json').read_text())
UNITS=PLAN['mathUnits']
MARKS={'M':1,'R':1,'V':2,'S':3,'L':5,'C':4,'H':2,'G':3,'T':2,'D':4}
KINDS=dict(M='MCQ',R='MCQ',V='VSA',S='SA',L='LA',C='CASE_STUDY',H='MAP',G='MAP',T='SA',D='LA')


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def kind(q):
    return q.get('type',q.get('containerType'))


def choice(q):
    return bool(q.get('hasInternalChoice') or q.get('alternatives') or 'OR' in q.get('question','').split())


def content(q):
    return q.get('context',q)


@lru_cache(None)
def pool(code):
    # Screen source-image records for these specific mocks. Never add them to BANK.
    results={k:q for k,q in BANK.items() if q['subject']==code}
    if code=='041':
        return results
    for path in sorted(FOLDERS[code].glob('master-*.json')):
        if path.name=='master-mcq.json':
            continue
        for q in json.loads(path.read_text()):
            s=q['source']
            if ('wording' in q.get('reviewFlags',[]) or '(B)' in s['paperCode'] or
                s['year'] not in ((2025,2026) if code in ('241','402','184') else (2026,)) or q.get('promptFormat')!='source-images' or
                q['language']!='en' or q['subject']!=code or q['syllabusStatus']=='practice-only'):
                continue
            images=content(q)['images']
            if not images or [im['page'] for im in images]!=s['pages']:
                continue
            if kind(q)=='MAP' and images[-1].get('role')!='map':
                continue
            if code=='087' and 'lifelines' in q['chapter'] and kind(q)!='MAP':
                continue
            if code=='241' and kind(q)=='CASE_STUDY' and 'OR' not in content(q)['text'].split():
                continue
            if not all((FOLDERS[code]/im['path']).is_file() for im in images):
                continue
            results[q['id']]=dict(q,version=q.get('version',1))
    if code=='184':
        # Original scans remain resolvable for old papers and saved attempts.
        for key,bounds in QUALITY['grammar'].items():
            original=results[key]
            images=list(original['images'])
            if bounds['visible']:
                images[-1]=dict(images[-1],viewport=bounds)
            else:
                images.pop()
            source=dict(original['source'],pages=[im['page'] for im in images])
            prompt=re.sub(r'(?is)\b(?:creative )?writing\b\s*(?:skills\s*)?(?:10\s*(?:marks|m)\s*)?note\s*:.*$','',original['question']).rstrip()
            new=key+'-grammar'
            results[new]=dict(original,id=new,images=images,source=source,question=prompt)
    return results


def template(code,mode):
    return PLAN['math' if code in ('041','241') else code][mode]


def slots(code,mode):
    result=[]
    for letter,title,group,pattern,*limit in template(code,mode)['sections']:
        for i,tag in enumerate(pattern):
            if code=='184':
                marks=[10,10,10,5,5,5,5,12,6,6,6][tag-1]
            else:
                marks=MARKS[tag.upper()]
            result.append(dict(label=letter+' · '+title,group=group,tag=tag,marks=marks,
                               limit=limit[0] if limit else len(pattern),size=len(pattern),position=i))
    return result


def matches(q,s,code,mode):
    tag=s['tag']
    if q['marks']!=s['marks']:
        return False
    if code=='184':
        return q['source']['questionNumber']==tag
    if kind(q)!=KINDS[tag.upper()]:
        return False
    group=s['group']
    if code=='086' and group=='biology':
        env=(s['position'] in (0,1,12)) if mode=='board' else s['position']==0
        if env:
            group='environment'
    if code=='402' and not group:
        units=['digital-documentation','electronic-spreadsheets','database-management','workplace-safety']
        order=('011233' if tag=='T' else '01223') if mode=='board' else ('0123' if tag=='T' else '012')
        group=units[int(order[s['position']])]
    if group and q['curriculumGroup']!=group:
        return False
    if tag.upper() in ('M','R') and code in ('041','241','086'):
        ar='assertion' in q['question'].lower()
        if ar!=(tag=='R'):
            return False
    if code=='402' and group=='employability-skills' and mode=='board':
        units=['communication','self-management','ict','entrepreneurial','green']
        if tag=='M':
            units.insert(2,'self-management')
        return q['chapter']=='employability/'+units[s['position']]+'-skills'
    if (code in ('041','241','086') or (code=='087' and mode=='board')) and tag.upper() in ('V','S','L'):
        if choice(q)!=tag.islower():
            return False
    if code=='041' and tag=='C':
        return [p['marks'] for p in q['parts']]==[1,1,2] and bool(q['parts'][-1].get('alternatives'))
    return True


def validate(code,mode,items):
    layout=slots(code,mode)
    check(len(items)==len(layout) and len(set(q['id'] for q in items))==len(items),'Missing or duplicate questions')
    for q,s in zip(items,layout):
        check(matches(q,s,code,mode),f"Invalid slot {s['label']} {q['id']}")
    if mode=='board' and code in ('041','241'):
        check(all(sum(q['marks'] for q in items if q['curriculumGroup']==g)==n
                  for g,n in UNITS.items()),'Incorrect maths unit marks')
    if mode=='board' and code=='087':
        check(len({q['source']['paperId'] for q in items if kind(q)=='MAP'})==1,'Map sheets must match')
    total=sum(s['marks'] for s in layout if s['position']<s['limit'])
    check(total==template(code,mode)['marks'],'Incorrect maximum marks')


def annotate(code,mode,items):
    validate(code,mode,items)
    output=[]
    for i,(q,s) in enumerate(zip(items,slots(code,mode)),1):
        meta={'label':s['label'],'number':str(i)}
        if s['limit']<s['size']:
            meta.update(limit=s['limit'],size=s['size'])
            if kind(q)=='MCQ':
                meta['number']=s['label'].split(' · ')[0][1:]+f"({s['position']+1})"
            elif mode=='board':
                meta['number']=str(i-25)
        output.append(dict(q,examSlot=meta))
    return output


def total(items):
    seen=Counter()
    marks=0
    for q in items:
        s=q.get('examSlot',{})
        if 'limit' in s:
            seen[s['label']]+=1
            if seen[s['label']]>s['limit']:
                continue
        marks+=q['marks']
    return marks


def generate(code,mode,number,usage,*,historical=False):
    rng=random.Random(f'{SESSION}-{code}-{mode}-{number}')
    layout=slots(code,mode)
    candidates=[q for q in pool(code).values() if
                (q['id'] not in EXCLUDED if not historical else not q['id'].endswith('-grammar'))]
    options=[[q for q in candidates if matches(q,s,code,mode)] for s in layout]
    for s,choices in zip(layout,options):
        check(choices,f'No candidates for {code} {s}')
    # Reserve high-mark slots before completing the unit budget with MCQs.
    order=sorted(range(len(layout)),key=lambda i:(-layout[i]['marks'],len(options[i])))
    for _ in range(200):
        remaining=UNITS.copy() if code in ('041','241') and mode=='board' else {}
        used=set()
        chapters=Counter()
        result=[None]*len(layout)
        map_source=None
        for i in order:
            def eligible(q):
                return ((historical or allowed(q,used)) and q['id'] not in used and not used.intersection(q.get('relatedQuestionIds',[]))
                        and (not remaining or remaining[q['curriculumGroup']]>=q['marks'])
                        and (not map_source or kind(q)!='MAP' or q['source']['paperId']==map_source))
            def priority(q):
                return (usage[q['id']],chapters[q['chapter']],rng.random())
            choices=[q for q in options[i] if eligible(q)]
            if not choices:
                break
            if remaining:
                # Sample the written allocation as well as breaking equal-priority ties.
                rng.shuffle(choices)
                choices=sorted(choices,key=priority)[:6]
                q=rng.choice(choices) if layout[i]['marks']>1 else choices[0]
            else:
                q=min(choices,key=priority)
            if kind(q)=='MAP':
                map_source=q['source']['paperId']
            result[i]=q
            used.add(q['id'])
            used.update(q.get('relatedQuestionIds',[]))
            chapters[q['chapter']]+=1
            if remaining:
                remaining[q['curriculumGroup']]-=q['marks']
        else:
            validate(code,mode,result)
            usage.update(q['id'] for q in result)
            return result
    raise ValueError(f'Could not balance {code} {mode} set {number}')
