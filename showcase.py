"""Offline, fictional project fixtures and timed ReAct showcase helpers.
No shell, model, or project filesystem access occurs in this module.
"""
import difflib
import json
import random

# Each project has three scripted conversations: build, improve, fix/polish.
PROJECTS = {
    'orbit': dict(title='ORBIT / Task Manager', file='orbit.py', fn='visible',
        build='Build Orbit, a small Python task manager with task search and unit tests.',
        improve='Nice. Make search case-insensitive and ignore accidental spaces around the query.',
        polish='Fix the failing whitespace test, rerun everything, and write a clean README.',
        source="def visible(tasks, query=''):\n    return [t for t in tasks if query in t]\n",
        old='query in t', new='query.casefold() in t.casefold()', fix_old='query.casefold()', fix_new='query.strip().casefold()',
        base=[("visible(['Study', 'Code'], '')", ['Study','Code']), ("visible(['Study','Code'], 'Cod')", ['Code']), ("visible([], '')", [])],
        extra=[("visible(['Study'], 'study')", ['Study']), ("visible(['Study'], ' study ')", ['Study'])], failure='Search query contains leading/trailing whitespace.', feature='Case-insensitive task search'),
    'cirrus': dict(title='CIRRUS / Weather Dashboard', file='cirrus.py', fn='temperature',
        build='Build Cirrus, a weather dashboard prototype using offline weather fixtures and unit tests.',
        improve='Add Fahrenheit conversion, and accept lowercase unit names too.',
        polish='Fix the lowercase unit regression, run the suite again, and document the offline prototype.',
        source="def temperature(celsius, unit='C'):\n    return celsius\n",
        old='return celsius', new="return celsius * 9 / 5 + 32 if unit == 'F' else celsius", fix_old="unit == 'F'", fix_new="unit.upper() == 'F'",
        base=[('temperature(0)',0),('temperature(20)',20),('temperature(-5)',-5)], extra=[("temperature(0, 'F')",32),("temperature(20, 'f')",68)], failure='Lowercase f was not normalized before conversion.', feature='Fahrenheit conversion'),
    'ledger': dict(title='LEDGER / Expense Tracker', file='ledger.py', fn='total',
        build='Build Ledger, a Python expense tracker prototype that totals transactions and includes tests.',
        improve='Add category filtering. Food and food should count as the same category.',
        polish='Fix the category capitalization bug, verify totals, and add a usage README.',
        source="def total(values, category=None):\n    return sum(amount for label, amount in values)\n",
        old='for label, amount in values)', new='for label, amount in values if category is None or label == category)', fix_old='label == category', fix_new='label.casefold() == category.casefold()',
        base=[("total([('Food',10),('Bus',5)])",15),('total([])',0),("total([('Food',3)])",3)], extra=[("total([('Food',10),('Bus',5)], 'Food')",10),("total([('Food',10)], 'food')",10)], failure='Category matching is case-sensitive.', feature='Category-filtered totals'),
    'pixel': dict(title='PIXEL / Arcade Game', file='pixel.py', fn='move',
        build='Build Pixel, a tiny terminal arcade movement prototype with unit tests.',
        improve='Add arena boundaries so the player cannot move beyond either wall.',
        polish='The right-wall test failed. Fix the movement bounds, rerun tests, and document the controls.',
        source='def move(pos, delta, size=10):\n    return pos + delta\n',
        old='return pos + delta', new='return max(0, pos + delta)', fix_old='max(0, pos + delta)', fix_new='min(size - 1, max(0, pos + delta))',
        base=[('move(3, 2)',5),('move(5, -2)',3),('move(4, 0)',4)], extra=[('move(0, -1)',0),('move(9, 1)',9)], failure='Movement clamps the left wall but not the right wall.', feature='Arena boundary collision'),
    'signal': dict(title='SIGNAL / Status Monitor', file='signal.py', fn='status',
        build='Build Signal, a lightweight service-status monitor using simulated latency data and unit tests.',
        improve='Add a configurable slow-response threshold. The threshold itself should count as slow.',
        polish='Fix the threshold boundary condition, rerun tests, and add the configuration docs.',
        source="def status(latency, threshold=100):\n    return 'ok'\n",
        old="return 'ok'", new="return 'slow' if latency > threshold else 'ok'", fix_old='latency > threshold', fix_new='latency >= threshold',
        base=[('status(10)','ok'),('status(50)','ok'),('status(99)','ok')], extra=[('status(150)','slow'),('status(100)','slow')], failure='Equality at the threshold is classified as OK.', feature='Configurable latency threshold'),
}


def test_source(project, extended=False):
    cases = project['base'] + (project['extra'] if extended else [])
    lines = ['import unittest', f"from {project['file'][:-3]} import {project['fn']}", '', 'class ProjectTests(unittest.TestCase):']
    for i, (expr, expected) in enumerate(cases, 1):
        lines += [f'    def test_case_{i:02d}(self):', f'        self.assertEqual({expr}, {expected!r})', '']
    return '\n'.join(lines)


def steps_for(project, turn):
    p = project; file = p['file']; tests = 'test_' + file
    def step(text, tool=None, args=None, seconds=0.0, output=None):
        return (text, tool, args or {}, seconds, output)
    def run(count, fail=False):
        if fail:
            expr, expected = p['extra'][-1]
            output = f'test_case_05 ... FAIL\nAssertionError: {expr} did not equal {expected!r}\n{p["failure"]}\nRan {count} mock tests: 1 failure\nExit code: 1 (scripted)'
        else:
            output = '\n'.join(f'test_case_{i:02d} ... ok' for i in range(1,count+1)) + f'\nRan {count} mock tests\nOK\nExit code: 0 (scripted)'
        return step('I will run the virtual test suite and inspect its output.', 'bash', {'command':'python -m unittest -v'}, 4.2, output)
    if turn == 0:
        return [step('I will inspect the empty workspace before building.', 'list_files', {'path':'.'}, .9),
            step('I will lay out the implementation and verification steps.', 'plan', {'steps':'Inspect workspace\nImplement prototype\nCreate tests\nVerify build'}, .6),
            step('I will implement the first version of the core module.', 'write_file', {'path':file,'content':p['source']}, 2.8),
            step('I will add tests for the initial behavior.', 'write_file', {'path':tests,'content':test_source(p)}, 2.2),
            run(3), step('Initial virtual prototype built. The three scripted tests passed. Ready for the next feature.')]
    if turn == 1:
        return [step('I will inspect the existing implementation before modifying it.', 'read_file', {'path':file}, 1.1),
            step('I will add '+p['feature'].lower()+'.', 'edit_file', {'path':file,'old':p['old'],'new':p['new']}, 2.8),
            step('I will add regression coverage for the requested feature.', 'write_file', {'path':tests,'content':test_source(p,True)}, 2.3),
            run(5,True), step('The virtual test run exposed one edge case: '+p['failure']+' The feature needs a correction before I can call it complete.')]
    return [step('I will inspect the current implementation and isolate the failing condition.', 'read_file', {'path':file}, 1.1),
        step('I will apply a focused fix to the failing edge case.', 'edit_file', {'path':file,'old':p['fix_old'],'new':p['fix_new']}, 2.8),
        run(5), step('I will document the finished prototype and how to run its tests.', 'write_file', {'path':'README.md','content':f"# {p['title']}\n\nVirtual demo prototype. Feature: {p['feature']}.\n\nRun the test suite: python -m unittest -v\n"}, 2.0),
        step('I will review the virtual changes before wrapping up.', 'git_diff', {}, 1.2),
        step('Showcase complete: feature added, edge case fixed, documentation written, and all five scripted tests passed. No real project files or commands were used.')]


class VirtualProject:
    def __init__(self):
        self.files = {}; self.changes = []

    def apply(self, name, args, output=None):
        if name == 'list_files': return '\n'.join(sorted(self.files)) or '(empty virtual workspace)'
        if name == 'read_file': return self.files.get(args['path'], 'Tool error: virtual file not found')
        if name == 'plan': return 'Virtual plan updated'
        if name == 'bash': return output or 'Tool error: no scripted command result'
        if name == 'git_diff': return '\n'.join(self.changes)[-10000:] or '(no virtual changes)'
        if name not in ('write_file','edit_file'): return 'Tool error: unsupported virtual action'
        path = args['path']; old = self.files.get(path,'')
        if name == 'edit_file':
            if not args['old'] or old.count(args['old']) != 1: return 'Tool error: virtual patch mismatch'
            new = old.replace(args['old'], args['new'], 1)
        else: new = args['content']
        self.files[path] = new
        diff = ''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='before/'+path,tofile='after/'+path))
        self.changes.append(diff)
        return f'Virtual edit: {path} ({len(new)} characters)\n'+diff


def select_project(key):
    return random.choice(tuple(PROJECTS)) if key == 'random' else key


def type_prompt(prompt, emit, wait, speed):
    if not speed: emit('demo_typing',prompt); emit('demo_typing',''); return not wait(0)
    for i in range(1,len(prompt)+1):
        emit('demo_typing',prompt[:i])
        if wait((.025 + (.075 if prompt[i-1] in '.,' else 0))*speed):
            emit('demo_typing',''); return False
    if wait(.45*speed): emit('demo_typing',''); return False
    emit('demo_typing',''); return True
