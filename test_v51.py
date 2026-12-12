import json
import tempfile
import unittest
from pathlib import Path
from bureau import Agent, Workspace, TOOLS, ScriptedAPI
from react_engine import ReActCycle


class LoopTests(unittest.TestCase):
    def test_explicit_transition_order(self):
        c=ReActCycle(TOOLS,2)
        with self.assertRaises(RuntimeError): c.advance('act')
        for phase in ('reason','act','observe'): self.assertIn(phase.upper(),c.advance(phase))
        self.assertIn('DECIDE',c.decide('continue','again'))
        c.advance('reason'); c.decide('finish','model finished')
        with self.assertRaises(RuntimeError): c.advance('reason')

    def test_budget(self):
        c=ReActCycle(TOOLS,1); c.advance('reason'); c.advance('act'); c.advance('observe'); c.decide('continue','again')
        with self.assertRaises(RuntimeError): c.advance('reason')

    def test_single_action_and_observation(self):
        class Mock:
            system=''; usage={}; kind='openai'; base='mock'; model='mock'
            def turn(self, messages, tools):
                if messages[-1]['role']=='user':
                    args={'path':'one','content':'hello'}; extra={'path':'two','content':'no'}
                    return {'role':'assistant','content':'','tool_calls':[]},'',[('1','write_file',args),('2','write_file',extra)]
                self.assertions=[m['content'] for m in messages if m['role']=='tool']
                return {'role':'assistant','content':'Finished'},'Finished',[]
            def results(self,items): return [{'role':'tool','tool_call_id':i,'content':s} for i,s in items]
        with tempfile.TemporaryDirectory() as tmp:
            api=Mock(); events=[]; ws=Workspace(tmp,lambda *_:True)
            self.assertEqual(Agent(api,ws,emit=lambda *a:events.append(a)).run('create one'),'Finished')
            self.assertTrue((Path(tmp)/'one').is_file()); self.assertFalse((Path(tmp)/'two').exists())
            self.assertTrue(api.assertions[0].startswith('Wrote one')); self.assertTrue(api.assertions[1].startswith('Deferred:'))
            self.assertEqual([s.split(' | ')[1] for k,s in events if k=='react'],['REASON','ACT','OBSERVE','DECIDE','REASON','DECIDE'])

    def test_denial_observed_then_budget_halt(self):
        class Mock:
            system=''; usage={}
            def turn(self,messages,tools): return {'role':'assistant','content':''},'',[('1','write_file',{'path':'x','content':'no'})]
            def results(self,items): return [{'role':'tool','tool_call_id':i,'content':s} for i,s in items]
        with tempfile.TemporaryDirectory() as tmp:
            events=[]; a=Agent(Mock(),Workspace(tmp,lambda *_:False),max_steps=1,emit=lambda *a:events.append(a))
            self.assertEqual(a.run('create x'),''); self.assertFalse((Path(tmp)/'x').exists())
            self.assertTrue(any('Denied by user' in s for k,s in events if k=='result'))
            self.assertTrue(any('budget exhausted' in s for k,s in events if k=='react'))

    def test_demo_label(self):
        with tempfile.TemporaryDirectory() as tmp:
            events=[]; ws=Workspace(tmp,lambda *_:True); a=Agent(ScriptedAPI(False),ws,emit=lambda *x:events.append(x))
            a.run('build demo'); self.assertTrue(any('Scripted observation' in s for k,s in events if k=='react'))
            self.assertFalse((Path(tmp)/'cli.py').exists())

if __name__=='__main__': unittest.main()
