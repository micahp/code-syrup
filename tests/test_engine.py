import sys,unittest,json,os,io,contextlib,threading,base64
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
REFS=json.loads((server.ROOT/'tests/references.json').read_text())
def trusted_ref(language,code,stdin):
    # Tests only: execute pre-authored reference code, never incoming HTTP source.
    assert code in REFS.values()
    buf=io.StringIO();old=sys.stdin
    try:
        sys.stdin=io.StringIO(stdin)
        with contextlib.redirect_stdout(buf):exec(code,{})
    finally:sys.stdin=old
    return {'status':3,'stdout':buf.getvalue(),'stderr':'','compileOutput':'','time':'0.01','memory':1000}
class Tests(unittest.TestCase):
    def test_all_references(self):
        for pid,ref in REFS.items():
            with self.subTest(pid=pid):
                r=server.grade(dict(id=pid,language='python',source=ref,mode='submit'),trusted_ref)
                self.assertTrue(r['accepted']);self.assertEqual(r['passed'],r['total'])
    def test_hidden_data(self):
        p=server.public_catalog()[0];self.assertNotIn('tests',p);self.assertEqual(len(p['examples']),2)
        r=server.grade(dict(id=p['id'],language='python',source=REFS[p['id']],mode='submit'),trusted_ref)
        for c in r['cases']:
            if not c['public']:self.assertFalse({'input','actual','expected','error'} & c.keys())
    def test_examples_do_not_accept(self):
        r=server.grade(dict(id='daily-total',language='python',source=REFS['daily-total'],mode='run'),trusted_ref);self.assertEqual(r['passed'],2);self.assertFalse(r['accepted'])
    def test_negative(self):
        for status in (3,5,6,11):
            r=server.grade(dict(id='daily-total',language='cpp',source='bad',mode='submit'),lambda *a:dict(status=status,stdout='incorrect',stderr='',compileOutput='error'))
            self.assertFalse(r['accepted']);self.assertEqual(r['passed'],0)
    def test_validation(self):
        for p in ({},{'id':'daily-total','language':'bash','source':'x'},{'id':'daily-total','language':'python','source':'x','mode':'other'}):
            with self.assertRaises(ValueError):server.grade(p)
    def test_no_judge(self):
        with patch.dict(os.environ,{'JUDGE0_URL':''}):
            with self.assertRaises(server.JudgeError):server.judge('python','print(1)','')
    def test_http_adapter(self):
        requests=[]
        class Fake(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def respond(self,obj):
                b=json.dumps(obj).encode();self.send_response(200);self.end_headers();self.wfile.write(b)
            def do_POST(self):
                r=json.loads(self.rfile.read(int(self.headers['Content-Length'])));requests.append(r);self.respond({'token':'abc'})
            def do_GET(self):self.respond({'status':{'id':3},'stdout':base64.b64encode(b'42\n').decode(),'stderr':None,'compile_output':None,'time':'0.01','memory':1024})
        http=ThreadingHTTPServer(('127.0.0.1',0),Fake);t=threading.Thread(target=http.serve_forever,daemon=True);t.start()
        try:
            with patch.dict(os.environ,{'JUDGE0_URL':f'http://127.0.0.1:{http.server_port}'}):
                for lang,id in server.LANG.items():
                    r=server.judge(lang,'source','stdin');self.assertEqual(r['stdout'],'42\n');self.assertEqual(requests[-1]['language_id'],id);self.assertFalse(requests[-1]['enable_network']);self.assertEqual(base64.b64decode(requests[-1]['stdin']),b'stdin')
        finally:http.shutdown();http.server_close()
if __name__=='__main__':unittest.main(verbosity=2)
