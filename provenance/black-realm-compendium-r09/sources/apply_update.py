#!/usr/bin/env python3
"""Apply the reviewed r09 overlay to an unchanged compatible AERA checkout.

Default: check only. --apply writes files, without committing or pushing.
Every target is checked before any write. A changed target blocks the whole apply.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from urllib.parse import urlparse

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--repository', required=True, type=Path)
p.add_argument('--apply', action='store_true')
args = p.parse_args()
package = Path(__file__).resolve().parent
repository = args.repository.resolve()
plan = json.loads((package / 'Data/Overlay_Change_Plan.json').read_text())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

try:
    remote = subprocess.run(['git', '-C', str(repository), 'remote', 'get-url', 'origin'], check=True, text=True, capture_output=True).stdout.strip()
except (subprocess.CalledProcessError, FileNotFoundError) as e:
    sys.exit('Not an accessible Git checkout with an origin remote: ' + str(e))
normalized=remote.strip().lower()
if normalized.startswith('git@github.com:'):
    host='github.com'; remote_path=normalized.split(':',1)[1]
else:
    parsed=urlparse(normalized);host=parsed.hostname;remote_path=parsed.path.strip('/')
if remote_path.endswith('.git'):remote_path=remote_path[:-4]
if host not in {'github.com','git.chatgpt-team.site'} or remote_path!='xapologies/aera':
    sys.exit('Origin does not identify xApologies/AERA. Inspect the checkout; no files changed.')

conflicts = []
pending = []
already = []
for change in plan['changes']:
    rel = Path(change['path'])
    if rel.is_absolute() or '..' in rel.parts:
        sys.exit('Unsafe overlay path: ' + str(rel))
    target = repository / rel
    source = package / 'Repository_Overlay' / rel
    if repository not in target.resolve().parents or not source.is_file() or sha(source) != change['new_sha256']:
        sys.exit('Invalid overlay payload or destination: ' + str(rel))
    current = sha(target)
    if current == change['new_sha256']:
        already.append(str(rel))
    elif current == change['old_sha256']:
        if target.exists() and not target.is_file():
            conflicts.append(str(rel))
        else:
            pending.append((source, target, change))
    else:
        conflicts.append(str(rel))
if conflicts:
    print(json.dumps({'result': 'blocked_no_writes', 'changed_targets': conflicts, 'instruction': 'Reconcile these files against the current checkout using the addition register and completion ledger. Do not overwrite newer work.'}, indent=2))
    sys.exit(2)

if not args.apply:
    print(json.dumps({'result': 'compatible_check_only', 'files_to_write': len(pending), 'already_applied': len(already), 'instruction': 'Review the package and diff plan, then repeat with --apply.'}, indent=2))
    sys.exit(0)

if not pending:
    print(json.dumps({'result':'already_applied','files_written':0,'already_applied':len(already),'commit_or_push_performed':False},indent=2))
    sys.exit(0)

# All comparisons are complete before writing. Keep an exact local recovery copy.
backup = Path(tempfile.mkdtemp(prefix='aera-r09-before-'))
written = []
try:
    for source, target, change in pending:
        rel = Path(change['path'])
        if target.exists():
            prior = backup / rel
            prior.parent.mkdir(parents=True, exist_ok=True)
            prior.write_bytes(target.read_bytes())
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, tempname = tempfile.mkstemp(prefix='.aera-r09-', dir=target.parent)
        with os.fdopen(fd, 'wb') as f:
            f.write(source.read_bytes())
        os.replace(tempname, target)
        written.append(target)
        if sha(target) != change['new_sha256']:
            raise RuntimeError('Write verification failed: ' + str(rel))
except Exception:
    for target in reversed(written):
        prior = backup / target.relative_to(repository)
        if prior.exists():
            target.write_bytes(prior.read_bytes())
        else:
            target.unlink(missing_ok=True)
    raise
print(json.dumps({'result': 'applied', 'files_written': len(written), 'already_applied': len(already), 'recovery_copy': str(backup), 'commit_or_push_performed': False, 'next': 'Inspect git diff, run the integration checks, and follow the authorized repository delivery workflow.'}, indent=2))
