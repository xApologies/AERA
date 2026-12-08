#!/usr/bin/env python3
"""Validate the r08 handoff payload. Does not mutate or validate a Git repository."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent).resolve()
COLORS = ['Red', 'Orange', 'Yellow', 'Green', 'Blue', 'Violet']
FAMILIES = ['Botanical', 'Collective', 'Precipitation', 'Pyric', 'Nebular', 'Fluidic', 'Optical', 'Constructive', 'Relational', 'Biological', 'Morphic', 'Interference']
checks = []


def check(condition, name):
    checks.append({'check': name, 'passed': bool(condition)})


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def rows(path):
    with (ROOT / path).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    manifest = load('MANIFEST.json')
    listed = {r['path'] for r in manifest['files']}
    excluded = set(manifest['excluded_generated_files'])
    actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and p.relative_to(ROOT).as_posix() not in excluded}
    check(listed == actual, 'Manifest covers all payload files exactly once')
    check(len(listed) == len(manifest['files']), 'Manifest paths are unique')
    for r in manifest['files']:
        path = ROOT / r['path']
        check(not Path(r['path']).is_absolute() and '..' not in Path(r['path']).parts and ROOT in path.resolve().parents, 'Safe manifest path: ' + r['path'])
        check(path.is_file() and path.stat().st_size == r['size_bytes'] and digest(path) == r['sha256'], 'Payload hash: ' + r['path'])

    baseline = load('Data/Baseline_r07_Member_Inventory.json')
    check(baseline['member_count'] == len(baseline['members']) == 43, 'All43 original r07 members retained')
    check(baseline['original_sha256'] == 'b67ead47da1a6ed05fa2dd8b9e506e0d62af4ba5169f96a1e3e57f145f4066be', 'Original r07 archive identity')
    for r in baseline['members']:
        path = ROOT / r['package_path']
        check(path.is_file() and path.stat().st_size == r['size_bytes'] and digest(path) == r['sha256'], 'Unmodified r07 source: ' + r['original_member'])
    check(len([p for p in (ROOT / 'Baseline_r07').rglob('*') if p.is_file()]) == 43, 'No extra files in original r07 baseline')

    inventory = load('Data/Repository_Source_Inventory.json')
    for r in inventory['snapshots']:
        data = (ROOT / r['package_path']).read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        check(blob == r['git_blob_sha'] and hashlib.sha256(data).hexdigest() == r['sha256'], 'Pinned repository snapshot: ' + r['path'])

    original = load('Baseline_r07/Data/Working_Register_r07.json')
    dispositions = load('Data/Source_Dispositions_r08.json')
    all_d = dispositions['records']
    check(len(original) == len(all_d) == 134, 'All134 source records reconciled')
    check({r['id'] for r in original} == {r['source_id'] for r in all_d}, 'Exact original source ID coverage')
    check(len({r['source_id'] for r in all_d}) == 134, 'Source disposition IDs unique')
    original_map = {r['id']: r for r in original}
    for r in all_d:
        old = original_map[r['source_id']]
        check(r['source_name'] == old['name'] and r['source_status'] == old['status'] and r['source_description'] == old['description'], 'Original source fields: ' + r['source_id'])

    ranked = load('Data/Ranked_Shapings_r08.json')
    basin_data = load('Data/Basin_Assignments_r08.json')
    rank_csv = rows('Data/Ranked_Shapings_r08.csv')
    new = rows('Data/Master_Catalogue_Additions_r08.csv')
    full = rows('Data/SHAPINGS_MASTER_preview.csv')
    old = rows('Source_Snapshots/AERA/L1/SHAPINGS/SHAPINGS_MASTER.csv')
    approved = [r for r in all_d if r['disposition'] == 'canonical_shaping']
    check(len(ranked) == len(new) == len(approved) == len(rank_csv) == 43, 'Exactly43 accepted additions in all export formats')
    check({r['source_id'] for r in ranked} == {r['source_id'] for r in approved} == set(basin_data), 'Approved sources equal ranked sources and assigned recipes')
    check(len({r['id'] for r in ranked}) == len({r['name'].casefold() for r in ranked}) == 43, 'New canonical IDs and names unique')
    check(len(old) == 328 and len(full) == 371, '328baseline plus43 equals371preview')
    check(full[:len(old)] == old and full[len(old):] == new, 'All existing parsed master fields preserved; additions match')
    old_bytes = (ROOT / 'Source_Snapshots/AERA/L1/SHAPINGS/SHAPINGS_MASTER.csv').read_bytes()
    check((ROOT / 'Data/SHAPINGS_MASTER_preview.csv').read_bytes().startswith(old_bytes), 'Original master bytes preserved as exact prefix')
    check(len({r['id'] for r in full}) == len(full), 'Expanded master IDs unique')
    check(Counter(r['kind'] for r in full) == {'Individual': 261, 'Summon': 106, 'Prime': 4}, 'Expected Individual/Summon/Prime totals')
    new_map = {r['id']: r for r in new}
    old_map = {r['id']: r for r in old}
    ranked_map = {r['source_id']: r for r in ranked}
    for r in ranked:
        n = new_map[r['id']]
        b = basin_data[r['source_id']]
        check(type(r['rank']) is int and 1 <= r['rank'] <= 5, 'Numeric rank1–5: ' + r['id'])
        check(r['architecture'] in FAMILIES and r['discipline'] == 'Resolution', 'Resolution architecture: ' + r['id'])
        check(2 <= r['basin_count'] <= 5 and len(r['basins']) == len(set(r['basins'])) == r['basin_count'], 'Distinct ordinary basin count: ' + r['id'])
        check(all(c in COLORS for c in r['basins']) and r['basins'] == sorted(r['basins'], key=COLORS.index), 'Valid ordered basin colors: ' + r['id'])
        check(r['basins'] == b['basins'] and r['basin_count'] == b['basin_count'] and r['basin_status'] == 'Proposed basins', 'Basin assignment preserved: ' + r['id'])
        check(n['name'] == r['name'] and n['rank'] == str(r['rank']) and n['architecture'] == r['architecture'] and n['basins'].split(';') == r['basins'] and n['basin_count'] == str(r['basin_count']) and n['status'] == r['basin_status'], 'Master/export consistency: ' + r['id'])
        check(bool(r['definition']) and bool(r['rank_rationale']) and bool(r['basin_rationale']), 'Definition and assignment rationale: ' + r['id'])
        for p in r['basin_precedent_records']:
            source = old_map[p['id']]
            check(p['name'] == source['name'] and p['rank'] == int(source['rank']) and p['basins'] == source['basins'].split(';') and p['status'] == source['status'], 'Exact precedent ' + p['id'] + ' for ' + r['id'])
    check(not any(re.fullmatch(r'(?:genesis\s+)?fire\s*ball', r['name'], flags=re.I) for r in full), 'No formal Fireball name in expanded master')
    for sid, rank in [('GR-001', 5), ('GR-031', 5), ('GR7-013', 5), ('RH-012', 5), ('GR-002A', 3), ('GR-002B', 3), ('INT-02', 5)]:
        check(ranked_map[sid]['rank'] == rank, 'Required rank: ' + sid)
    check(old_map['AERA-S-0010']['rank'] == '4' and ranked_map['INT-02']['basins'] == ['Orange', 'Yellow', 'Green', 'Blue'], 'Reflection5 relative to Shield4; OYGB retained')
    for mid, basins in [('AERA-S-0034', 'Red;Orange;Blue'), ('AERA-S-0010', 'Orange;Yellow;Green;Blue'), ('AERA-S-0013', 'Yellow;Green'), ('AERA-S-0188', 'Orange;Yellow;Blue;Violet')]:
        check(old_map[mid]['basins'] == basins, 'Protected current recipe: ' + mid)

    arch = load('Data/Resolution_Architecture_Progressions_r08.json')
    arch_csv = rows('Data/Resolution_Architecture_Progressions_r08.csv')
    arch_md = (ROOT / 'RESOLUTION_ARCHITECTURES_AND_RANKS.md').read_text()
    check([a['architecture'] for a in arch] == FAMILIES, 'All12 accepted architectures in order')
    check(sum(len(a['ranks']) for a in arch) == len(arch_csv) == 60, 'All60 progression descriptions')
    for i, a in enumerate(arch, 1):
        check([r['rank'] for r in a['ranks']] == [1, 2, 3, 4, 5], 'Ranks1–5 for ' + a['architecture'])
        section = re.search(r'### 3\.' + str(i) + r' ' + re.escape(a['architecture']) + r'\n(.*?)(?=\n### |\n## |\Z)', arch_md, re.S)
        check(section is not None, 'Architecture documented: ' + a['architecture'])
        if section:
            for r in a['ranks']:
                check(f"| {r['rank']} | {r['description']} |" in section.group(1), 'Progression document/data match: ' + a['architecture'] + str(r['rank']))
    check({r['architecture'] for r in ranked} == set(FAMILIES), 'All12 families have accepted entries')

    by_source = {r['source_id']: r for r in all_d}
    for sid, target in [('GR7-014', 'GR-031'), ('GR-080', 'GR7-007'), ('GR7-017', 'GR7-007'), ('GR7-016', 'GR-081'), ('GR-038', 'INT-02')]:
        check(by_source[sid]['disposition'] == 'alias' and by_source[sid]['resolved_target_master_id'] == ranked_map[target]['id'], 'Alias/application crosswalk: ' + sid)
    check(by_source['GR-085']['master_id'] is None and by_source['GR-085']['resolved_target_master_id'] is None and by_source['GR-085']['disposition'] == 'rejected', 'GR085 retired with no formal alias target')
    check(all(by_source[f'MOD-{i:02d}']['master_id'] is None for i in range(1, 5)), 'Modifiers excluded from independent master count')
    check(all(by_source[f'RH-{i:03d}']['disposition'] == 'candidate' for i in range(13, 19)), 'Six unreviewed healing extensions remain candidates')
    check(by_source['GR-029']['disposition'] == 'non_shaping_system', 'Halo remains separate conduit')
    check(by_source['GR-023']['disposition'] == 'candidate', 'Genesis Mirror not silently merged or promoted')
    check(any(x['source_name'] == 'Genesis Swarm' for x in ranked_map['GR-024']['source_aliases_or_applications']), 'Motes retains former Genesis Swarm name')
    check(not ranked_map['INT-05']['definition'].startswith('Investigate'), 'Accepted Rupture function stated directly')

    protected = load('Data/Protected_Basin_Reference_Strings.json')
    check([r['display_string'] for r in protected] == ['0.142857', '0.2857', '0.42857', '0.57', '0.7', '0.857'], 'Exact protected basin display strings')
    check(all(isinstance(r['display_string'], str) for r in protected), 'Reference values remain strings')

    for p in ROOT.glob('*.md'):
        text = p.read_text(encoding='utf-8')
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', text):
            if '://' in target or target.startswith('#'):
                continue
            path = target.split('#')[0]
            check((p.parent / path).exists(), 'Current-document link: ' + p.name + ' -> ' + target)

    counts = load('Data/CATALOGUE_COUNTS_r08.json')
    check(counts['source_dispositions'] == dict(Counter(r['disposition'] for r in all_d)), 'Disposition count ledger agrees')
    check(counts['master_preview']['total'] == len(full), 'Master count ledger agrees')
    check(counts['new_shapings_by_rank'] == {str(k): v for k, v in Counter(r['rank'] for r in ranked).items()}, 'Rank count ledger agrees')
    check(counts['new_shapings_by_basin_count'] == {str(k): v for k, v in Counter(r['basin_count'] for r in ranked).items()}, 'Basin count ledger agrees')


try:
    main()
except Exception as exc:
    checks.append({'check': 'Validation execution', 'passed': False, 'error': f'{type(exc).__name__}: {exc}'})
failures = [r for r in checks if not r['passed']]
report = {
    'package': 'AERA_Black_Realm_Compendium_r08',
    'scope': 'Local artifact integrity and catalogue specification; not remote repository integration',
    'passed': not failures, 'checks_run': len(checks), 'failed_checks': failures,
    'manifest_exclusions': ['MANIFEST.json', 'VALIDATION.json'],
    'notes': 'Manifest self-reference and this generated validation report are excluded from payload hashing. All other files are hashed.',
}
(ROOT / 'VALIDATION.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
sys.exit(1 if failures else 0)
