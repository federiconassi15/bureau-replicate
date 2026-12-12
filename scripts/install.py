#!/usr/bin/env python3
"""Install the checked-out Bureau source for the current user, without sudo."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MARKER='BUREAU_REPLICATE_LAUNCHER_V1'

def install():
    if sys.version_info < (3,10): raise SystemExit('Python 3.10+ required')
    if hasattr(os,'geteuid') and os.geteuid()==0: raise SystemExit('Run as your normal user, not root.')
    home=Path.home()
    if os.name=='nt':
        base=Path(os.environ['LOCALAPPDATA'])/'BureauReplicate'; app=base/'app'; bindir=base/'bin'
        launcher=bindir/'bureau-replicate.cmd'
        text='@echo off\nREM '+MARKER+'\nset "PYTHONUTF8=1"\n"'+sys.executable+'" "%~dp0..\\app\\bureau.py" %*\n'
    else:
        app=Path(os.environ.get('XDG_DATA_HOME',home/'.local/share'))/'bureau-replicate'; bindir=home/'.local/bin'
        launcher=bindir/'bureau-replicate'
        text='#!/usr/bin/env bash\n# '+MARKER+'\nexec python3 "${XDG_DATA_HOME:-$HOME/.local/share}/bureau-replicate/bureau.py" "$@"\n'
    if app.is_symlink() or bindir.is_symlink(): raise SystemExit('Refusing symlinked install directories')
    app.mkdir(parents=True,exist_ok=True); bindir.mkdir(parents=True,exist_ok=True)
    if launcher.is_symlink() or (launcher.exists() and MARKER not in launcher.read_text(encoding='utf-8')):
        raise SystemExit(f'Refusing to overwrite unrelated launcher: {launcher}')
    names=('bureau.py','react_engine.py','showcase.py')
    for name in names:
        if (app/name).is_symlink(): raise SystemExit(f'Refusing symlink: {app/name}')
    with tempfile.TemporaryDirectory(prefix='.upgrade-',dir=app) as directory:
        stage=Path(directory)
        for name in names: shutil.copyfile(ROOT/name,stage/name)
        subprocess.run([sys.executable,str(stage/'bureau.py'),'--version'],check=True)
        for name in names:
            if (app/name).exists():
                with tempfile.NamedTemporaryFile(prefix=name+'.backup-',dir=app,delete=False) as backup: dest=backup.name
                shutil.copy2(app/name,dest)
        for name in reversed(names): os.replace(stage/name,app/name)
        # Stage the launcher on its destination filesystem, including on Windows.
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=bindir,delete=False) as f:
            f.write(text); new=Path(f.name)
        try: new.chmod(0o755); os.replace(new,launcher)
        finally: new.unlink(missing_ok=True)
    if os.name!='nt':
        alias=bindir/'bureau'
        if not shutil.which('bureau') and not alias.exists() and not alias.is_symlink(): alias.symlink_to('bureau-replicate')
    print('\nBUREAU // NEXUS 5.2  |  INSTALLED')
    print('Reason > Act > Observe > Decide')
    print(f'Launch: {launcher} --onboard')
    print(f'Demo:   {launcher} --demo')
    print('Existing Replicate memory, configuration and sessions were preserved.')
    if str(bindir) not in os.environ.get('PATH','').split(os.pathsep): print(f'Add {bindir} to your user PATH to use bureau-replicate directly.')

if __name__=='__main__': install()
