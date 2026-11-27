import unittest, tempfile, argparse
from pathlib import Path
from bureau import Workspace, Store, Controller, ScriptedAPI, make_controller
class V4Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.calls=[]; self.events=[]
        self.ws=Workspace(self.root,lambda *a:self.calls.append(a) or False)
    def tearDown(self): self.tmp.cleanup()
    def test_ask(self):
        self.assertIn('Denied',self.ws.run('write_file',{'path':'x','content':'hi'})); self.assertEqual(len(self.calls),1)
    def test_edits(self):
        self.ws.permission='edits'; self.assertIn('Wrote',self.ws.run('write_file',{'path':'x','content':'hi'})); self.assertFalse(self.calls)
        self.assertIn('Denied',self.ws.run('bash',{'command':'true'})); self.assertEqual(len(self.calls),1)
    def test_full(self):
        self.ws.permission='full'; self.assertIn('Exit code: 0',self.ws.run('bash',{'command':'printf yes'})); self.assertFalse(self.calls)
        self.assertIn('Tool error',self.ws.run('write_file',{'path':'../outside','content':'no'}))
    def test_read_only_overrides_full(self):
        self.ws.permission='full'; self.ws.read_only=True; self.assertIn('read-only',self.ws.run('bash',{'command':'true'}))
    def test_read_only_level(self):
        self.ws.permission='read-only'; self.assertIn('read-only',self.ws.run('write_file',{'path':'x','content':'hi'})); self.assertFalse(self.calls)
    def ctrl(self,approve=lambda *_:True):
        args=argparse.Namespace(demo_root=str(self.root),root='/',profile='demo',max_steps=10,chat_only=False,permissions='ask',no_animation=True)
        return make_controller(ScriptedAPI(False),args,lambda *a:self.events.append(a),approve)
    def test_full_requires_approval(self):
        c=self.ctrl(lambda *_:False); c.handle('/permissions full'); self.assertEqual(c.ws.permission,'ask')
    def test_full_not_persisted(self):
        c=self.ctrl(); c.handle('/permissions full'); self.assertEqual(c.ws.permission,'full'); self.assertEqual(self.ctrl().ws.permission,'ask')
    def test_script_does_not_run_tools(self):
        c=self.ctrl(); c.ws.permission='full'; c.ws.run=lambda *a: self.fail('Real tool execution in demo'); c.handle('build a CLI'); self.assertFalse((self.root/'cli.py').exists()); self.assertTrue(any('3 mock tests' in v for k,v in self.events)); self.assertEqual(c.store.session['metrics']['tools'],3)
    def test_demo_isolated(self):
        c=self.ctrl(); c.handle('/remember-global fake memory'); self.assertEqual(c.store.global_path,self.root/'global.json'); self.assertTrue((self.root/'global.json').exists()); self.assertRaises(ValueError,c.handle,'/profile default'); self.assertRaises(ValueError,c.handle,'/attach /etc/passwd')
    def test_script_denied(self):
        c=self.ctrl(lambda *_:False); c.handle('debug failing test'); self.assertTrue(any('Denied by user' in v for k,v in self.events)); self.assertFalse(any('mock tests' in v for k,v in self.events))
    def test_plan_blocks_demo_actions(self):
        c=self.ctrl(); c.handle('/mode plan'); c.handle('build an app'); self.assertTrue(any('Denied: read-only' in v for k,v in self.events))
    def test_demo_review(self):
        c=self.ctrl(); c.handle('review code'); self.assertTrue(any('findings are scripted' in v for k,v in self.events))
if __name__=='__main__': unittest.main()
