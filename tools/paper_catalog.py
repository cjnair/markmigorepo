"""Validate paper files, register them, or export the original pre-migration DB."""
import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
import papers
import store


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['validate','import','export-legacy'])
    parser.add_argument('--db',type=Path,default=ROOT/'student-data/markmigo.sqlite3')
    args=parser.parse_args()
    if args.command=='export-legacy':
        if not args.db.is_file():
            parser.error('Pass a pre-migration SQLite database with --db')
        db=store.connect(args.db)
        try:
            papers.export_legacy(db)
        finally:
            db.close()
    records=papers.catalog()
    latest=[versions[max(versions)] for versions in records.values()]
    print(len(latest),'papers,',sum(map(len,records.values())),'versions,',
          sum(d['totalQuestions'] for d in latest),'current question references')
    if args.command=='import':
        args.db.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        store.setup(args.db)
        print('Registry synchronised:',args.db)


if __name__=='__main__':
    main()
