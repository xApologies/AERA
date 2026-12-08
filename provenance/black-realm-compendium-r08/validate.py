"""Validate the integrated AERA r08 release, independently of the package gate.

Run with --repo PATH [--staged] [--output PATH]. Historical release validators
remain pinned to their own baselines. This gate does not claim mathematical proof.
"""
from pathlib import Path
from collections import Counter
import argparse, csv, hashlib, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode=True
BASE='c03277066d8a202c9fd2edeb6d6f20915c43e7d1'
P='provenance/black-realm-compendium-r08/'
S=P+'sources/'
RES='L1/SHAPINGS/RESOLUTION/'
RESEARCH='L1/SHAPINGS/RESEARCH/'
COLORS=['Red','Orange','Yellow','Green','Blue','Violet']
FIELDS='id,name,discipline,kind,architecture,rank,basin_count,basins,inherent_abilities,notes,status'.split(',')
FAMILIES='Botanical Collective Precipitation Pyric Nebular Fluidic Optical Constructive Relational Biological Morphic Interference'.split()
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2])
ap.add_argument('--staged',action='store_true')
ap.add_argument('--output',type=Path)
args=ap.parse_args();root=args.repo.resolve()
git=shutil.which('git')
win=Path('C:/Users/rando/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe')
if win.exists():git=str(win)
env=os.environ.copy()
for k in list(env):
    if k.startswith('GIT_'):env.pop(k)
env['GIT_OPTIONAL_LOCKS']='0'
def g(*params,repo=root):return subprocess.check_output([git,'-C',str(repo),*params],env=env)
def batch(refs):
    refs=list(refs)
    if not refs:return {}
    p=subprocess.run([git,'-C',str(root),'cat-file','--batch'],input=('\n'.join(refs)+'\n').encode(),capture_output=True,env=env,check=True)
    out={};offset=0
    for ref in refs:
        end=p.stdout.index(b'\n',offset);header=p.stdout[offset:end].split();assert len(header)==3,header
        size=int(header[2]);offset=end+1;out[ref]=p.stdout[offset:offset+size];offset+=size+1
    return out
basefiles=g('ls-tree','-r','--name-only',BASE).decode().splitlines()
baseblobs=batch(BASE+':'+p for p in basefiles)
files=set(g('ls-files').decode().splitlines())
if not args.staged:files.update(g('ls-files','--others','--exclude-standard').decode().splitlines())
cache=batch(':'+p for p in files) if args.staged else {}
def read(p):return cache[':'+p] if args.staged else (root/p).read_bytes()
def js(p):return json.loads(read(p))
def csvrows(p):return list(csv.DictReader(io.StringIO(read(p).decode('utf-8'),newline='')))
def old(p):return baseblobs[BASE+':'+p]
checks=[]
def check(ok,name):checks.append({'check':name,'passed':bool(ok)})
def sha(b):return hashlib.sha256(b).hexdigest()

try:
    source=js(P+'SOURCE_MAP.json')
    check(len(source['members'])==92 and source['original_r07_reused']==43,'92 complete archive members, 43 reused r07 originals')
    for m in source['members']:
        b=read(m['repository_path'])
        check(len(b)==m['size_bytes'] and sha(b)==m['sha256'],'Exact source bytes: '+m['package_path'])
    check(not any(p.startswith(P+'sources/Baseline_r07/') for p in files),'No duplicate r07 source archive')
    with tempfile.TemporaryDirectory(prefix='aera-r08-validate-') as td:
        temp=Path(td)
        for m in source['members']:
            dest=temp/m['package_path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(read(m['repository_path']))
        result=subprocess.run([sys.executable,'-X','utf8',str(temp/'validate_package.py'),str(temp)],capture_output=True,text=True,encoding='utf-8')
        package=json.loads((temp/'VALIDATION.json').read_text(encoding='utf-8'))
        check(result.returncode==0 and package['passed'] and package['checks_run']==910,'Included package gate: 910 checks on reconstructed preserved sources')
    inventory=js(S+'Data/Repository_Source_Inventory.json')
    for snap in inventory['snapshots']:
        check(sha(old(snap['path']))==snap['sha256'],'Snapshot matches integration base: '+snap['path'])
    master='L1/SHAPINGS/SHAPINGS_MASTER.csv';data=read(master);baseline=old(master)
    check(data.startswith(baseline),'Original 328 master rows preserved as exact byte prefix')
    check(data==read(S+'Data/SHAPINGS_MASTER_preview.csv'),'Integrated master equals verified baseline plus additions')
    rows=csvrows(master);prior=list(csv.DictReader(io.StringIO(baseline.decode(),newline='')));add=csvrows(S+'Data/Master_Catalogue_Additions_r08.csv')
    check(list(rows[0])==FIELDS,'Unchanged eleven-column schema')
    check(len(rows)==371 and rows[:328]==prior and rows[328:]==add,'All prior fields preserved and exactly 43 additions')
    check(Counter(r['kind'] for r in rows)=={'Individual':261,'Summon':106,'Prime':4},'Actual catalogue totals 371 / 261 / 106 / 4')
    check(len({r['id'] for r in rows})==371 and len({r['name'].casefold() for r in rows})==371,'All master IDs and canonical names unique')
    byid={r['id']:r for r in rows}
    check([r['id'] for r in add]==[f'AERA-S-{n:04d}' for n in range(329,372)],'Assigned IDs 0329–0371 preserved')
    for r in rows:
        bs=r['basins'].split(';');rank=int(r['rank'])
        check(1<=rank<=5 and len(bs)==len(set(bs))==int(r['basin_count']) and all(c in COLORS for c in bs),'Valid rank and explicit distinct basin set: '+r['id'])
        check(len(bs)==6 if r['kind']=='Prime' else 2<=len(bs)<=5,'Six basins only for existing Primes: '+r['id'])
    check(not any(re.search(r'fire\s*ball',v,re.I) for r in rows for v in r.values()),'No formal Fireball name, alias, architecture or notes in master')
    for mid in ['AERA-S-0034','AERA-S-0035','AERA-S-0010','AERA-S-0013','AERA-S-0188']:
        check(byid[mid]==next(r for r in prior if r['id']==mid),'Protected preexisting operation unchanged: '+mid)
    ranked=js(RES+'data/Ranked_Shapings.json');expected=js(S+'Data/Ranked_Shapings_r08.json')
    check(ranked==expected,'All detailed ranked JSON fields preserved')
    check(js(RES+'data/Basin_Assignments.json')==js(S+'Data/Basin_Assignments_r08.json'),'All basin rationales and precedent records preserved')
    for dst,src in [('Ranked_Shapings.json','Ranked_Shapings_r08.json'),('Ranked_Shapings.csv','Ranked_Shapings_r08.csv'),('Basin_Assignments.json','Basin_Assignments_r08.json'),('Resolution_Architecture_Progressions.json','Resolution_Architecture_Progressions_r08.json'),('Resolution_Architecture_Progressions.csv','Resolution_Architecture_Progressions_r08.csv')]:
        check(read(RES+'data/'+dst)==read(S+'Data/'+src),'Exact structured active view bytes: '+dst)
    md=read(RES+'RANKED_SHAPINGS.md').decode()
    for r in ranked:
        mr=byid[r['id']]
        check(r['definition'] in md and r['rank_rationale'] in md and r['basin_rationale'] in md,'Full definition/rank/basin explanation visible: '+r['id'])
        check(mr['architecture']==r['architecture'] and mr['rank']==str(r['rank']) and mr['basins']==';'.join(r['basins']) and mr['status']=='Proposed basins','Accepted row agrees with authoritative detail: '+r['id'])
    arch=js(RES+'data/Resolution_Architecture_Progressions.json')
    check(arch==js(S+'Data/Resolution_Architecture_Progressions_r08.json'),'All architecture progression fields preserved')
    check([a['architecture'] for a in arch]==FAMILIES and sum(len(a['ranks']) for a in arch)==60,'Twelve architectures and sixty rank descriptions')
    archmd=read(RES+'ARCHITECTURES_AND_RANKS.md').decode()
    for a in arch:
        check([r['rank'] for r in a['ranks']]==[1,2,3,4,5] and all(r['description'] in archmd for r in a['ranks']),'Complete numeric progression: '+a['architecture'])
    research=js(RESEARCH+'WORKING_REGISTER_R07.json')['records']
    priorresearch=json.loads(old(RESEARCH+'WORKING_REGISTER_R07.json'))['records']
    before={r['id']:r for r in priorresearch}
    supplied_dispositions={r['source_id']:r for r in js(S+'Data/Source_Dispositions_r08.json')['records']}
    ranked_by_source={r['source_id']:r for r in ranked}
    check(len(research)==134 and {r['id'] for r in research}==set(before),'134 original working IDs retained exactly once')
    for r in research:
        check(all(r[k]==before[r['id']][k] for k in ['id','name','description','status','r06_record']),'Original source fields and r06 predecessor: '+r['id'])
        d=supplied_dispositions[r['id']]
        check(r['r08_disposition_record']==d and r['disposition']==d['disposition'],'Exact current source disposition: '+r['id'])
        if r['disposition']=='canonical_shaping':
            target=ranked_by_source[r['id']]
            check(r['standard_catalogue_id']==target['id'] and r['rank']==target['rank'] and r['basins']==target['basins'] and r['architecture']==target['architecture'],'Research consumer matches accepted master operation: '+r['id'])
        else:
            check(r['standard_catalogue_id'] is None and r['rank'] is None and r['basins'] is None,'Non-approved record is not independently promoted: '+r['id'])
    research_by_id={r['id']:r for r in research}
    check(research_by_id['GR7-018']['reading_visibility']=='inactive_set_aside','Glassfire remains inactive despite raw candidate category')
    check(research_by_id['GR7-017']['reading_visibility']=='retired_name_crosswalk','Moths remains a retired name crosswalk')
    check(sum(r['disposition'] in ['candidate','conventional_review'] and r['reading_visibility']!='inactive_set_aside' for r in research)==69,'69 active candidate/conventional readings')
    check(read(RESEARCH+'POST_R07_CANDIDATE_QUEUE.md').decode().count('\n- ')==20,'Twenty later names remain in separate unapproved queue')
    cross=csvrows(RESEARCH+'SOURCE_TO_MASTER_CROSSWALK.csv')
    check(cross==csvrows(S+'Data/Source_to_Master_Crosswalk_r08.csv'),'All 134 source-to-master crosswalks preserved')
    check(csvrows(RESEARCH+'NAME_ALIASES_AND_APPLICATIONS.csv')==csvrows(S+'Data/Name_Aliases_and_Applications_r08.csv'),'Alias/application source map preserved')
    check({r['master_id'] for r in cross if r['disposition']=='canonical_shaping'}=={r['id'] for r in add},'Exactly 43 accepted identities crosswalk to the 43 new rows')
    fire=next(r for r in cross if r['source_id']=='GR-085')
    check(fire['disposition']=='rejected' and not fire['master_id'] and not fire['resolved_target_master_id'],'Historical GR-085 has no formal name or alias target')
    mi='L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json'
    currentmi=js(mi);oldmi=json.loads(old(mi))
    check(len(currentmi)==130 and currentmi==csvrows('L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.csv'),'130 magical identities retained with JSON/CSV parity')
    for a,b in zip(currentmi,oldmi):
        check({k:v for k,v in a.items() if k!='integration_notes'}=={k:v for k,v in b.items() if k!='integration_notes'},'Original MI fields unchanged: '+a['id'])
    for p in basefiles:
        if p.startswith('L2/BIOLOGY/BLACK_REALM/data/') or p=='L2/BIOLOGY/BLACK_REALM/ORGANISM_REGISTER.md' or p=='L2/MAGICAL_IDENTITIES/data/FLIGHT_ALIASES.json':
            check(read(p).replace(b'\r\n',b'\n')==old(p).replace(b'\r\n',b'\n'),'Protected biological/flight owner unchanged: '+p)
    l0=read('L0/CHROMATIC_EXISTENCE.md').decode()
    for color,value in zip(COLORS,['0.142857','0.2857','0.42857','0.57','0.7','0.857']):
        check(any(color in line and value in line for line in l0.splitlines()),'Protected display string: '+color)
    for n in range(1,7):check(str(n)+'/7' in l0,'Rational landmark retained: '+str(n)+'/7')
    expectedpaths=js(P+'EXPECTED_CHANGES.json')['files']
    actual=set(g('diff','--name-only',BASE,'--').decode().splitlines())|set(g('ls-files','--others','--exclude-standard').decode().splitlines())
    if args.staged:actual=set(g('diff','--cached','--name-only',BASE).decode().splitlines())
    check(actual==set(expectedpaths),'Changed paths exactly match reviewed scope')
    check(not g('diff','--name-only','--diff-filter=D',BASE).strip(),'No historical or unrelated deletions')
    for p in basefiles:
        if p.startswith('provenance/') and p!='provenance/DECISION_LEDGER.md':
            check(read(p).replace(b'\r\n',b'\n')==old(p).replace(b'\r\n',b'\n'),'Historical provenance unchanged: '+p)
    spec=importlib.util.spec_from_file_location('aera_link_gate',root/'provenance/chromatic-denizens-v1.0/validate.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    heading_anchors=module.anchors
    module.anchors=lambda text: heading_anchors(text)|set(re.findall(r'<a\s+(?:id|name)=[\"\x27]([^\"\x27]+)',text))
    active={p:read(p).decode('utf-8-sig') for p in files if p.endswith('.md') and not p.startswith(('provenance/','history/','chat-thread/'))}
    active.update({p:read(p).decode('utf-8-sig') for p in files if p.startswith(P) and p.endswith('.md') and not p.startswith(S)})
    broken,linkcount=module.links(active,files)
    check(not broken,'Active paths and heading anchors resolve: '+str(linkcount)+' links')
    if broken:checks[-1]['broken']=sorted(broken)
    if args.staged:
        for p in expectedpaths:
            local=(root/p).read_bytes()
            exact=p==master or p.startswith(S)
            check(read(p)==local if exact else read(p).replace(b'\r\n',b'\n')==local.replace(b'\r\n',b'\n'),'Index matches validated bytes: '+p)
    ext=js(P+'READ_ONLY_REPOSITORIES.json')
    for name,info in ext.items():
        path=Path(info['root'])
        if path.exists():
            check(g('rev-parse','HEAD',repo=path).decode().strip()==info['head'] and g('status','--porcelain=v1',repo=path).decode().strip()==info['status'],'Read-only repository unchanged: '+name)
    params=['diff','--check']
    if args.staged:params.append('--cached')
    whitespace=subprocess.run([git,'-C',str(root),*params],env=env,capture_output=True,text=True)
    check(whitespace.returncode==0,'Git whitespace validation')
    if whitespace.returncode:checks[-1]['details']=whitespace.stdout+whitespace.stderr
except Exception as e:
    checks.append({'check':'Validator execution','passed':False,'error':repr(e)})
failures=[c for c in checks if not c['passed']]
report={'scope':'AERA r08 integrated repository; source integrity, semantic invariants, counts, links and preservation, not proof of mathematical closure','baseline':BASE,'mode':'staged' if args.staged else 'working_tree','passed':not failures,'checks_run':len(checks),'failed_checks':failures,'catalogue_counts':{'total':371,'Individual':261,'Summon':106,'Prime':4},'package_gate_checks':910}
if args.output:
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
sys.exit(bool(failures))
