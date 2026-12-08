#!/usr/bin/env python3
"""Check the actual AERA checkout after applying this exact r09 overlay.

If newer upstream work or ID remapping required a manual merge, review the reported
differences against the full source ledgers rather than weakening these checks silently.
"""
from pathlib import Path
import argparse, csv, hashlib, json, sys
from collections import Counter

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--repository',type=Path,required=True)
args=p.parse_args();repo=args.repository.resolve();package=Path(__file__).resolve().parent
plan=json.loads((package/'Data/Overlay_Change_Plan.json').read_text())
errors=[]
for change in plan['changes']:
    f=repo/change['path']
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=change['new_sha256']:
        errors.append('Prepared target differs: '+change['path'])
try:
    master=list(csv.DictReader((repo/'L1/SHAPINGS/SHAPINGS_MASTER.csv').open(newline='')))
    before=list(csv.DictReader((package/'Source_Snapshots/AERA/L1/SHAPINGS/SHAPINGS_MASTER.csv').open(newline='')))
    ids={r['id'] for r in master}
    if master[:371]!=before:errors.append('Baseline rows changed')
    if len(master)!=421 or dict(Counter(r['kind'] for r in master))!={'Individual':311,'Summon':106,'Prime':4}:errors.append('Master totals differ')
    named=json.loads((repo/'L1/SHAPINGS/COMPLETENESS/data/Named_Source_Reconciliation.json').read_text())
    bio=json.loads((repo/'L1/SHAPINGS/COMPLETENESS/data/Biological_Capability_Crosswalk.json').read_text())
    if len(named)!=134 or len(bio)!=97:errors.append('Source universe incomplete')
    for row in named+bio:
        if not set(row['target_master_ids'])<=ids:errors.append('Unresolved target: '+row['source_id'])
    if sum(bool(r['target_master_ids']) for r in bio)!=94:errors.append('Approved biological coverage differs')
except Exception as e:errors.append(type(e).__name__+': '+str(e))
result={'result':'PASS' if not errors else 'FAIL','files_checked':len(plan['changes']),
        'master_count':len(master) if 'master' in locals() else None,
        'named_records':len(named) if 'named' in locals() else None,
        'organism_profiles':len(bio) if 'bio' in locals() else None,
        'errors':errors,'remote_commit_verified':False}
print(json.dumps(result,indent=2));sys.exit(1 if errors else 0)
