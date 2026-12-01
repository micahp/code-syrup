"""Validate and merge explicitly authorized problem content; never fetch third-party pages."""
import argparse,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FIELDS={'id','title','topic','difficulty','statement','inputFormat','outputFormat','hint','tests','chapter','source'}
def validate(p):
    if not isinstance(p,dict) or not FIELDS <= p.keys():raise ValueError('Missing required catalog fields')
    for field in FIELDS-{'tests','chapter','source'}:
        if not isinstance(p[field],str) or not p[field].strip():raise ValueError(f'Invalid {field}')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',p['id']):raise ValueError('Invalid ID')
    if p['difficulty'] not in ('Easy','Medium','Hard') or type(p['chapter']) is not int or not 0<=p['chapter']<=7:raise ValueError('Invalid difficulty or chapter')
    if 'tags' in p and (not isinstance(p['tags'],list) or not p['tags'] or not all(isinstance(t,str) and t.strip() for t in p['tags']) or len(p['tags'])!=len(set(p['tags']))):raise ValueError('Invalid tags')
    if 'kind' in p and p['kind']!='practice':raise ValueError('Reference metadata is not executable content')
    s=p['source'];
    if not isinstance(s,dict) or s.get('type') not in ('original','licensed') or not s.get('rights'):raise ValueError('Rights provenance required')
    if s['type']=='licensed' and (not s.get('url') or not s.get('attribution')):raise ValueError('Licensed content requires source URL and attribution')
    ts=p['tests'];
    if not isinstance(ts,list) or len(ts)<3:raise ValueError('At least three cases required')
    for t in ts:
        if not isinstance(t,dict) or not isinstance(t.get('input'),str) or not isinstance(t.get('output'),str) or type(t.get('public')) is not bool:raise ValueError('Invalid case')
    if not any(t['public'] for t in ts) or not any(not t['public'] for t in ts):raise ValueError('Both public and hidden cases required')
    if len({t['input'] for t in ts})!=len(ts):raise ValueError('Duplicate test input')
    return p
def main():
    a=argparse.ArgumentParser();a.add_argument('catalog',type=Path);a.add_argument('--write',action='store_true');args=a.parse_args();path=ROOT/'data/catalog.json';old=json.loads(path.read_text());new=json.loads(args.catalog.read_text());ids={p['id'] for p in old}
    if not isinstance(new,list):raise ValueError('Expected array')
    for p in new:
        validate(p)
        if p['id'] in ids:raise ValueError('Duplicate ID: '+p['id'])
        ids.add(p['id'])
    if args.write:
        tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(old+new,indent=2)+'\n');tmp.replace(path)
    print(f'{len(new)} validated additions; {len(old)+len(new)} total after merge. '+('Written.' if args.write else 'Dry run only.'))
if __name__=='__main__':main()
