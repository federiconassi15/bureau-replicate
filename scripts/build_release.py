#!/usr/bin/env python3
"""Build the self-contained Linux installer and source ZIP for Bureau V5."""
import argparse
import base64
import hashlib
import io
import re
import textwrap
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL_HEADER = r'''#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ $(id -u) == 0 ]]; then echo 'Run as your normal user, not root.' >&2; exit 1; fi
command -v python3 >/dev/null || { echo 'Install Python first: sudo pacman -S --needed python' >&2; exit 1; }
python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
app="${XDG_DATA_HOME:-$HOME/.local/share}/bureau-replicate"
bin="$HOME/.local/bin"
launcher="$bin/bureau-replicate"
if [[ -L "$app" ]]; then echo 'Refusing a symlink application directory' >&2; exit 1; fi
mkdir -p "$app" "$bin"
if [[ -e "$launcher" || -L "$launcher" ]]; then
  if [[ -L "$launcher" ]] || ! grep -qx '# BUREAU_REPLICATE_LAUNCHER_V1' "$launcher"; then echo "Refusing to overwrite $launcher" >&2; exit 1; fi
fi
for name in bureau.py react_engine.py showcase.py; do
  if [[ -L "$app/$name" ]]; then echo "Refusing to overwrite symlink: $name" >&2; exit 1; fi
done
stage=$(mktemp -d "$app/.upgrade.XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
base64 -d > "$stage/payload.zip" <<'BUREAU_PAYLOAD'
'''
INSTALL_FOOTER = r'''BUREAU_PAYLOAD
printf '%s  %s\n' '__CHECKSUM__' "$stage/payload.zip" | sha256sum -c --status
python3 - "$stage" <<'BUREAU_EXTRACT'
import sys, zipfile
from pathlib import Path
stage=Path(sys.argv[1])
with zipfile.ZipFile(stage/'payload.zip') as archive:
    names={'bureau.py','react_engine.py','showcase.py'}
    if set(archive.namelist()) != names: raise SystemExit('Unexpected payload')
    for name in names: (stage/name).write_bytes(archive.read(name))
BUREAU_EXTRACT
python3 "$stage/bureau.py" --version
for name in bureau.py react_engine.py showcase.py; do
  if [[ -f "$app/$name" ]]; then backup=$(mktemp "$app/$name.backup.XXXXXX"); cp -p -- "$app/$name" "$backup"; fi
done
mv -f -- "$stage/showcase.py" "$app/showcase.py"
mv -f -- "$stage/react_engine.py" "$app/react_engine.py"
mv -f -- "$stage/bureau.py" "$app/bureau.py"
cat > "$stage/launcher" <<'BUREAU_LAUNCHER'
#!/usr/bin/env bash
# BUREAU_REPLICATE_LAUNCHER_V1
exec python3 "${XDG_DATA_HOME:-$HOME/.local/share}/bureau-replicate/bureau.py" "$@"
BUREAU_LAUNCHER
chmod 755 "$stage/launcher"
mv -f -- "$stage/launcher" "$launcher"
if ! command -v bureau >/dev/null 2>&1 && [[ ! -e "$bin/bureau" && ! -L "$bin/bureau" ]]; then
  ln -s bureau-replicate "$bin/bureau"
else
  echo 'Existing bureau command or alias preserved.'
fi
printf '\nBureau Replicate v5 // NEXUS installed.\nRun: %s --onboard\nAccounts: %s --accounts\nOffline: %s --demo\n' "$launcher" "$launcher" "$launcher"
case ":$PATH:" in *":$bin:"*) ;; *) echo 'For the short command, add ~/.local/bin to your PATH.' ;; esac
'''


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'dist')
    args=parser.parse_args(); out=args.out.resolve(); out.mkdir(parents=True,exist_ok=True)
    version=re.search(r"^VERSION = '([\d.]+)'",(ROOT/'bureau.py').read_text(),re.M).group(1)
    major=version.split('.')[0]; name=f'bureau-replicate-v{major}'
    payload=io.BytesIO()
    with zipfile.ZipFile(payload,'w',zipfile.ZIP_DEFLATED) as z:
        for path in ('bureau.py','react_engine.py','showcase.py'): z.write(ROOT/path,path)
    data=payload.getvalue(); digest=hashlib.sha256(data).hexdigest()
    installer=out/f'install-bureau-v{major}.sh'
    installer.write_text(INSTALL_HEADER+textwrap.fill(base64.b64encode(data).decode(),76)+'\n'+INSTALL_FOOTER.replace('__CHECKSUM__',digest)); installer.chmod(0o755)
    archive=out/f'{name}-arch.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        paths=[ROOT/'bureau.py',ROOT/'react_engine.py',ROOT/'showcase.py',ROOT/'README.md',ROOT/'install.sh',ROOT/'install.ps1',*ROOT.glob('site/*.html'),*ROOT.glob('test_*.py'),*ROOT.glob('docs/*.md'),*ROOT.glob('scripts/*.py')]
        for f in ('LICENSE','CHANGELOG.md','RELEASE_NOTES.md','SECURITY.md','ROADMAP.md'):
            if (ROOT/f).is_file(): paths.append(ROOT/f)
        for f in sorted(set(paths)): z.write(f,f'{name}/{f.relative_to(ROOT)}')
        z.write(installer,f'{name}/{installer.name}')
    checksums=out/'SHA256SUMS'
    checksums.write_text(''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n' for f in (archive,installer)))
    print(archive); print(installer); print(checksums)


if __name__=='__main__': main()
