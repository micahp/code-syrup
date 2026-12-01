import sys,unittest,json,tempfile
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from catalog_index import load_index
class CatalogTests(unittest.TestCase):
    def test_reference_count_and_difficulty(self):
        self.assertEqual(Counter(p['provider'] for p in server.INDEX),{'leetcode':1000,'hackerrank':200})
        self.assertEqual({p['externalId'] for p in server.INDEX if p['provider']=='leetcode'},set(range(1,1001)))
        self.assertEqual({p['difficulty'] for p in server.INDEX},{'Easy','Medium','Hard'})
        self.assertTrue(all(p['tags'] for p in server.INDEX))
    def test_combined_catalog(self):
        rows=server.public_catalog()
        self.assertEqual(len(rows),len(server.CAT)+1200)
        self.assertEqual(len(rows),len({p['id'] for p in rows}))
        for p in rows:
            self.assertNotIn('tests',p)
            self.assertTrue(p['tags'])
            if p['kind']=='reference':
                self.assertEqual(p['testCount'],0)
                self.assertEqual(p['chapter'],0)
                self.assertNotIn('statement',p)
            else:self.assertGreater(p['testCount'],0)
    def test_reference_cannot_be_graded(self):
        def never(*a):raise AssertionError('Judge should not be invoked')
        for mode in ('run','submit','custom'):
            with self.assertRaises(ValueError):server.grade({'id':server.INDEX[0]['id'],'language':'python','source':'print(1)','mode':mode},never)
    def test_native_expansion_links(self):
        index_ids={p['id'] for p in server.INDEX}
        expanded=[p for p in server.CAT.values() if p['source'].get('relatedReference')]
        self.assertEqual(len(expanded),34)
        for p in expanded:
            self.assertIn(p['source']['relatedReference'],index_ids)
            self.assertEqual(p['chapter'],0)
            self.assertEqual(len(p['tests']),5)
            self.assertEqual(sum(t['public'] for t in p['tests']),2)
    def test_validator(self):
        row=server.INDEX[0]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'index.json'
            for rows in ([row,row],[{**row,'tags':[]}],[{**row,'url':'javascript:alert(1)'}],[{**row,'tests':[]}],[{**row,'difficulty':'Expert'}]):
                p.write_text(json.dumps(rows))
                with self.assertRaises(ValueError):load_index(p)
if __name__=='__main__':unittest.main()
