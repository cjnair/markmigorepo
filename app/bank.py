"""Read-only curriculum and selection rules. Never serve the master files."""
from pathlib import Path
import json
import random
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/cbse/class-10'
CONFIG = ROOT / 'data/config/cbse/class-10'
QUALITY = json.loads((CONFIG/'paper-quality.json').read_text())
EXCLUDED = frozenset(QUALITY['exclude'])
SEPARATE = defaultdict(set)
for left,right in QUALITY['separate']:
    SEPARATE[left].add(right)
    SEPARATE[right].add(left)


def allowed(q,used):
    key=q['id']
    return (key not in EXCLUDED and key not in used and not used.intersection(SEPARATE.get(key,()))
            and not used.intersection(q.get('relatedQuestionIds',())))

SUBJECTS = {'041':'Maths Standard','241':'Maths Basic','086':'Science',
            '087':'Social Science','184':'English','402':'Information Technology'}
FOLDERS = {p.name[-3:]:p for p in DATA.glob('*-*')}
CHAPTERS = {book+'/'+ch['id']:ch['name'] for book,group in
            json.loads((CONFIG/'chapters.json').read_text()).items() for ch in group['chapters']}
GROUPS = json.loads((CONFIG/'groups.json').read_text())
BANK = {}
for code in SUBJECTS:
    for path in sorted(FOLDERS[code].glob('master-*.json')):
        for item in json.loads(path.read_text()):
            if (item['active'] and item['status']=='reviewed' and
                item['syllabusStatus']=='eligible' and item['syllabusSession']=='2026-27'):
                BANK[item['id']] = item

TEMPLATES = json.loads((CONFIG/'paper-templates.json').read_text())
PATTERNS = {mode:t['counts'] for mode,t in TEMPLATES.items()}
TYPES = ['MCQ','VSA','SA','LA','CASE_STUDY']
MARKS = [1,2,3,5,4]
DURATIONS = {mode:t['durationMinutes'] for mode,t in TEMPLATES.items()}


def generate(code, mode, chapters=(), history=(), mistakes=None, seed=None):
    rng = random.Random(seed)
    last = {qid:n for n,qid in enumerate(history)}
    pool = defaultdict(list)
    for q in BANK.values():
        if q['id'] in EXCLUDED or q['subject'] != code or (chapters and q['chapter'] not in chapters):
            continue
        if mistakes is not None and q['id'] not in mistakes:
            continue
        pool[q.get('type',q.get('containerType'))].append(q)
    selected = []
    blocked = set()
    counts = defaultdict(int)
    for kind,marks,n in zip(TYPES,MARKS,PATTERNS[mode]):
        choices = [q for q in pool[kind] if q['marks']==marks]
        for _ in range(n):
            choices = [q for q in choices if allowed(q,blocked)]
            if not choices:
                if TEMPLATES[mode].get('allowShorter') and selected:
                    return selected
                raise ValueError(f'Not enough {kind.replace("_"," ").lower()} questions. Try more chapters or a quick test.')
            q = min(choices,key=lambda x:(last.get(x['id'],-1),counts[x['chapter']],rng.random()))
            counts[q['chapter']]+=1
            selected.append(q)
            blocked.add(q['id'])
            blocked.update(q.get('relatedQuestionIds',[]))
    return selected
