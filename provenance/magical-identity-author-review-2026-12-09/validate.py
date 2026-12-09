"""Validate the current magical-identity author review against its preserved release baseline.

Run: python provenance/magical-identity-author-review-2026-12-09/validate.py --repo . [--staged] [--output PATH]
Historical gates remain pinned to the releases they validated.
"""
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,importlib.util,io,json,os,re,shutil,subprocess,sys,tempfile
sys.dont_write_bytecode=True
BASE='053ac5af4ceeba90aba9ec1ca5a49e5051301a11'
P='provenance/magical-identity-author-review-2026-12-09/'
M='L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json'
S='L1/SHAPINGS/SHAPINGS_MASTER.csv'
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--staged',action='store_true');ap.add_argument('--output',type=Path);args=ap.parse_args();root=args.repo.resolve()
git=shutil.which('git');win=Path('C:/Users/rando/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe')
if win.exists():git=str(win)
env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};env['GIT_OPTIONAL_LOCKS']='0'
def g(*a,repo=root):return subprocess.check_output([git,'-C',str(repo),*a],env=env)
def batch(refs):
    refs=list(refs)
    if not refs:return {}
    data=subprocess.run([git,'-C',str(root),'cat-file','--batch'],input=('\n'.join(refs)+'\n').encode(),env=env,capture_output=True,check=True).stdout
    result={};position=0
    for ref in refs:
        end=data.index(b'\n',position);header=data[position:end].split();assert len(header)==3,header;size=int(header[2]);position=end+1;result[ref]=data[position:position+size];position+=size+1
    return result
basefiles=g('ls-tree','-r','--name-only',BASE).decode().splitlines();base=batch(BASE+':'+p for p in basefiles)
files=set(g('ls-files').decode().splitlines())
if not args.staged:files.update(g('ls-files','--others','--exclude-standard').decode().splitlines())
index=batch(':'+p for p in files) if args.staged else {}
def read(p):return index[':'+p] if args.staged else (root/p).read_bytes()
def old(p):return base[BASE+':'+p]
def js(p):return json.loads(read(p))
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'),newline='')))
def sha(b):return hashlib.sha256(b).hexdigest()
def normalized(b):return b.replace(b'\r\n',b'\n')
checks=[]
def check(ok,name,**details):checks.append({'check':name,'passed':bool(ok),**details})
active=[];retired=[]
try:
    source=js(P+'SOURCE_MANIFEST.json');check(len(source['members'])==3 and source['zip_crc_passed'],'Three source members and archive CRC recorded')
    for r in source['members']:check(sha(read(r['repository_path']))==r['sha256'] and len(read(r['repository_path']))==r['size_bytes'],'Exact supplied member bytes: '+r['path'])
    for r in js(P+'BASELINE_MANIFEST.json')['files']:check(read(r['preserved_path'])==old(r['original_path']) and sha(read(r['preserved_path']))==r['sha256'],'Exact baseline snapshot: '+r['original_path'])
    decisions=rows(read(P+'sources/decisions.csv'));dbyid={r['id']:r for r in decisions};allids={f'MI-{i:03}' for i in range(1,131)};reviewids={f'MI-{i:03}' for i in range(61,131)}
    retired=[r for r in decisions if r['review_decision']=='retired'];retiredids={r['id'] for r in retired};retained={r['id'] for r in decisions if r['review_decision']=='author_retained'}
    check(len(decisions)==70 and len(dbyid)==70 and set(dbyid)==reviewids,'Exactly 70 unique reviewed IDs, MI-061 through MI-130')
    check(retiredids=={'MI-070','MI-074','MI-077','MI-081','MI-082','MI-086'},'Exactly the six author-retired IDs')
    check(len(retained)==64 and retained|retiredids==reviewids,'64 retained and six retired exhaust the review')
    baseline=json.loads(old(M));before={r['id']:r for r in baseline};active=js(M);byid={r['id']:r for r in active}
    check(len(baseline)==130 and set(before)==allids,'Historical register retains 130 unique original identities')
    check(len(active)==124 and len(byid)==124 and set(byid)==allids-retiredids,'124 active identities; retired IDs excluded and never reused')
    check([r['id'] for r in active]==sorted(byid),'Active IDs retain stable reading order')
    for i in range(1,61):
        identity=f'MI-{i:03}';check(byid[identity]==before[identity],'Complete original record unchanged: '+identity)
    for identity in sorted(retained):
        r=byid[identity];d=dbyid[identity]
        check(r['name']==d['name'] and r['description']==d['description'] and bool(r['description'].strip()),'Exact reviewed name and nonempty description: '+identity)
        check(r['current_review_decision']=='author_retained' and r['current_review_record']==d and r['previous_source_record']==before[identity],'Current author decision and complete previous source record: '+identity)
        check(r['source_status']==before[identity]['source_status'],'Previous source status separately retained: '+identity)
    historical=js(P+'RETIRED_IDENTITIES.json')['records'];check(len(historical)==6 and {r['id'] for r in historical}==retiredids,'All six retired records available in historical provenance')
    for r in historical:check(r['previous_source_record']==before[r['id']] and r['review_decision']==dbyid[r['id']],'Exact retired record and decision: '+r['id'])
    crosswalk=js(P+'REVIEW_CROSSWALK.json')['records'];check(len(crosswalk)==70 and {r['id'] for r in crosswalk}==reviewids,'Complete 70-ID decision/source/destination crosswalk')
    for r in crosswalk:check(r['description']==dbyid[r['id']]['description'] and r['decision']==dbyid[r['id']]['review_decision'],'Crosswalk agrees with author: '+r['id'])
    csvrows=rows(read('L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.csv'));csvbyid={r['id']:r for r in csvrows}
    check(len(csvrows)==124 and set(csvbyid)==set(byid),'CSV has exactly the same 124 active IDs')
    for r in active:
        csvrecord=csvbyid[r['id']]
        for key,value in r.items():
            actual=csvrecord.get(key)
            check((json.loads(actual)==value if isinstance(value,(dict,list)) and actual else actual==('' if value is None else str(value))),'CSV field matches JSON: '+r['id']+':'+key)
    register=read('L2/MAGICAL_IDENTITIES/MAGICAL_IDENTITY_REGISTER.md').decode('utf-8-sig')
    headings=re.findall(r'^#{2,4}\s+(MI-\d{3})\b',register,re.M)
    check(len(headings)==124 and set(headings)==set(byid),'Markdown active register has exactly 124 identity headings')
    for r in active:check(r['name'] in register and (not r['description'] or r['description'] in register),'Complete current description in Markdown: '+r['id'])
    for identity in retiredids:check(not re.search(r'^#{2,4}\s+'+identity+r'\b',register,re.M),'No active retired entry: '+identity)
    aliases=js('L2/MAGICAL_IDENTITIES/data/FLIGHT_ALIASES.json')
    check(read('L2/MAGICAL_IDENTITIES/data/FLIGHT_ALIASES.json')==old('L2/MAGICAL_IDENTITIES/data/FLIGHT_ALIASES.json'),'Four flight aliases preserved byte-for-byte')
    check(len(aliases)==4 and {r['id'] for r in aliases}=={'MI-035','MI-036','MI-037','MI-038'},'Original four flight alias identities unchanged')
    check(byid['MI-026']==before['MI-026'],'MI-026 remains unchanged pending separate review')
    # The current Shaping catalogue and every r10 basin assignment remain untouched.
    check(read(S)==old(S),'Single 423-row Shaping master byte-identical to revised r10')
    master=rows(read(S));check(len(master)==423 and Counter(r['basin_mode'] for r in master)=={'fixed':408,'full-spectrum':9,'dynamic':6},'r10 named counts and modes unchanged')
    masterbyid={r['id']:r for r in master}
    for a in aliases:check(a['alias_of'] in masterbyid,'Existing flight alias destination present: '+a['id'])
    spec=importlib.util.spec_from_file_location('aera_basin_schema_current',root/'L1/SHAPINGS/basin_schema.py');schema=importlib.util.module_from_spec(spec);spec.loader.exec_module(schema)
    for r in master:
        requirement=schema.parse_requirement(r)
        selections=list(schema.iter_selections(r));check(len(selections)==(63 if r['basin_mode']=='dynamic' else 1) and all(schema.validate_selection(r,s)==s for s in selections),'Preserved r10 basin configurations: '+r['id'])
    protected=['L0/','L1/SHAPINGS/RESOLUTION/','L1/SHAPINGS/COMPLETENESS/data/New_Operations.json','L1/SHAPINGS/COMPLETENESS/NEW_OPERATIONS.md','L1/SHAPINGS/COMPLETENESS/data/Named_Source_Reconciliation.json','L1/SHAPINGS/COMPLETENESS/data/Biological_Capability_Crosswalk.json','L1/SHAPINGS/RESEARCH/WORKING_REGISTER_R07.json','L1/SHAPINGS/basin_schema.py','L2/TECHNOLOGY/','L2/BIOLOGY/BLACK_REALM/data/','L2/BIOLOGY/08_NATIVE_TRANSDUCTION_ASSIGNMENTS.md']
    for path in basefiles:
        if any(path==p or (p.endswith('/') and path.startswith(p)) for p in protected):check(normalized(read(path))==normalized(old(path)),'Protected unrelated owner preserved: '+path)
        if path.startswith(('provenance/','history/','chat-thread/')) and path!='provenance/DECISION_LEDGER.md':check(normalized(read(path))==normalized(old(path)),'Historical source/release preserved: '+path)
    for path in ['L1/SHAPINGS/COMPLETENESS/data/Catalogue_Counts.json','L1/SHAPINGS/RESEARCH/COUNT_RECONCILIATION.json']:
        current=js(path);prior=json.loads(old(path))
        for key,value in prior.items():
            if not re.search('magical.identity',key):check(current[key]==value,'Unrelated catalogue count metadata unchanged: '+path+':'+key)
    check(normalized(read('CONSTITUTION.md')).split(b'## I.')[0]==normalized(old('CONSTITUTION.md')).split(b'## I.')[0],'Constitution A-H preserved')
    for path in ['L2/ENCHANTING/00_READ_FIRST.md','L2/ENCHANTING/02_FOUR_CONFIGURATIONS.md','L2/ENCHANTING/03_ENERGY_SOURCES_AND_SCOPE.md','L2/ENCHANTING/04_AUTHORITY_AND_OPEN.md']:
        check(normalized(read(path)).startswith(normalized(old(path)).rstrip()),'Complete inherited enchantment text preserved before scoped additions: '+path)
    for path in ['L1/SHAPINGS/COMPLETENESS/data/Catalogue_Counts.json','L1/SHAPINGS/RESEARCH/COUNT_RECONCILIATION.json']:
        counts=js(path)['magical_identity_review']
        check(counts['active_records']==len(active) and counts['historical_records']==len(baseline) and counts['author_retained_reviewed_records']==len(retained) and counts['retired_records']==len(retiredids) and set(counts['retired_ids'])==retiredids and counts['shaping_catalogue_additions']==0,'Current reviewed MI counts reconcile: '+path)
    dg=read('L1/SHAPINGS/RESEARCH/DIMENSIONAL_GEOMETRY_QUEUE.md').decode('utf-8-sig');dgids=re.findall(r'^\| (MI-\d{3}) \|',dg,re.M)
    check(len(dgids)==8 and set(dgids)=={f'MI-{i:03}' for i in range(71,81)}-retiredids,'DG routed view has eight reviewed identities and no retired active rows')
    for identity in dgids:check(byid[identity]['description'] in dg,'DG routed view preserves exact reviewed definition: '+identity)
    coverage=js(P+'SEMANTIC_COVERAGE.json')
    for item in coverage['checks']:
        check(item['review']=='PASS' and all(q in read(item['owner']).decode('utf-8-sig') for q in item['evidence']),'Reviewed semantic boundary represented: '+item['requirement'])
    # Link checks include all active owners and current reports, excluding quoted history.
    spec=importlib.util.spec_from_file_location('aera_link_check',root/'provenance/chromatic-denizens-v1.0/validate.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);anchors=module.anchors;module.anchors=lambda text:anchors(text)|set(re.findall(r'<a\s+(?:id|name)=[\"\x27]([^\"\x27]+)',text))
    md={p:read(p).decode('utf-8-sig') for p in files if p.endswith('.md') and not p.startswith(('provenance/','history/','chat-thread/'))};md.update({p:read(p).decode('utf-8-sig') for p in files if p.startswith(P) and p.endswith('.md') and not any('/'+part+'/' in p for part in ['sources','baseline'])})
    broken,total=module.links(md,files);check(not broken,'Current links and heading anchors: '+str(total),**({'broken':sorted(broken)} if broken else {}))
    expected=set(js(P+'EXPECTED_CHANGES.json')['files']);actual=set(g('diff','--name-only',BASE).decode().splitlines())|set(g('ls-files','--others','--exclude-standard').decode().splitlines())
    if args.staged:actual=set(g('diff','--cached','--name-only',BASE).decode().splitlines())
    check(actual==expected,'Only reviewed magical-identity files changed',**({'unexpected':sorted(actual-expected),'missing':sorted(expected-actual)} if actual!=expected else {}))
    check(not g('diff','--name-only','--diff-filter=D',BASE).strip(),'No historical or unrelated files deleted')
    if args.staged:
        for path in expected:check(normalized(read(path))==normalized((root/path).read_bytes()),'Staged bytes match reviewed content: '+path)
    for name,r in js(P+'READ_ONLY_REPOSITORIES.json').items():check(g('rev-parse','HEAD',repo=r['root']).decode().strip()==r['head'] and g('status','--porcelain',repo=r['root']).decode().strip()==r['status'],'External repository unchanged: '+name)
    proc=subprocess.run([git,'-C',str(root),'diff','--check',*(['--cached'] if args.staged else [])],env=env,capture_output=True,text=True);check(proc.returncode==0,'Git whitespace validation',**({'details':proc.stdout+proc.stderr} if proc.returncode else {}))
except Exception as error:
    checks.append({'check':'Validation execution','passed':False,'error':repr(error)})
failed=[r for r in checks if not r['passed']]
report={'revision':'Magical identity author review revised, 2026-12-09','baseline':BASE,'mode':'staged' if args.staged else 'working_tree','result':'FAIL' if failed else 'PASS','checks_run':len(checks),'failed_checks':failed,'active_identities':len(active),'retired_identities':len(retired),'historical_identities':130,'original_records':60,'original_flight_aliases':4,'reviewed_retained':64,'shaping_master_rows':423,'scope':'Source/record/view consistency, reviewed semantic boundaries, r10 preservation, links and repository isolation; not engineering closure or publication proof'}
if args.output:args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(report,ensure_ascii=False,indent=2));sys.exit(bool(failed))
