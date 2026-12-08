"""AERA r09 current release gate. Preserves historical validators and source bytes.
Usage: python provenance/black-realm-compendium-r09/validate.py --repo . [--staged] [--output PATH]
"""
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,importlib.util,io,json,os,re,shutil,subprocess,sys,tempfile
sys.dont_write_bytecode=True
BASE='b29c108daa843fdf74b39cb8d5576eaf30ed7998'
P='provenance/black-realm-compendium-r09/'
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--staged',action='store_true');ap.add_argument('--output',type=Path);args=ap.parse_args();root=args.repo.resolve()
git=shutil.which('git');win=Path('C:/Users/rando/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe')
if win.exists():git=str(win)
env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};env['GIT_OPTIONAL_LOCKS']='0'
def g(*a,repo=root):return subprocess.check_output([git,'-C',str(repo),*a],env=env)
def batch(refs):
    refs=list(refs)
    if not refs:return {}
    p=subprocess.run([git,'-C',str(root),'cat-file','--batch'],input=('\n'.join(refs)+'\n').encode(),capture_output=True,env=env,check=True);out={};offset=0
    for ref in refs:
        end=p.stdout.index(b'\n',offset);header=p.stdout[offset:end].split();assert len(header)==3,header
        size=int(header[2]);offset=end+1;out[ref]=p.stdout[offset:offset+size];offset+=size+1
    return out
basefiles=g('ls-tree','-r','--name-only',BASE).decode().splitlines();base=batch(BASE+':'+p for p in basefiles)
files=set(g('ls-files').decode().splitlines())
if not args.staged:files.update(g('ls-files','--others','--exclude-standard').decode().splitlines())
index=batch(':'+p for p in files) if args.staged else {}
def read(p):return index[':'+p] if args.staged else (root/p).read_bytes()
def old(p):return base[BASE+':'+p]
def js(p):return json.loads(read(p))
def rows(data):return list(csv.DictReader(io.StringIO(data.decode('utf-8'),newline='')))
def sha(b):return hashlib.sha256(b).hexdigest()
checks=[]
def check(ok,name):checks.append({'check':name,'passed':bool(ok)})
try:
    source=js(P+'SOURCE_MAP.json');mapped={m['package_path']:m for m in source['members']}
    check(len(mapped)==len(source['members'])==226,'All 226 cumulative package members mapped once')
    check(sum(m['preservation']=='reuse_exact_accumulated_r08_source' for m in source['members'])==92,'All 92 r08 members reuse existing immutable sources')
    for m in source['members']:
        content=read(m['repository_path']);check(len(content)==m['size_bytes'] and sha(content)==m['sha256'],'Exact immutable source: '+m['package_path'])
    def payload(rel):return read(mapped[rel]['repository_path'])
    plan=json.loads(payload('Data/Overlay_Change_Plan.json'))
    for c in plan['changes']:check(sha(read(c['path']))==c['new_sha256'],'Supplied overlay target matches exactly: '+c['path'])
    with tempfile.TemporaryDirectory(prefix='aera-r09-check-') as tempdir:
        temp=Path(tempdir);pkg=temp/'package';checkout=temp/'checkout'
        for m in source['members']:
            dest=pkg/m['package_path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(read(m['repository_path']))
        wrapper=temp/'validate_package_windows.py';wrapper.write_bytes(read(P+'validate_package_windows.py'))
        package_report=temp/'package_report.json'
        proc=subprocess.run([sys.executable,'-X','utf8',str(wrapper),str(pkg),str(package_report)],capture_output=True,text=True,encoding='utf-8')
        report=json.loads(package_report.read_text(encoding='utf-8'))
        check(proc.returncode==0 and report['result']=='PASS' and report['checks_total']==907,'All 907 supplied package checks pass with documented Windows path rendering')
        for c in plan['changes']:
            dest=checkout/c['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(read(c['path']))
        proc=subprocess.run([sys.executable,'-X','utf8',str(pkg/'validate_integration.py'),'--repository',str(checkout)],capture_output=True,text=True,encoding='utf-8')
        integrated=json.loads(proc.stdout)
        check(proc.returncode==0 and integrated['result']=='PASS' and integrated['files_checked']==55,'Supplied integration gate passes all 55 actual target byte streams')
    counts=json.loads(payload('Data/CATALOGUE_COUNTS_r09.json'))
    master='L1/SHAPINGS/SHAPINGS_MASTER.csv';data=read(master);current=rows(data);prior=rows(old(master));new=json.loads(payload('Data/New_Operations_r09.json'))
    check(data.startswith(old(master)) and current[:371]==prior,'371 starting master entries and complete bytes remain unchanged')
    check(len(current)==421 and current[371:]==rows(payload('Data/Master_Catalogue_Additions_r09.csv')),'Exactly 50 supplied additions; no ID remapping')
    check(Counter(r['kind'] for r in current)=={'Individual':311,'Summon':106,'Prime':4},'Actual master counts: 421 / 311 / 106 / 4')
    check(sum(r['discipline']=='Resolution' for r in current)==92,'Exactly 92 Resolution operations')
    check(sha(data)==counts['expected_master_sha256_after'],'Expanded master exact expected SHA-256')
    check(len({r['id'] for r in current})==421 and len({r['name'].casefold() for r in current})==421,'Unique canonical IDs and names')
    check(not any(re.search(r'fire\s*ball',r['name'],re.I) for r in current),'No formal Fireball name')
    definitions=read('L1/SHAPINGS/COMPLETENESS/NEW_OPERATIONS.md').decode('utf-8');byid={r['id']:r for r in current}
    for operation in new:
        mid=operation['id'];r=byid[mid]
        check(operation['definition'] in definitions and operation['rank_rationale'] in definitions and operation['basin_rationale'] in definitions,'Complete visible definition and assignment rationales: '+mid)
        check(r['rank']==str(operation['rank']) and r['basins']==';'.join(operation['basins']) and r['status']=='Proposed basins','Master rank and proposed basin specification: '+mid)
    research='L1/SHAPINGS/RESEARCH/WORKING_REGISTER_R07.json'
    earlier=json.loads(old(research))['records'];now={r['id']:r for r in js(research)['records']}
    for r in earlier:check(all(now[r['id']].get(k)==r.get(k) for k in ['id','name','description','status','r06_record','r07_integration_history','r08_disposition_record']),'Complete original named fields and previous decisions: '+r['id'])
    bio='L2/BIOLOGY/BLACK_REALM/data/ORGANISM_REGISTER.json';earlier=json.loads(old(bio));now={r['id']:r for r in js(bio)}
    supplied_bio={r['id']:r for r in json.loads(payload('Repository_Overlay/'+bio))}
    for r in earlier:
        # r09 explicitly revises these two integration-generated status notes;
        # every original biological/source field remains protected verbatim.
        check(all(now[r['id']].get(k)==v for k,v in r.items() if k not in {'capability_status','integration_note'} and not k.startswith('r09_')),'Original biological/source fields preserved: '+r['id'])
        check(all(now[r['id']][k]==supplied_bio[r['id']][k] for k in ['capability_status','integration_note']),'Biological review notes match explicit r09 correction: '+r['id'])
    fixed=['L0/CHROMATIC_EXISTENCE.md','L1/SHAPINGS/RESOLUTION/data/Resolution_Architecture_Progressions.json','L1/SHAPINGS/RESOLUTION/data/Resolution_Architecture_Progressions.csv','L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json','L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.csv','L2/MAGICAL_IDENTITIES/data/FLIGHT_ALIASES.json','L1/SHAPINGS/LEGACY_ID_CROSSWALK.csv']
    for p in fixed:check(read(p).replace(b'\r\n',b'\n')==old(p).replace(b'\r\n',b'\n'),'Protected existing owner unchanged: '+p)
    for c in js(P+'ADDITIONAL_RECONCILIATION.json'):check(sha(read(c['path']))==c['integrated_sha256'],'Audited supporting-consumer correction: '+c['path'])
    expected=set(js(P+'EXPECTED_CHANGES.json')['files'])
    actual=set(g('diff','--name-only',BASE).decode().splitlines())|set(g('ls-files','--others','--exclude-standard').decode().splitlines())
    if args.staged:actual=set(g('diff','--cached','--name-only',BASE).decode().splitlines())
    check(actual==expected,'Only reviewed integration files changed')
    check(not g('diff','--name-only','--diff-filter=D',BASE).strip(),'No deleted content')
    for p in basefiles:
        if p.startswith('provenance/') and p!='provenance/DECISION_LEDGER.md':check(read(p).replace(b'\r\n',b'\n')==old(p).replace(b'\r\n',b'\n'),'Historical provenance and validation unchanged: '+p)
    spec=importlib.util.spec_from_file_location('aera_links',root/'provenance/chromatic-denizens-v1.0/validate.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);original=module.anchors
    module.anchors=lambda t:original(t)|set(re.findall(r'<a\s+(?:id|name)=[\"\x27]([^\"\x27]+)',t))
    md={p:read(p).decode('utf-8-sig') for p in files if p.endswith('.md') and not p.startswith(('provenance/','history/','chat-thread/'))}
    md.update({p:read(p).decode('utf-8-sig') for p in files if p.startswith(P) and p.endswith('.md') and '/sources/' not in p})
    broken,nlinks=module.links(md,files);check(not broken,'Active local file links and heading anchors: '+str(nlinks))
    if broken:checks[-1]['broken']=sorted(broken)
    if args.staged:
        for p in expected:
            local=(root/p).read_bytes();check(read(p).replace(b'\r\n',b'\n')==local.replace(b'\r\n',b'\n'),'Index matches reviewed content: '+p)
    for name,r in js(P+'READ_ONLY_REPOSITORIES.json').items():
        path=Path(r['root'])
        if path.exists():check(g('rev-parse','HEAD',repo=path).decode().strip()==r['head'] and g('status','--porcelain',repo=path).decode().strip()==r['status'],'Independent repository unchanged: '+name)
    argv=['diff','--check']+(['--cached'] if args.staged else [])
    proc=subprocess.run([git,'-C',str(root),*argv],env=env,capture_output=True,text=True);check(proc.returncode==0,'Git whitespace validation')
    if proc.returncode:checks[-1]['details']=proc.stdout+proc.stderr
except Exception as e:checks.append({'check':'Validation execution','passed':False,'error':repr(e)})
failures=[r for r in checks if not r['passed']]
result={'revision':'r09','baseline':BASE,'mode':'staged' if args.staged else 'working_tree','result':'FAIL' if failures else 'PASS','checks_run':len(checks),'failed_checks':failures,'included_package_checks':907,'supplied_integration_target_files':55,'catalogue_counts':{'total':421,'Individual':311,'Summon':106,'Prime':4,'Resolution':92},'scope':'Actual source integrity, source-to-master coverage, definitions, preservation and scoped changes; no claim of mathematical closure or remote publication'}
if args.output:args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(bool(failures))
