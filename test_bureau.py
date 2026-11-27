import unittest, tempfile, json, contextlib, io, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from bureau import Workspace, API, Agent

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.w=Workspace(self.root,lambda *_:True)
    def tearDown(self): self.tmp.cleanup()
    def test_read_write_edit_search(self):
        self.assertIn('Wrote',self.w.run('write_file',{'path':'src/a.py','content':'hello\n'}))
        self.assertEqual(self.w.run('read_file',{'path':'src/a.py'}),'hello\n')
        self.assertIn('Wrote',self.w.run('edit_file',{'path':'src/a.py','old':'hello','new':'world'}))
        self.assertIn('src/a.py:1: world',self.w.run('search',{'query':'world'}))
    def test_denied(self):
        w=Workspace(self.root,lambda *_:False)
        self.assertEqual(w.run('write_file',{'path':'a','content':'x'}),'Denied by user'); self.assertFalse((self.root/'a').exists())
        self.assertEqual(w.run('bash',{'command':'touch a'}),'Denied by user')
    def test_paths(self):
        for p in ('../outside','/etc/passwd','.env'):
            self.assertIn('Tool error',self.w.run('read_file',{'path':p}))
        (self.root/'link').symlink_to('/etc/passwd'); self.assertIn('Tool error',self.w.run('read_file',{'path':'link'}))
    def test_shell(self): self.assertIn('Exit code: 0\nhello',self.w.run('bash',{'command':'printf hello'}))
    def test_openai_and_anthropic_loop(self):
        for kind in ('openai','anthropic'):
            requests=[]
            class Handler(BaseHTTPRequestHandler):
                def log_message(self,*a): pass
                def do_POST(self):
                    body=json.loads(self.rfile.read(int(self.headers['Content-Length']))); requests.append(body)
                    if kind=='openai':
                        msg={'content':None,'tool_calls':[{'id':'t1','type':'function','function':{'name':'write_file','arguments':json.dumps({'path':'out','content':'ok'})}}]} if len(requests)==1 else {'content':'Done'}
                        result={'choices':[{'message':msg}]}
                    else:
                        blocks=[{'type':'tool_use','id':'t1','name':'write_file','input':{'path':'out','content':'ok'}}] if len(requests)==1 else [{'type':'text','text':'Done'}]
                        result={'content':blocks}
                    data=json.dumps(result).encode(); self.send_response(200); self.end_headers(); self.wfile.write(data)
            server=HTTPServer(('127.0.0.1',0),Handler); t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
            try:
                api=API(dict(kind=kind,base=f'http://127.0.0.1:{server.server_port}',model='mock',key='',env=''))
                with contextlib.redirect_stdout(io.StringIO()): self.assertEqual(Agent(api,self.w).run('write out'),'Done')
                self.assertEqual((self.root/'out').read_text(),'ok'); self.assertEqual(len(requests),2); self.assertTrue(requests[0]['tools'])
                self.assertIn('t1',json.dumps(requests[1]['messages'][-1]))
            finally: server.shutdown(); server.server_close(); t.join()
if __name__=='__main__': unittest.main()
