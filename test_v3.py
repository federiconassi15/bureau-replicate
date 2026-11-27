import json, tempfile, threading, time, unittest
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from bureau import API, Agent, Controller, DemoAPI, Store, Workspace, parse_sse

class V3Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name); self.project=self.root/'project'; self.project.mkdir(); self.events=[]
        self.store=Store(self.project,self.root/'state',self.root/'global.json')
        self.ctrl=self.controller()
    def controller(self):
        return Controller(DemoAPI(),self.project,'demo',5,False,lambda k,s:self.events.append((k,s)),lambda *_:True,self.store)
    def tearDown(self): self.temp.cleanup()
    def test_read_only(self):
        self.ctrl.handle('/mode plan')
        for name,args in [('write_file',{'path':'x','content':'hello'}),('bash',{'command':'touch x'}),('remember',{'note':'x'})]:
            self.assertIn('read-only',self.ctrl.ws.run(name,args))
        self.assertFalse((self.project/'x').exists()); self.ctrl.handle('/mode agent'); self.assertIn('Wrote',self.ctrl.ws.run('write_file',{'path':'x','content':'hello'}))
    def test_persisted_undo(self):
        self.ctrl.ws.run('write_file',{'path':'x','content':'hello'}); ident=self.store.session['id']
        self.store=Store(self.project,self.root/'state',self.root/'global.json'); self.assertTrue(self.store.resume(ident)); restored=self.controller(); restored.restore(); restored.handle('/undo'); self.assertFalse((self.project/'x').exists())
    def test_attachment_snapshot(self):
        (self.project/'a.txt').write_text('snapshot'); self.ctrl.handle('/attach a.txt'); (self.project/'a.txt').write_text('changed'); self.ctrl.handle('inspect file'); self.assertIn('snapshot',self.ctrl.agent.history[0]['content']); self.assertNotIn('changed',self.ctrl.agent.history[0]['content']); self.assertEqual(self.ctrl.attachments,[])
    def test_attachment_denied(self):
        (self.project/'a').write_text('secret-ish'); self.ctrl.approve=lambda *_:False; self.ctrl.handle('/attach a'); self.assertEqual(self.ctrl.attachments,[])
    def test_theme_memory_and_export(self):
        self.ctrl.handle('/theme ember'); self.ctrl.handle('/remember Rust is preferred'); self.ctrl.handle('/memory-find rust'); self.assertIn('Rust is preferred',self.events[-1][1]); self.ctrl.handle('/title Build demo'); self.ctrl.handle('/export'); path=list((self.store.directory/'exports').glob('*.md'))[0]; self.assertIn('# Build demo',path.read_text()); self.assertEqual(self.controller().theme,'ember')
    def test_metrics_and_recipe(self):
        self.ctrl.handle('/recipe ship a CLI'); self.assertIn('Task: a CLI',self.ctrl.agent.history[0]['content']); self.assertEqual(self.store.session['metrics']['requests'],2); self.assertEqual(self.store.session['metrics']['tools'],1)
    def test_outline_ignores_secrets(self):
        (self.project/'.env').write_text('private'); (self.project/'a').write_text('x'); result=self.ctrl.ws.run('outline',{'path':'.'}); self.assertIn('a  (1 B)',result); self.assertNotIn('.env',result)
    def test_cancel_shell(self):
        w=self.ctrl.ws; t=threading.Timer(.25,self.ctrl.stop.set); t.start(); start=time.monotonic()
        try: self.assertIn('interrupted',w.run('bash',{'command':'sleep 20'})); self.assertLess(time.monotonic()-start,3)
        finally: t.cancel()
    def test_stream_incomplete(self):
        with self.assertRaises(RuntimeError): parse_sse(['data: {"choices":[{"delta":{"content":"hi"}}]}'])
    def test_stream_fragmented_tools_http(self):
        responses=[ [ {'choices':[{'delta':{'content':'Working ','tool_calls':[{'index':0,'id':'t1','function':{'name':'write_file','arguments':'{"path":"x",'}}]}}]}, {'choices':[{'delta':{'tool_calls':[{'index':0,'function':{'arguments':'"content":"yes"}'}}]},'finish_reason':'tool_calls'}]} ], [ {'choices':[{'delta':{'content':'Done'},'finish_reason':'stop'}],'usage':{'prompt_tokens':12,'completion_tokens':3}} ] ]
        requests=[]
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*a): pass
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers['Content-Length']))); requests.append(body); self.send_response(200); self.send_header('Content-Type','text/event-stream'); self.end_headers()
                for item in responses[len(requests)-1]: self.wfile.write(('data: '+json.dumps(item)+'\n\n').encode())
                self.wfile.write(b'data: [DONE]\n\n')
        server=HTTPServer(('127.0.0.1',0),Handler); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            api=API(dict(kind='openai',base=f'http://127.0.0.1:{server.server_port}',model='mock')); api.streaming=True
            agent=Agent(api,self.ctrl.ws,emit=lambda k,s:self.events.append((k,s)),store=self.store)
            self.assertEqual(agent.run('write x'),'Done'); self.assertEqual((self.project/'x').read_text(),'yes'); self.assertTrue(requests[0]['stream']); self.assertIn(('stream','Working '),self.events); self.assertEqual(self.store.session['metrics']['output'],3)
        finally: server.shutdown(); server.server_close(); thread.join()
if __name__=='__main__': unittest.main()
