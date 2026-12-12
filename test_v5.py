import json, os, tempfile, threading, unittest
from pathlib import Path
from unittest.mock import patch
from bureau import API, Agent, Controller, ScriptedAPI, Store, TOOLS, Workspace
from react_engine import ReActCycle, accounts, cli_environment, decode_decision, codex_turn


def decision(kind='action', tool='write_file', arguments=None, answer=''):
    return json.dumps(dict(kind=kind, summary='Public action', tool=tool,
                           arguments_json=json.dumps(arguments if arguments is not None else {'path':'out','content':'hello'}), answer=answer))


class ReActTests(unittest.TestCase):
    def test_decision_validation(self):
        _, text, calls=decode_decision(decision(),TOOLS)
        self.assertEqual(text,'Public action'); self.assertEqual(calls[0][1],'write_file')
        for raw in (decision(tool='unregistered'), decision(arguments={'path':'x'}), decision(arguments={'path':'x','content':3}), decision(answer='also final'), 'not json'):
            with self.assertRaises(ValueError): decode_decision(raw,TOOLS)
    def test_final(self):
        msg,text,calls=decode_decision(decision('final','',{},'Finished'),[])
        self.assertEqual((msg['content'],text,calls),('Finished','Finished',[]))
    def test_read_only(self):
        self.assertIn('read-only',ReActCycle(TOOLS,5).validate('bash',{'command':'true'},{'read_file'}))
    def test_denial_never_retried(self):
        cycle=ReActCycle(TOOLS,5); args={'command':'true'}
        cycle.observe('bash',args,'Denied by user')
        self.assertIn('already denied',cycle.validate('bash',args)); self.assertTrue(cycle.stalled)
    def test_no_progress(self):
        cycle=ReActCycle(TOOLS,5); args={'path':'.'}
        for _ in range(2):
            self.assertIsNone(cycle.validate('list_files',args)); cycle.observe('list_files',args,'same')
        self.assertIn('repeated action',cycle.validate('list_files',args)); self.assertTrue(cycle.stalled)
    def test_environment_no_keys(self):
        with patch.dict(os.environ,{'OPENAI_API_KEY':'secret','CODEX_API_KEY':'secret','XAI_API_KEY':'secret','PATH':'/bin'}):
            env=cli_environment(); self.assertNotIn('OPENAI_API_KEY',env); self.assertNotIn('CODEX_API_KEY',env); self.assertNotIn('XAI_API_KEY',env); self.assertEqual(env['PATH'],'/bin')
    def test_chatgpt_profile_uses_bridge(self):
        api=API(dict(kind='codex',base='codex://official-cli',model='default',key=''))
        self.assertEqual(api.models(),['default']); self.assertEqual(api.key,'')
        with patch('bureau.codex_turn',return_value=({'role':'assistant','content':'ok'},'ok',[])) as run:
            api.allowed_tools={'read_file'}; self.assertEqual(api.turn([])[1],'ok')
            self.assertEqual([x['name'] for x in run.call_args.args[2]],['read_file'])
    def test_native_disabled_in_demo(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); c=Controller(ScriptedAPI(False),p,'demo',5,False,lambda *_:None,lambda *_:True,Store(p,p/'state',p/'global.json'))
            with patch('bureau.launch_native') as native:
                with self.assertRaises(ValueError): c.handle('/native claude')
                native.assert_not_called()
    def test_native_disabled_in_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); api=API(dict(kind='codex',base='codex://official-cli',model='default')); c=Controller(api,p,'test',5,False,lambda *_:None,lambda *_:True,Store(p,p/'state',p/'global.json')); c.handle('/mode plan')
            with patch('bureau.launch_native') as native:
                with self.assertRaises(ValueError): c.handle('/native codex')
                native.assert_not_called()
    def test_codex_cli_mock_end_to_end(self):
        # Fake native client is a test fixture, never a real subscription request.
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); exe=p/'codex'; project=p/'project'; project.mkdir()
            exe.write_text('''#!/usr/bin/env python3
import json, os, pathlib, sys
args=sys.argv[1:]
assert 'OPENAI_API_KEY' not in os.environ
assert 'CODEX_API_KEY' not in os.environ
if args==['login','status']:
 print('Logged in using ChatGPT'); sys.exit(0)
assert '--ignore-user-config' in args and '--ephemeral' in args
assert args[args.index('--sandbox')+1]=='read-only'
assert pathlib.Path.cwd().name.startswith('bureau-codex-')
prompt=sys.stdin.read(); payload=json.loads(prompt.split('\\n\\n',1)[1]); history=payload['conversation']
if history[-1]['role']=='tool':
 assert history[-1]['content'].startswith('Wrote out')
 answer=dict(kind='final',summary='',tool='',arguments_json='{}',answer='Finished')
else:
 answer=dict(kind='action',summary='Create example',tool='write_file',arguments_json=json.dumps({'path':'out','content':'hello'}),answer='')
pathlib.Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(answer))
''')
            exe.chmod(0o755)
            api=API(dict(kind='codex',base='codex://official-cli',model='default'))
            ws=Workspace(project,lambda *_:True)
            with patch.dict(os.environ,{'PATH':str(p)+':'+os.environ['PATH'],'OPENAI_API_KEY':'should-not-leak'}):
                self.assertEqual(Agent(api,ws,emit=lambda *_:None).run('Create file'),'Finished')
            self.assertEqual((project/'out').read_text(),'hello')
    def test_auth_fail_closed(self):
        with patch('react_engine.shutil.which',return_value='/fake/codex'), patch('react_engine.subprocess.run') as run, patch('react_engine.subprocess.Popen') as popen:
            run.return_value.returncode=0; run.return_value.stdout='Logged in using API key'; run.return_value.stderr=''
            with self.assertRaisesRegex(RuntimeError,'ChatGPT'): codex_turn('system',[],[])
            popen.assert_not_called()
    def test_denied_loop_integration(self):
        class RepeatAPI:
            system=''; usage={}; kind='openai'; base='mock'; model='mock'
            def turn(self, messages, tools):
                args={'path':'out','content':'hello'}; return {'role':'assistant','content':'','tool_calls':[]},'',[('1','write_file',args)]
            def results(self,items): return [{'role':'tool','tool_call_id':i,'content':s} for i,s in items]
        with tempfile.TemporaryDirectory() as tmp:
            calls=[]; events=[]; ws=Workspace(tmp,lambda *a:calls.append(a) or False)
            Agent(RepeatAPI(),ws,emit=lambda *a:events.append(a)).run('create file')
            self.assertEqual(len(calls),1); self.assertFalse((Path(tmp)/'out').exists()); self.assertTrue(any('ReAct stopped' in s for _,s in events))

if __name__=='__main__': unittest.main()
