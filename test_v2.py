import unittest,tempfile,threading,json,os
from pathlib import Path
from bureau import Store,Controller,Workspace,DemoAPI,profile_path,Agent

class V2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.project=self.root/'project'; self.project.mkdir(); self.store=Store(self.project,self.root/'state',self.root/'global.json'); self.events=[]
        self.ctrl=Controller(DemoAPI(),self.project,'demo',5,False,lambda k,s:self.events.append((k,s)),lambda *_:True,self.store)
    def tearDown(self): self.tmp.cleanup()
    def test_memory_scopes(self):
        self.ctrl.handle('/remember Python preferred'); self.ctrl.handle('/remember-global concise answers'); self.ctrl.handle('/system use unittest'); self.ctrl.handle('/system-global be direct')
        other=Store(self.root/'other',self.root/'state',self.root/'global.json')
        self.assertIn('Python preferred',self.store.system()); self.assertIn('use unittest',self.store.system()); self.assertNotIn('Python preferred',other.system()); self.assertIn('concise answers',other.system()); self.assertIn('be direct',other.system()); self.ctrl.handle('/forget all'); self.assertNotIn('Python preferred',self.store.system())
    def test_session(self):
        self.ctrl.handle('inspect'); id=self.store.session['id']; self.assertGreater(len(self.ctrl.agent.history),2); self.ctrl.handle('/new'); self.assertNotEqual(id,self.store.session['id']); self.ctrl.handle('/resume '+id); self.assertGreater(len(self.ctrl.agent.history),2); self.assertEqual(self.store.session['id'],id)
    def test_memory_tool_denied(self):
        self.ctrl.ws.approve=lambda *_:False; self.assertEqual(self.ctrl.ws.run('remember',{'note':'x'}),'Denied by user'); self.assertEqual(self.store.options()['memory'],[])
    def test_undo(self):
        self.ctrl.ws.run('write_file',{'path':'x','content':'one'}); self.ctrl.ws.run('edit_file',{'path':'x','old':'one','new':'two'}); self.ctrl.handle('/undo'); self.assertEqual((self.project/'x').read_text(),'one'); self.ctrl.handle('/undo'); self.assertFalse((self.project/'x').exists())
    def test_undo_conflict(self):
        self.ctrl.ws.run('write_file',{'path':'x','content':'one'}); (self.project/'x').write_text('changed'); self.assertRaises(ValueError,self.ctrl.handle,'/undo')
    def test_new_tools(self):
        (self.project/'x.py').write_text('a\nb\nc'); self.assertEqual(self.ctrl.ws.run('read_lines',{'path':'x.py','start':'2','end':'3'}),'2: b\n3: c'); self.assertEqual(self.ctrl.ws.run('glob',{'pattern':'*.py'}),'x.py'); self.ctrl.ws.run('plan',{'steps':'1. test'}); self.assertEqual(self.store.session['plan'],'1. test')
    def test_system_file_and_reset(self):
        (self.project/'rules.md').write_text('Prefer pytest'); self.ctrl.handle('/system-file rules.md'); self.assertIn('Prefer pytest',self.store.system()); self.ctrl.handle('/system-reset'); self.assertNotIn('Prefer pytest',self.store.system())
    def test_profile_validation(self):
        for s in ('../oops','a/b',''): self.assertRaises(ValueError,profile_path,s)
    def test_cancellation(self):
        self.ctrl.stop.set(); self.assertEqual(self.ctrl.agent.run('inspect'),''); self.assertEqual(self.ctrl.agent.history,[])
if __name__=='__main__': unittest.main()
