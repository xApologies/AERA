#!/usr/bin/env python3
"""Verify the r09 payload against the complete pinned source universe.

Usage: python validate_package.py [package-root] [--write-report]
This checks source coverage as well as hashes; archive preservation alone is insufficient.
"""
from __future__ import annotations
import argparse, csv, hashlib, io, json, re, sys, posixpath
from collections import Counter
from pathlib import Path

def load(p): return json.loads(p.read_text())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read_rows(p): return list(csv.DictReader(p.open(newline='',encoding='utf-8')))
def gitblob(p):
    data=p.read_bytes();return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def validate(root:Path):
    root=root.resolve(); checks=[]; errors=[]
    def check(name,condition,detail=None):
        checks.append({'check':name,'passed':bool(condition),**({'detail':detail} if detail is not None else {})})
        if not condition:errors.append(name)
    master='L1/SHAPINGS/SHAPINGS_MASTER.csv'; res='L1/SHAPINGS/RESOLUTION/'; bio='L2/BIOLOGY/BLACK_REALM/'; research='L1/SHAPINGS/RESEARCH/'; comp='L1/SHAPINGS/COMPLETENESS/'
    base=root/'Source_Snapshots/AERA'; ov=root/'Repository_Overlay'
    counts=load(root/'Data/CATALOGUE_COUNTS_r09.json')
    before=read_rows(base/master);after=read_rows(ov/master)
    additions=read_rows(root/'Data/Master_Catalogue_Additions_r09.csv')
    new=load(root/'Data/New_Operations_r09.json')
    new_by_id={r['id']:r for r in new};new_by_key={r['key']:r for r in new}
    by_id={r['id']:r for r in after};before_by_id={r['id']:r for r in before}
    check('Pinned baseline: 371 rows',len(before)==371)
    check('Preserve all baseline master bytes as exact prefix',(ov/master).read_bytes().startswith((base/master).read_bytes()))
    check('Preserve all 371 baseline rows and metadata',after[:371]==before)
    check('Exactly 50 additive master rows',len(new)==50 and after[371:]==additions and len(after)==421)
    check('Full master preview equals repository overlay',(ov/master).read_bytes()==(root/'Data/SHAPINGS_MASTER_preview.csv').read_bytes())
    check('Unique IDs and canonical names',len(by_id)==len(after)==len({r['name'].casefold() for r in after}))
    check('New IDs are contiguous and exclusively appended',[r['id'] for r in new]==[f'AERA-S-{n:04d}' for n in range(372,422)])
    check('Master remains the original 11-column schema',list(after[0])==list(before[0]) and len(before[0])==11)
    check('Exact master count and kinds',counts['master_rows_after']==len(after) and dict(Counter(r['kind'] for r in after))==counts['master_kinds_after']=={'Individual':311,'Summon':106,'Prime':4})
    check('Master hashes match computed records',digest(ov/master)==counts['expected_master_sha256_after'] and digest(base/master)==counts['baseline_master_sha256'])
    check('Master disciplines match count report',dict(Counter(r['discipline'] for r in after))==counts['master_disciplines_after'])
    colors=['Red','Orange','Yellow','Green','Blue','Violet']
    for op in new:
        oid=op['id'];row=by_id[oid]
        check(oid+' rank and basin structure',isinstance(op['rank'],int) and 1<=op['rank']<=5 and 2<=len(op['basins'])<=5 and op['basin_count']==len(op['basins']) and op['basins']==[c for c in colors if c in op['basins']])
        check(oid+' master/specification agreement',row['name']==op['name'] and row['discipline']==op['discipline'] and row['architecture']==op['architecture'] and int(row['rank'])==op['rank'] and int(row['basin_count'])==len(op['basins']) and row['basins'].split(';')==op['basins'] and row['inherent_abilities']==op['definition'])
        check(oid+' explicit authority and rationale',all(op.get(k) for k in ['definition','function_status','function_authority','rank_authority','rank_rationale','basin_assignment_authority','basin_rationale','source_ids']) and op['basin_status']=='Proposed basins')
        for precedent in op['basin_precedent_records']:
            old=before_by_id[precedent['id']]
            check(oid+' exact precedent '+precedent['id'],precedent['name']==old['name'] and precedent['rank']==int(old['rank']) and precedent['basins']==old['basins'].split(';') and precedent['status']==old['status'])
    river=new_by_key['genesis_river']
    check('River keeps Blue Genesis Expression Field rank 3 OGBV',river['discipline']=='Genesis Expression' and river['architecture']=='Field' and river['rank']==3 and river['basins']==['Orange','Green','Blue','Violet'])
    check('No formal Fireball name',all(not re.search(r'fire\s*ball',r['name'],re.I) for r in after))

    # Fixed earlier definitions and architectural ranks.
    old_ranked=load(base/(res+'data/Ranked_Shapings.json'))
    ranked=load(ov/(res+'data/Ranked_Shapings.json'))
    check('All 43 r08 structured definitions unchanged',ranked[:43]==old_ranked and len(old_ranked)==43)
    check('Resolution index has exactly the 92 master identities',len(ranked)==92 and {r['id'] for r in ranked}=={r['id'] for r in after if r['discipline']=='Resolution'})
    old_basin=load(base/(res+'data/Basin_Assignments.json'));new_basin=load(ov/(res+'data/Basin_Assignments.json'))
    check('All r08 basin assignment records unchanged',all(new_basin[k]==v for k,v in old_basin.items()))
    check('Every Resolution operation has basin assignment',len(new_basin)==92 and {r['source_id'] for r in ranked}==set(new_basin))
    archfile=res+'data/Resolution_Architecture_Progressions.json'
    arch=load(base/archfile)
    check('Twelve adopted architectures and 60 numerical rank steps',len(arch)==12 and all([r['rank'] for r in a['ranks']]==[1,2,3,4,5] for a in arch))
    check('Architecture progressions not altered by overlay',not (ov/archfile).exists() or (ov/archfile).read_bytes()==(base/archfile).read_bytes())
    accepted_arch={a['architecture'] for a in arch}
    check('New Resolution operations use accepted architecture families',all(r['architecture'] in accepted_arch for r in new if r['discipline']=='Resolution'))
    fixed={'AERA-S-0329':5,'AERA-S-0330':3,'AERA-S-0331':3,'AERA-S-0335':5,'AERA-S-0359':5,'AERA-S-0371':5,'AERA-S-0011':4,'AERA-S-0345':5}
    # The ordinary Shield ID is looked up by its retained canonical name.
    fixed.pop('AERA-S-0011')
    shield=next(r for r in after if r['name']=='Genesis Shield')
    check('Author-selected ranks retained',all(int(by_id[i]['rank'])==r for i,r in fixed.items()) and int(shield['rank'])==4)

    # FULL original 134-record source universe, not just selected/new records.
    old_register=load(base/(research+'WORKING_REGISTER_R07.json'))['records']
    current_register=load(ov/(research+'WORKING_REGISTER_R07.json'))['records']
    named=load(root/'Data/Named_Source_Reconciliation_r09.json')
    nr={r['id']:r for r in current_register};named_by_id={r['source_id']:r for r in named}
    check('All 134 named source IDs retained exactly',len(named)==len(current_register)==134 and set(nr)==set(named_by_id)=={r['id'] for r in old_register})
    protected=['id','name','description','status','r06_record','r07_integration_history','r08_disposition_record']
    check('Original named text and historical decisions unchanged',all(all(nr[r['id']].get(k)==r.get(k) for k in protected) for r in old_register))
    check('Every named disposition agrees with current register',all(nr[r['source_id']]['disposition']==r['disposition'] and nr[r['source_id']]['catalogue_targets']==r['target_master_ids'] for r in named))
    check('All 70 canonical sources use the established reading visibility',all(r['reading_visibility']=='canonical_shaping' for r in current_register if r['disposition']=='canonical_shaping'))
    check('Named disposition totals reconcile',dict(Counter(r['disposition'] for r in named))==counts['named_source_dispositions'] and sum(counts['named_source_dispositions'].values())==134)
    allowed_def={'GR7-018','GR7-020','RH-013','RH-014','RH-015','RH-016','RH-017','RH-018'}
    check('Only eight explicit named deferrals remain',{r['source_id'] for r in named if r['disposition']=='explicitly_deferred'}==allowed_def)
    check('No approved source hidden behind a generic candidate disposition',all(r['disposition'] not in {'candidate','conventional_review','unreviewed','unmapped'} for r in named))
    for r in named:
        check(r['source_id']+' current disposition and reason',bool(r['reason']) and bool(r['authority']) and all(i in by_id for i in r['target_master_ids']))
        if r['disposition'] in {'canonical_shaping','application'}:
            check(r['source_id']+' has catalogue destination',bool(r['target_master_ids']))
        if r['disposition'] in {'rejected','explicitly_deferred'}:
            check(r['source_id']+' exclusion not silently promoted',not r['target_master_ids'])
    check('Fireball remains rejected historical record',named_by_id['GR-085']['disposition']=='rejected' and not named_by_id['GR-085']['target_master_ids'])
    aliases=read_rows(ov/(research+'NAME_ALIASES_AND_APPLICATIONS.csv'))
    check('No formal Fireball alias',all(not re.search(r'fire\s*ball',r['source_name'],re.I) for r in aliases))
    check('Composite Tapestry preserves surface and evolution',set(named_by_id['GR-039']['target_master_ids'])=={'AERA-S-0002','AERA-S-0336'})
    check('Nested spheres preserve evolution and multiplicity',set(named_by_id['GR-052']['target_master_ids'])=={'AERA-S-0003','AERA-S-0336'} and named_by_id['GR-052']['modifier_source_ids']==['GR-064'])
    check('Composite applications have component recipes, not a misleading singular rank',all(nr[s]['rank'] is None and nr[s]['basin_count'] is None and not nr[s]['basins'] and len(nr[s]['component_configurations'])==2 for s in ['GR-006','GR-039','GR-052']))
    check('Veil preserves boundary plus flow',set(named_by_id['GR-006']['target_master_ids'])=={'AERA-S-0002',river['id']})
    check('Knot does not assume ambient spatial manipulation',named_by_id['GR-054']['target_master_ids']==['AERA-S-0336'])

    # FULL 97 approved profiles, with every original content field preserved.
    raw_path=root/'Baseline_r08/Baseline_r07/Baseline_r06/Baseline_r05/Data/Organism_Entries_r05.json'
    raw=load(raw_path);current=load(ov/(bio+'data/ORGANISM_REGISTER.json'))
    cross=load(root/'Data/Biological_Capability_Crosswalk_r09.json')
    raw_by_id={r['id']:r for r in raw};bio_by_id={r['id']:r for r in current};cross_by_id={r['source_id']:r for r in cross}
    check('Exactly 97 approved organism profiles retained',len(raw)==len(current)==len(cross)==97 and set(raw_by_id)==set(bio_by_id)==set(cross_by_id))
    check('All original organism fields byte-equivalent as strings/data',all(all(bio_by_id[r['id']].get(k)==v for k,v in r.items()) for r in raw))
    check('All 97 source approvals preserved',all(r['approved'] and 'Author approved capability' in r['source_review_decision'] for r in cross))
    check('All approved behaviors copied exactly',all(r['source_behavior']==raw_by_id[r['source_id']]['behavior'] for r in cross))
    check('Exactly 48 flora and 49 fauna',sum(r['source_id'].startswith('FL-') for r in cross)==48 and sum(r['source_id'].startswith('FA-') for r in cross)==49)
    check('94 profiles mapped and only 3 ordinary processes',sum(bool(r['target_master_ids']) for r in cross)==94 and {r['source_id'] for r in cross if not r['target_master_ids']}=={'FA-041','FA-047','FA-048'})
    check('All biological dispositions counted',dict(Counter(r['decision'] for r in cross))==counts['organism_dispositions'])
    referenced_new=set()
    for r in named:
        referenced_new.update(i for i in r['target_master_ids'] if i in new_by_id)
    for r in cross:
        sid=r['source_id']; targets=r['target_master_ids']
        check(sid+' complete current mapping',bool(r['mapping_reason']) and all(i in by_id for i in targets) and targets==[d['id'] for d in bio_by_id[sid]['r09_catalogue_links']])
        if not targets:check(sid+' ordinary-process reason',r['decision']=='biological_process' and sid in {'FA-041','FA-047','FA-048'})
        for key in r['new_operation_keys']:
            op=new_by_key[key]
            check(sid+' reverse source link '+key,sid in op['source_ids'] and op['id'] in targets)
        referenced_new.update(i for i in targets if i in new_by_id)
    check('Every new operation has source coverage',referenced_new==set(new_by_id))
    valid_sources=set(named_by_id)|set(raw_by_id)
    check('Every operation source ID exists',all(set(r['source_ids'])<=valid_sources for r in new))
    check('Cultivation preserved separately from erupting Gardens','collector_cultivation' in cross_by_id['FL-002']['new_operation_keys'] and 'genesis_transfer' in cross_by_id['FL-002']['new_operation_keys'])
    check('Returned pulse and signature decoy are explicit functions','genesis_pulse_sensing' in cross_by_id['FA-016']['new_operation_keys'] and 'genesis_signature_decoy' in cross_by_id['FA-031']['new_operation_keys'])
    check('Detached nectar reserve has its own material function','energy_parcel' in cross_by_id['FL-047']['new_operation_keys'])
    check('Routing and physical healing remain distinct','genesis_routing' in cross_by_id['FL-027']['new_operation_keys'] and 'AERA-S-0361' not in cross_by_id['FL-027']['target_master_ids'] and 'MOD-02' in cross_by_id['FL-027'].get('modifier_source_ids',[]))
    check('Thorn geometry does not imply hard-light strength',cross_by_id['FL-037']['target_master_ids']==['AERA-S-0008'])
    check('Cleaning leaf retains its collection function','genesis_collection' in cross_by_id['FL-042']['new_operation_keys'])
    check('Removed biological profiles stay absent',not ({'FL-009','FL-038','FA-004','FA-013'}&set(raw_by_id)))

    # Current and portable structured owners are the same data.
    for package_name,repo_name in [('New_Operations_r09.json','New_Operations.json'),('Named_Source_Reconciliation_r09.json','Named_Source_Reconciliation.json'),('Biological_Capability_Crosswalk_r09.json','Biological_Capability_Crosswalk.json'),('CATALOGUE_COUNTS_r09.json','Catalogue_Counts.json')]:
        check('Portable/repository agreement '+package_name,(root/'Data'/package_name).read_bytes()==(ov/(comp+'data/'+repo_name)).read_bytes())
    check('130 provisional item records retained in source',len(load(base/'L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json'))==130)
    check('Item data not automatically promoted or rewritten',not (ov/'L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json').exists())
    protected_numbers=['0.142857','0.2857','0.42857','0.57','0.7','0.857']
    check('Reference decimals preserved',all(s in (base/'L0/CHROMATIC_EXISTENCE.md').read_text() for s in protected_numbers))
    check('L0 mathematical reference not changed',not (ov/'L0/CHROMATIC_EXISTENCE.md').exists())

    # Full previous release and exact Git-verified current snapshots.
    prior_inventory=load(root/'Data/Baseline_r08_Inventory.json')
    prior_files={str(p.relative_to(root/'Baseline_r08')) for p in (root/'Baseline_r08').rglob('*') if p.is_file()}
    check('All 92 r08 files retained without additions inside the baseline',len(prior_files)==92 and prior_files=={r['path'] for r in prior_inventory['files']})
    check('Every r08 file has its original bytes',all(digest(root/'Baseline_r08'/r['path'])==r['sha256'] for r in prior_inventory['files']))
    snapshots=load(root/'Data/Source_Snapshot_Inventory.json')
    check('Every inspected source matches pinned Git blob',all(gitblob(base/r['path'])==r['git_blob_sha'] and digest(base/r['path'])==r['sha256'] for r in snapshots['files']))
    provenance='provenance/black-realm-compendium-r09/'
    for name in ['New_Operations_r09.json','Named_Source_Reconciliation_r09.json','Biological_Capability_Crosswalk_r09.json','Master_Catalogue_Additions_r09.csv']:
        check('Immutable r09 source copy '+name,(root/'Data'/name).read_bytes()==(ov/(provenance+'sources/Data/'+name)).read_bytes())
    if (root/'Data/INTEGRATION_VALIDATION.json').exists():
        integration=load(root/'Data/INTEGRATION_VALIDATION.json')
        check('Recorded local integration checks passed',integration['result']=='PASS' and all(r['passed'] for r in integration['tests']))
    tree=load(root/'Data/Repository_Tree_at_Baseline.json')['tree']
    tree_files={r['path'] for r in tree if r['type']=='blob'}
    plan=load(root/'Data/Overlay_Change_Plan.json')
    if (root/'Data/INTEGRATION_VALIDATION.json').exists():
        integration=load(root/'Data/INTEGRATION_VALIDATION.json')
        applied_test=next(r for r in integration['tests'] if r['test']=='apply complete overlay')
        check('Recorded integration covers the full final overlay',applied_test['result']['files_written']==len(plan['changes']))
    overlay_files={str(p.relative_to(ov)) for p in ov.rglob('*') if p.is_file()}
    check('Every overlay file included in change plan',overlay_files=={r['path'] for r in plan['changes']})
    for r in plan['changes']:
        rel=Path(r['path'])
        check('Safe overlay path '+r['path'],not rel.is_absolute() and '..' not in rel.parts)
        check('Overlay payload hash '+r['path'],digest(ov/rel)==r['new_sha256'])
        if r['old_sha256']:
            check('Expected old hash '+r['path'],(base/rel).is_file() and digest(base/rel)==r['old_sha256'])
        else:check('New path absent from pinned repository '+r['path'],r['path'] not in tree_files)
    needed=['AGENTS.md','CONSTITUTION.md','README.md','FRAMEWORK_INDEX.md','NEXT_THREAD_HANDOFF.md',
            'L1/README.md','L1/RESOLUTION.md','L1/OPERATIONS.md',
            'L1/SHAPINGS/README.md','L1/SHAPINGS/CATALOGUE_RULES.md','L1/SHAPINGS/AUTHORITY_AND_OPEN.md',
            bio+'README.md','provenance/DECISION_LEDGER.md']
    check('Current context and catalogue owners updated',all((ov/f).is_file() for f in needed))
    check('Current root and catalogue identify 421 total','421' in (ov/'README.md').read_text() and '421' in (ov/'L1/SHAPINGS/README.md').read_text())
    known_paths={r['path'] for r in tree}|{str(f.relative_to(ov)) for f in ov.rglob('*')}
    broken_links=[]
    for f in ov.rglob('*.md'):
        rel=f.relative_to(ov)
        for label,link in re.findall(r'\[([^\]]*)\]\(([^)]+)\)',f.read_text()):
            if re.match(r'^[a-z]+:',link,re.I) or link.startswith('#'):continue
            link=link.split('#')[0].split('?')[0]
            if not link:continue
            target=posixpath.normpath(posixpath.join(str(rel.parent),link))
            if target not in known_paths:broken_links.append({'file':str(rel),'target':target})
    check('All current overlay Markdown links resolve to repository files',not broken_links,broken_links or None)

    if (root/'MANIFEST.json').exists():
        manifest=load(root/'MANIFEST.json')
        actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and str(p.relative_to(root)) not in {'MANIFEST.json','VALIDATION.json'}}
        check('Manifest covers every payload file',actual=={r['path'] for r in manifest['files']})
        check('Every manifest hash matches',all(digest(root/r['path'])==r['sha256'] for r in manifest['files']))
    else:check('Manifest present',False)
    return {'revision':'r09','result':'PASS' if not errors else 'FAIL','checks_passed':sum(r['passed'] for r in checks),
            'checks_total':len(checks),'errors':errors,'counts':counts,'checks':checks,
            'scope':'Local package contents and semantic source coverage; does not assert remote integration.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',nargs='?',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--write-report',action='store_true')
    args=parser.parse_args()
    try:result=validate(args.package)
    except Exception as e:
        print(json.dumps({'result':'ERROR','error':type(e).__name__+': '+str(e)},indent=2));raise
    if args.write_report:(args.package/'VALIDATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in {'checks','counts'}},indent=2))
    sys.exit(0 if result['result']=='PASS' else 1)
