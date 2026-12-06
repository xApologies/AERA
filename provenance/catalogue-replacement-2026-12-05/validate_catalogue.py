#!/usr/bin/env python3
"""Validate the 2026-12-05 supplied/current AERA catalogue without rewriting it.

Run from any directory. Default validates the active master against the exact
preserved source. --use-source audits the supplied source before installation.
--archive ZIP additionally verifies CRC and each of the five preserved members.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COLORS = {'Red', 'Orange', 'Yellow', 'Green', 'Blue', 'Violet'}
ARCHITECTURES = {a: rank for rank, names in {
    1: 'Burst Plane', 2: 'Orb Ring Wave', 3: 'Arc Field Shard Dome',
    4: 'Shield Link Anchor', 5: 'Beam Projectile'}.items() for a in names.split()}
# The supplied curated repertoires, not all permutations of the architecture key.
REPERTOIRES = {e: set(names.split()) for e, names in {
    'Air': 'Beam Field Orb Projectile Ring Wave',
    'Water': 'Beam Burst Field Orb Projectile Ring Wave',
    'Fire': 'Beam Field Orb Projectile Ring Wave Shard',
    'Earth': '', 'Magma': 'Orb Projectile', 'Mercury': 'Orb Projectile Wave',
    'Tree': '', 'Mud': 'Field Orb Projectile Ring Wave',
    'Ice': 'Field Orb Projectile Ring Shard', 'Crystal': 'Orb Projectile Shard',
    'Sand': 'Beam Burst Field Orb Projectile Ring Wave',
    'Obsidian': 'Orb Projectile Shard',
    'Steam': 'Arc Beam Burst Field Orb Projectile Ring Wave',
    'Lightning': 'Arc Beam Burst Field Orb Projectile Ring Wave Shard'}.items()}
SCHEMA = 'id name discipline kind architecture rank basin_count basins inherent_abilities notes status'.split()
PROTECTED = {'Fire Orb': ('AERA-S-0034', 'Red;Orange;Blue'),
             'Genesis Shield': ('AERA-S-0010', 'Orange;Yellow;Green;Blue'),
             'Genesis Beam': ('AERA-S-0013', 'Yellow;Green'),
             'CSR Flight': ('AERA-S-0188', 'Orange;Yellow;Blue;Violet')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--use-source', action='store_true')
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--output', type=Path, default=HERE / 'INDEPENDENT_CATALOGUE_VALIDATION.json')
    args = parser.parse_args()
    source = HERE / 'sources/SHAPINGS_MASTER.csv'
    target = source if args.use_source else ROOT / 'L1/SHAPINGS/SHAPINGS_MASTER.csv'
    failures = []
    checks = 0
    def check(condition, message):
        nonlocal checks
        checks += 1
        if not condition:
            failures.append(message)
    raw = target.read_bytes()
    supplied = source.read_bytes()
    check(raw == supplied, 'Active/source catalogue bytes differ')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    rows = list(reader)
    check(reader.fieldnames == SCHEMA, 'CSV schema differs from supplied eleven fields')
    check(len(rows) == 328, 'Expected 328 concrete rows')
    check(len({r['id'] for r in rows}) == len(rows), 'Duplicate IDs')
    check(len({r['name'].casefold() for r in rows}) == len(rows), 'Duplicate names')
    check({r['id'] for r in rows} == {f'AERA-S-{i:04d}' for i in range(1,329)}, 'Local ID set differs')
    check(Counter(r['kind'] for r in rows) == {'Individual': 218, 'Summon': 106, 'Prime': 4}, 'Kind counts differ')
    by_name = {r['name']: r for r in rows}
    valid_statuses = {'Proposed basins', 'Locked', 'Provisional inclusion', 'Proposed curated variant', 'Locked rank and basins'}
    for r in rows:
        name = r['name']
        check(set(r) == set(SCHEMA) and all(v is not None for v in r.values()), name + ': malformed CSV row')
        try:
            rank, count = int(r['rank']), int(r['basin_count'])
        except (TypeError, ValueError):
            check(False, name + ': invalid numeric rank/count')
            continue
        basins = r['basins'].split(';')
        check(rank in range(1, 6), name + ': rank outside 1–5')
        check(len(basins) == len(set(basins)) == count, name + ': duplicate/count mismatch')
        check(set(basins) <= COLORS, name + ': nonchromatic basin')
        check((set(basins) == COLORS and rank == 5) if r['kind'] == 'Prime' else 2 <= count <= 5, name + ': standard basin/rank rule')
        check(r['status'] in valid_statuses, name + ': missing/unrecognized authority status')
        if r['architecture']:
            check(ARCHITECTURES.get(r['architecture']) == rank, name + ': architecture rank')
        check(not any(s in name for s in ['Kaira', 'illi', 'Regeneration', 'Rebirth', 'Structural Augmentation', 'Gravity Anchor', 'Inertial Manipulation']), name + ': removed/out-of-scope entry')
    for name, (ident, basins) in PROTECTED.items():
        r = by_name.get(name, {})
        check(r.get('id') == ident and r.get('basins') == basins and r.get('status') == 'Locked', name + ': protected standard changed')
    genesis = [r for r in rows if r['discipline'] == 'Genesis Expression']
    check({r['architecture'] for r in genesis if r['architecture']} == set(ARCHITECTURES), 'Genesis must retain all fourteen architectures')
    check(len(genesis) == 15 and 'Genesis Flight' in by_name, 'Genesis fourteen architectures plus Flight')
    flights = {r['name'] for r in rows if r['name'].endswith(' Flight')}
    check(flights == {'CSR Flight','Gravity Flight','Air Flight','Genesis Flight'}, 'Four flight forms')
    check(by_name.get('Spatial Lock', {}).get('status') == 'Provisional inclusion', 'Spatial Lock must remain provisional')
    for e, repertoire in REPERTOIRES.items():
        check(e + ' Manipulation' in by_name, e + ': direct manipulation missing')
        individual = {r['architecture'] for r in rows if r['kind'] == 'Individual' and r['name'].startswith(e + ' ') and r['architecture']}
        check(individual == repertoire, e + ': individual architecture repertoire differs')
        summons = [r for r in rows if r['name'].startswith('Summon ' + e + ' Primordial — ')]
        check(sum(r['rank'] == '1' for r in summons) == 1, e + ': exactly one melee base required')
        second = [r for r in summons if r['rank'] == '2']
        check(len(second) == len(repertoire), e + ': Rank 2 variant count')
        check({r['inherent_abilities'].split(';')[-1] for r in second} == repertoire, e + ': Rank 2 variants must cover each compatible ability')
        for r in summons:
            abilities = r['inherent_abilities'].split(';')
            extras = set(abilities) - {'Melee'}
            rank = int(r['rank'])
            check(len(abilities) == len(set(abilities)) and 'Melee' in abilities, r['name'] + ': melee or duplicate abilities')
            check(extras <= repertoire, r['name'] + ': ability outside repertoire')
            check(len(extras) == {1: 0, 2: 1, 3: 2}.get(rank, len(extras)), r['name'] + ': rank ability count')
            check(len(extras) <= {4: 4, 5: 5}.get(rank, 99), r['name'] + ': rank ability maximum')
            if rank == 2:
                ability = next(iter(extras)) if len(extras) == 1 else ''
                individual_row = by_name.get(e + ' ' + ability, {})
                check(r['basins'] == individual_row.get('basins'), r['name'] + ': provisional Rank 2 ability-basin set differs')
                check(r['status'] == 'Proposed basins', r['name'] + ': new Rank 2 basins wrongly promoted')
    ordinary = [r for r in rows if r['kind'] == 'Summon']
    identities = {re.match(r'Summon (.+?) Primordial — ', r['name']).group(1) for r in ordinary if re.match(r'Summon (.+?) Primordial — ', r['name'])}
    check(identities == set(REPERTOIRES), 'Exactly fourteen ordinary elemental identities')
    for e in ['Earth', 'Tree']:
        check(sum(r['name'].startswith('Summon ' + e + ' Primordial') for r in rows) == 1, e + ': melee only')
    for e, abilities in [('Crystal', {'Orb','Projectile','Shard'}),('Sand', {'Beam','Burst','Field','Projectile','Ring'})]:
        rs = [r for r in ordinary if r['name'].startswith('Summon '+e+' Primordial') and r['rank']=='5']
        check(len(rs) == 1 and set(rs[0]['inherent_abilities'].split(';')) - {'Melee'} == abilities, e + ': selected Rank 5 repertoire')
    primes = [r for r in rows if r['kind'] == 'Prime']
    check({r['name'] for r in primes} == {'Summon Genesis Prime','Summon Coherence Prime','Summon Decoherence Prime','Summon Resonance Prime'}, 'Four permitted Prime identities')
    check(set(by_name['Summon Genesis Prime']['inherent_abilities'].split(';')) == set(ARCHITECTURES) - {'Link'}, 'Genesis Prime thirteen architectures, no Link')
    for e in ['Coherence','Decoherence']:
        check('proposed repertoire' in by_name['Summon '+e+' Prime']['inherent_abilities'], e + ' Prime repertoire must remain proposed')
    chirality = [r for r in rows if r['discipline']=='Chirality']
    check(len(chirality) == 11 and {r['architecture'] for r in chirality} == set(ARCHITECTURES)-{'Arc','Link','Anchor'}, 'Eleven permitted Chirality architectures')
    for r in chirality:
        check('no Binding or Card manufacture' in r['notes'], r['name'] + ': standalone manufacture prohibition')
    check(by_name['Resonance']['rank']=='5' and 'Genesis Expression + Coherence + Chirality' in by_name['Resonance']['notes'], 'Composite Resonance selected scope')
    metals = [r for r in rows if re.fullmatch(r'[A-Z][a-z]? Metal Manipulation', r['name'])]
    check(len(metals) == 87, 'Concrete proposed metal enumeration count')
    for r in metals:
        check(r['rank']=='1' and r['basins']=='Orange;Green' and r['status']=='Proposed basins', r['name']+': proposed specific metal default')
    check(by_name['General Metal Manipulation']['rank']=='3' and by_name['Universal Metal Manipulation']['rank']=='5' and by_name['Universal Metal Manipulation']['basin_count']=='5', 'Metal scope/rank hierarchy')
    check(not any(r['discipline'] in {'Resolution','Genesis Field Topology'} for r in rows), 'Protected Resolution/direct topology must not become catalogue rows')
    archive_result = None
    if args.archive:
        with zipfile.ZipFile(args.archive) as archive:
            check(archive.testzip() is None, 'Archive CRC failure')
            for member in archive.infolist():
                if member.is_dir(): continue
                path = HERE / 'sources' / member.filename
                check(path.is_file() and path.read_bytes()==archive.read(member), 'Preserved source mismatch: '+member.filename)
            archive_result = {'sha256':hashlib.sha256(args.archive.read_bytes()).hexdigest(),'members':len(archive.infolist())}
    result = {
        'status': 'PASS' if not failures else 'FAIL', 'checks':checks, 'failures':failures,
        'mode':'supplied source' if args.use_source else 'active catalogue',
        'source_sha256': hashlib.sha256(supplied).hexdigest(), 'catalogue_sha256':hashlib.sha256(raw).hexdigest(),
        'rows':len(rows), 'kinds':dict(Counter(r['kind'] for r in rows)),
        'statuses':dict(Counter(r['status'] for r in rows)),
        'disciplines':dict(Counter(r['discipline'] for r in rows)),
        'architectures':ARCHITECTURES, 'elemental_repertoires':{e:sorted(a) for e,a in REPERTOIRES.items()},
        'ordinary_rank_2_variants':sum(r['kind']=='Summon' and r['rank']=='2' for r in rows),
        'proposed_individual_metals':len(metals), 'archive':archive_result,
        'limits':['Proposed basins are working defaults, not author-locked history.',
                  'CSV validation does not settle material compatibility, prices, supply/sustain or OPEN legal questions.',
                  'Historical crosswalk and active-document semantic reconciliation require their separate audit.']}
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['status','checks','failures','mode','rows','kinds','ordinary_rank_2_variants','source_sha256']},ensure_ascii=False,indent=2))
    return 0 if not failures else 1

if __name__ == '__main__':
    sys.exit(main())
