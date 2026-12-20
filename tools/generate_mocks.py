"""Reproduce the prepared 2026–27 sets. Pass --write to install immutable JSON."""
from collections import Counter
from pathlib import Path
import argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import blueprints as bp
import papers


def verify_mcqs(records,write=False):
    by_key={v[1]['paperId']:v for v in records.values()}
    for key,base in papers.RELEASE['papers'].items():
        doc=papers.mcq_revision(by_key[key][base])
        if write:
            papers.write(doc)
        path=papers.location(doc['subject'],papers.MODES[doc['paperType']],key,base+1)
        bp.check(papers.load(path)[0]==doc,'Incorrect MCQ revision')
    print('Verified',len(papers.RELEASE['papers']),'MCQ revisions')


def build():
    number=72
    for code in ('041','241','086','087','184','402'):
        usage=Counter()
        if code=='041':
            for n in range(1,11):
                key=f'CBSE-10-041-PRACTICE-{n:03}'
                _,items=papers.load(papers.location(code,'mixed',key,1))
                usage.update(q['id'] for q in items)
        for mode in ('board','mixed'):
            full=mode=='board'
            count=(10 if code in ('041','241','086') else 5)*(1 if full else 2)
            title='Full mock' if full else 'Practice set'
            for n in range(11 if code=='041' and not full else 1,count+1):
                upgrade=code=='041' and full and n==1
                key=f"CBSE-10-{code}-{'FULL' if full else 'PRACTICE'}-{n:03}"
                row=dict(id=21 if upgrade else number,title=f'{title} {n:02}',code=code,mode=mode,
                         duration=bp.template(code,mode)['durationMinutes'],trial=0)
                # Recreate the original references before applying the reviewed changes.
                items=bp.annotate(code,mode,[papers.original(q) for q in bp.generate(code,mode,n,usage,historical=True)])
                yield papers.definition(row,items,key,2 if upgrade else 1)
                if not upgrade:
                    number+=1


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--mcq-only',action='store_true')
    args=parser.parse_args()
    if args.mcq_only:
        verify_mcqs(papers.catalog(),args.write)
        sys.exit(0)
    docs=list(build())
    signatures={frozenset(q['questionId'] for s in d['sections'] for q in s['questions']) for d in docs}
    bp.check(len(signatures)==len(docs)==125,'Missing or duplicate sets')
    for d in docs:
        path=papers.location(d['subject'],papers.MODES[d['paperType']],d['paperId'],d['version'])
        if args.write:
            papers.write(d)
        bp.check(papers.load(path)[0]==d,'Set differs from generator')
    records=papers.catalog()
    revised=[papers.corrected(v[2 if n==21 else 1]) for n,v in records.items()
             if v[1]['paperId'] in bp.QUALITY['corrections']]
    bp.check(len(revised)==len(bp.QUALITY['corrections']),'Missing correction target')
    for doc in revised:
        if args.write:
            papers.write(doc)
        path=papers.location(doc['subject'],papers.MODES[doc['paperType']],doc['paperId'],doc['version'])
        bp.check(papers.load(path)[0]==doc,'Incorrect reviewed paper')
    print('Verified',len(docs),'pattern files,',len(revised),'corrections and',len(records),'catalog entries')
    verify_mcqs(papers.catalog(),args.write)
