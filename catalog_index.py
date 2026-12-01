"""External catalog records contain metadata only, never executable test content."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DIFFICULTIES={'Easy','Medium','Hard'}
NATIVE_TAGS={'Arrays':['Array'],'Strings':['String'],'Hashing':['Hash Table'],'Sliding window':['Array','Sliding Window'],'Two pointers':['Array','Two Pointers'],'Stacks':['Stack'],'Binary search':['Binary Search'],'Intervals':['Array','Sorting','Intervals'],'Dynamic programming':['Dynamic Programming'],'Graphs':['Graph Theory'],'Heaps':['Heap (Priority Queue)'],'Progressive':['Design','Hash Table']}
EXTRA_TAGS={'receipt-pair':['Array'],'unique-channel':['String','Hash Table'],'letter-inventory':['Hash Table'],'balanced-tags':['String'],'next-warm-hour':['Array','Monotonic Stack'],'network-groups':['Union-Find'],'warehouse-route':['Matrix','Breadth-First Search'],'dependency-check':['Topological Sort'],'priority-dispatch':['Array'],'edit-budget':['String']}
def native_tags(p):
    return p.get('tags') or list(dict.fromkeys(NATIVE_TAGS.get(p['topic'],[p['topic']])+EXTRA_TAGS.get(p['id'],[])))
def load_index(path=ROOT/'data/problem_index.json'):
    rows=json.loads(path.read_text()); seen=set()
    if not isinstance(rows,list):raise ValueError('Reference catalog must be an array')
    for row in rows:
        provider=row.get('provider'); slug=row.get('slug',''); pid=row.get('id'); tags=row.get('tags')
        expected={'leetcode':f'https://leetcode.com/problems/{slug}/','hackerrank':f'https://www.hackerrank.com/challenges/{slug}/problem'}.get(provider)
        if not expected or not isinstance(slug,str) or not re.fullmatch(r'[a-z0-9-]+',slug) or pid!=f'{provider}-{slug}' or pid in seen or row.get('url')!=expected:raise ValueError(f'Invalid or duplicate reference: {pid}')
        if not isinstance(row.get('title'),str) or not row['title'].strip() or row.get('difficulty') not in DIFFICULTIES or not isinstance(tags,list) or not tags or not all(isinstance(t,str) and t.strip() for t in tags) or len(tags)!=len(set(tags)):raise ValueError(f'Invalid reference metadata: {pid}')
        if not isinstance(row.get('provenance'),dict) or not row['provenance'].get('metadata'):raise ValueError(f'Missing provenance: {pid}')
        if set(row)&{'tests','statement','inputFormat','outputFormat','hint','chapter','examples','testCount','accepted'}:raise ValueError(f'Reference contains executable content: {pid}')
        seen.add(pid)
    return rows
def public_reference(row):
    return {**row,'kind':'reference','topic':row['tags'][0],'chapter':0,'examples':[],'testCount':0}
