"""CodeSyrup dev server. Untrusted code is sent only to a configured Judge0 instance."""
import base64,json,os,time,urllib.request,urllib.parse,urllib.error,threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from catalog_index import load_index,native_tags,public_reference
ROOT=Path(__file__).resolve().parent
CAT={p['id']:p for p in json.loads((ROOT/'data/catalog.json').read_text())}
INDEX=load_index()
if set(CAT)&{p['id'] for p in INDEX}:raise ValueError('Duplicate native/reference IDs')
LANG={'python':71,'javascript':63,'cpp':54,'java':62,'go':60,'ruby':72}
SLOTS=threading.BoundedSemaphore(4)
class JudgeError(Exception):pass
def b64(s):return base64.b64encode(s.encode()).decode()
def decode(s):return base64.b64decode(s or '').decode('utf-8','replace')
def judge(language,source,stdin):
    url=os.environ.get('JUDGE0_URL','').rstrip('/')
    if not url:raise JudgeError('No execution server configured. Set JUDGE0_URL to your sandboxed Judge0 instance and restart CodeSyrup.')
    headers={'Content-Type':'application/json','Accept':'application/json'}
    if os.environ.get('JUDGE0_TOKEN'):headers['X-Auth-Token']=os.environ['JUDGE0_TOKEN']
    if os.environ.get('JUDGE0_RAPIDAPI_KEY'):headers['X-RapidAPI-Key']=os.environ['JUDGE0_RAPIDAPI_KEY']
    if os.environ.get('JUDGE0_RAPIDAPI_HOST'):headers['X-RapidAPI-Host']=os.environ['JUDGE0_RAPIDAPI_HOST']
    ids={**LANG,**json.loads(os.environ.get('JUDGE0_LANGUAGE_IDS','{}'))}
    def request(path,body=None):
        req=urllib.request.Request(url+path, data=json.dumps(body).encode() if body is not None else None,headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=10) as r:return json.load(r)
        except (OSError,ValueError) as e:raise JudgeError('Execution service unavailable or rejected the submission.') from e
    submitted=request('/submissions?base64_encoded=true&wait=false',dict(language_id=ids[language],source_code=b64(source),stdin=b64(stdin),cpu_time_limit=2,wall_time_limit=5,memory_limit=256000,max_file_size=1024,enable_network=False))
    token=submitted.get('token')
    if not token:raise JudgeError('Execution service returned no submission token.')
    end=time.monotonic()+25
    while time.monotonic()<end:
        result=request('/submissions/'+urllib.parse.quote(token,safe='')+'?base64_encoded=true&fields=stdout,stderr,compile_output,message,status,time,memory')
        status=result.get('status',{}).get('id',0)
        if status not in (1,2):
            if status in (0,13,14):raise JudgeError('Execution service reported an internal or unsupported execution error.')
            return dict(status=status,stdout=decode(result.get('stdout')),stderr=decode(result.get('stderr')),compileOutput=decode(result.get('compile_output')),time=result.get('time'),memory=result.get('memory'))
        time.sleep(.3)
    raise JudgeError('Execution service timed out waiting for a result.')
def public_catalog():
    return [{**{k:v for k,v in p.items() if k!='tests'},'examples':[{'input':t['input'],'output':t['output']} for t in p['tests'] if t['public']],'testCount':len(p['tests']),'kind':'practice','provider':'codesyrup','tags':native_tags(p)} for p in CAT.values()]+[public_reference(p) for p in INDEX]
def normalize(s):return s.split()
def grade(payload,runner=judge):
    pid=payload.get('id');lang=payload.get('language');code=payload.get('source');mode=payload.get('mode','run')
    if pid not in CAT or lang not in LANG or not isinstance(code,str) or not code.strip() or len(code.encode())>50000 or mode not in ('run','submit','custom'):raise ValueError('Invalid problem, language, source or execution mode.')
    if not CAT[pid]['tests']:raise ValueError('Problem has no validated tests.')
    if mode=='custom':
        stdin=payload.get('stdin','')
        if not isinstance(stdin,str) or len(stdin.encode())>20000:raise ValueError('Custom input is too large.')
        r=runner(lang,code,stdin);return {'mode':mode,'cases':[r],'passed':None,'total':1,'accepted':False}
    cases=[t for t in CAT[pid]['tests'] if t['public'] or mode=='submit'];results=[]
    for i,t in enumerate(cases):
        r=runner(lang,code,t['input']);passed=r['status']==3 and normalize(r['stdout'])==normalize(t['output'])
        entry={'case':i+1,'passed':passed,'public':t['public'],'status':r['status'],'time':r.get('time'),'memory':r.get('memory')}
        if t['public']:entry.update(input=t['input'],expected=t['output'],actual=r['stdout'][:4000],error=(r['compileOutput'] or r['stderr'])[:4000])
        results.append(entry)
        if r['status']==6:break # compiler errors are identical for all cases
    passed=sum(x['passed'] for x in results)
    return {'mode':mode,'cases':results,'passed':passed,'total':len(cases),'accepted':mode=='submit' and passed==len(cases)}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT/'public'),**kw)
    def respond(self,data,status=200):
        b=json.dumps(data).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path=='/api/catalog':return self.respond(public_catalog())
        if self.path=='/api/health':return self.respond({'configured':bool(os.environ.get('JUDGE0_URL')),'languages':list(LANG)})
        if self.path.startswith('/api/'):return self.respond({'error':'Not found'},404)
        return super().do_GET()
    def do_POST(self):
        if self.path!='/api/execute':return self.respond({'error':'Not found'},404)
        if not SLOTS.acquire(blocking=False):return self.respond({'error':'Execution queue is full. Try again.'},429)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=100000:raise ValueError('Invalid request size.')
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict):raise ValueError('Invalid request.')
            self.respond(grade(data))
        except ValueError as e:self.respond({'error':str(e)},400)
        except JudgeError as e:self.respond({'error':str(e)},503)
        finally:SLOTS.release()
if __name__=='__main__':
    host=os.environ.get('HOST','127.0.0.1');port=int(os.environ.get('PORT','8080'));print(f'CodeSyrup: http://{host}:{port}',flush=True);ThreadingHTTPServer((host,port),Handler).serve_forever()
