"""Heuristic public source check (not a secret scan of Git history or legal audit)."""
import argparse
import re
from pathlib import Path
from urllib.parse import unquote
import subprocess

ROOT = Path(__file__).resolve().parents[1]
VERSION = '2.0.0-rc10-dev1'
SKIP = {'.git', '.venv', 'venv', '__pycache__', '.pytest_cache', 'build', 'dist', '.mypy_cache', '.ruff_cache'}
ALLOWED = {'.py', '.md', '.txt', '.json', '.png', '.svg', '.ico', '.sh', '.ps1', '.iss', '.yml', '.yaml'}
# Construct some signatures in pieces to avoid matching the checker itself.
SECRETS = [re.compile(p) for p in (r'gh[pousr]_[A-Za-z0-9]{30,}', r'github_pat_[A-Za-z0-9_]{40,}', r'AKIA[A-Z0-9]{16}', r'sk-(?:proj-)?[A-Za-z0-9_-]{24,}', r'AIza[A-Za-z0-9_-]{35}', r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')]
PRIVATE = [re.compile(p) for p in (r'/(?:home|Users)/[\w.-]+/',r'[A-Za-z]:\\Users\\[\w.-]+\\', r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',r'/tmp/tmp[a-zA-Z0-9_]{5,}/')]
REQUIRED = ('README.md','LICENSE','THIRD_PARTY_NOTICES.md','CONTRIBUTING.md','CODE_OF_CONDUCT.md','SECURITY.md','PUBLIC_RELEASE.md','DISTRIBUTION.md','RELEASE_NOTES.md','wire_gp.py','requirements.txt','images/102_rc9_wireframe.png','images/103_rc9_solid.png','images/104_rc9_cockpit.png')

def audit(root):
    errors=[]; count=0
    for name in REQUIRED:
        if not (root/name).is_file(): errors.append(f'missing: {name}')
    for path in sorted(root.rglob('*')):
        rel=path.relative_to(root); name=rel.as_posix()
        if any(part in SKIP for part in rel.parts): continue
        if path.is_symlink(): errors.append(f'symlink: {name}'); continue
        if not path.is_file(): continue
        count+=1
        if path.name not in ('LICENSE','.gitignore') and path.suffix.lower() not in ALLOWED:
            errors.append(f'unexpected file type: {name}'); continue
        if path.name.startswith(('.env','.wire_gp_profile')) or any(part in ('replays','screenshots','.wire_gp_exports') for part in rel.parts) or path.name.endswith('-local.json') or path.name=='pit-validation.json':
            errors.append(f'local data: {name}')
        if path.suffix.lower() in ('.png','.ico'): continue
        text=path.read_text(encoding='utf-8')
        if name!='tools/public_release_audit.py':
            for pattern in SECRETS+PRIVATE:
                if pattern.search(text): errors.append(f'possible sensitive text: {name} (pattern {pattern.pattern})')
        if path.suffix=='.md':
            for target in re.findall(r'\]\(([^)\n]+)\)',text):
                target=target.split('#',1)[0].strip().strip('<>')
                if not target or ':' in target or target.startswith('/') or not re.search(r'\.(?:md|png|svg|py|txt|json|ico|sh|ps1|iss|yml)$',target,re.I) and target!='LICENSE': continue
                if not (path.parent/unquote(target)).is_file(): errors.append(f'broken local link: {name}: {target}')
    for path in (root/'.github/workflows').glob('*.yml'):
        text=path.read_text(); match=re.search(r'(?m)^on:\s*\n((?:[ \t]+[^\n]*\n)+)',text)
        if not match or match.group(1).strip()!='workflow_dispatch:': errors.append(f'non-manual trigger: {path.name}')
    for name in ('wire_gp.py','README.md','RELEASE_NOTES.md','REFERENCE_DATA.md','build.sh','build.ps1','.github/workflows/build.yml','packaging/wire_gp.iss','packaging/verify_windows.ps1'):
        if (root/name).exists() and VERSION not in (root/name).read_text(): errors.append(f'version mismatch: {name}')
    if (root/'LICENSE').exists() and 'Copyright (c) 2026 Tomo Popović\n' not in (root/'LICENSE').read_text(): errors.append('licence attribution mismatch')
    if (root/'.git').exists():
        r=subprocess.run(['git','-C',str(root),'ls-files','-z'],capture_output=True,check=True)
        for name in r.stdout.decode().split('\0'):
            if not name: continue
            if any(part in SKIP for part in Path(name).parts) or not (root/name).is_file(): errors.append(f'forbidden or missing tracked file: {name}')
    return count,errors

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--root',type=Path,default=ROOT); args=p.parse_args()
    count,errors=audit(args.root.resolve()); print(f'Public source screening: {count} files')
    for e in errors: print('FAIL:',e)
    print('PASS' if not errors else f'FAIL: {len(errors)} findings')
    print('Scope: current tree only; manual asset rights, remote metadata and Git history review still required.')
    return bool(errors)
if __name__=='__main__': raise SystemExit(main())
