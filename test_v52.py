import argparse
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from bureau import ShowcaseAPI, make_controller, run_showcase
from showcase import PROJECTS, VirtualProject, steps_for, type_prompt

class ShowcaseTests(unittest.TestCase):
    def ctrl(self, root, permission='ask', steps=30):
        events=[]
        args=argparse.Namespace(demo_root=str(root),root='/',profile='demo',max_steps=steps,chat_only=False,permissions=permission,no_animation=True)
        c=make_controller(ShowcaseAPI(0),args,lambda *a:events.append(a),lambda *_:self.fail('Autoplay must not prompt for real approval'))
        c.ws.run=lambda *a:self.fail('Real workspace tool invoked')
        return c,events
    def test_all_projects(self):
        for name,p in PROJECTS.items():
            with self.subTest(project=name), tempfile.TemporaryDirectory() as d:
                root=Path(d); c,events=self.ctrl(root)
                with patch('bureau.API.request',side_effect=AssertionError('Network')), patch('bureau.subprocess.Popen',side_effect=AssertionError('Shell')):
                    self.assertTrue(run_showcase(c,name))
                self.assertEqual([s for k,s in events if k=='you'],[p['build'],p['improve'],p['polish']])
                self.assertEqual(set(c.agent.api.virtual.files),{p['file'],'test_'+p['file'],'README.md'})
                self.assertFalse((root/p['file']).exists())
                self.assertFalse((root/'README.md').exists())
                results=[s for k,s in events if k=='result']
                self.assertTrue(any('Exit code: 1 (scripted)' in s for s in results))
                self.assertEqual(sum('Exit code: 0 (scripted)' in s for s in results),2)
                self.assertTrue(any('SHOWCASE COMPLETE' in s for k,s in events if k=='notice'))
                self.assertTrue(any(k=='demo_typing' for k,s in events))
                self.assertEqual(c.ws.permission,'ask')
    def test_fixture_consistency(self):
        # Verify the trusted fixture source in memory, not during the demo itself.
        for name,p in PROJECTS.items():
            v=VirtualProject()
            for i in range(3):
                for _,tool,args,_,output in steps_for(p,i):
                    if tool: self.assertFalse(v.apply(tool,args,output).startswith('Tool error:'))
                namespace={}; exec(v.files[p['file']],namespace)
                cases=p['base']+(p['extra'] if i else [])
                failures=sum(eval(expr,namespace)!=expected for expr,expected in cases)
                self.assertEqual(failures,1 if i==1 else 0,name)
    def test_read_only_halts(self):
        with tempfile.TemporaryDirectory() as d:
            c,events=self.ctrl(Path(d),'read-only'); self.assertFalse(run_showcase(c,'orbit'))
            self.assertFalse(c.agent.api.virtual.files); self.assertFalse(c.agent.api.finished)
            self.assertFalse(any('SHOWCASE COMPLETE' in s for k,s in events))
    def test_budget_halts(self):
        with tempfile.TemporaryDirectory() as d:
            c,events=self.ctrl(Path(d),steps=1); self.assertFalse(run_showcase(c,'pixel')); self.assertFalse(c.agent.api.finished)
    def test_cancel_during_typing(self):
        e=[]; self.assertFalse(type_prompt('abc',lambda *a:e.append(a),lambda _:True,1)); self.assertEqual(e[-1],('demo_typing',''))
    def test_cancel_between_tasks(self):
        with tempfile.TemporaryDirectory() as d:
            c,events=self.ctrl(Path(d)); original=c.agent.run
            def stop_after(prompt):
                r=original(prompt); c.stop.set(); return r
            c.agent.run=stop_after; self.assertFalse(run_showcase(c,'ledger')); self.assertEqual(sum(k=='you' for k,s in events),1)
    def test_replay_resets_virtual_workspace(self):
        with tempfile.TemporaryDirectory() as d:
            c,events=self.ctrl(Path(d)); self.assertTrue(run_showcase(c,'pixel')); self.assertTrue(run_showcase(c,'cirrus')); self.assertNotIn('pixel.py',c.agent.api.virtual.files)

if __name__=='__main__': unittest.main()
