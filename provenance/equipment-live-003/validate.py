"""Live 003 reusable-equipment acceptance gate; older release gates remain unchanged."""
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,importlib.util,io,json,os,re,shutil,subprocess,sys
sys.dont_write_bytecode=True
ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--staged',action='store_true');ap.add_argument('--output',type=Path);a=ap.parse_args();R=a.root.resolve()
G=shutil.which('git');W=Path(r'C:/Users/rando/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe')
if W.exists():G=str(W)
E={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};E['GIT_OPTIONAL_LOCKS']='0';B='e5d003713e64f30ebb29db5f7aa093ff98b7313a';P='provenance/equipment-live-003/'
def g(*args,root=R):return subprocess.check_output([G,'-C',str(root),*args],env=E)
def read(p):return g('show',':'+p) if a.staged else (R/p).read_bytes()
def old(p):return g('show',B+':'+p)
def js(p):return json.loads(read(p))
def text(p):return read(p).decode('utf-8-sig')
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'),newline='')))
def norm(b):return b.replace(b'\r\n',b'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
checks=[]
def ck(ok,label,**detail):checks.append({'check':label,'passed':bool(ok),**detail})
try:
    manifest=js(P+'SOURCE_MANIFEST.json');ck(manifest['zip_crc_passed'] and len(manifest['members'])==5,'Safe archive and five appropriate exact source members')
    for r in manifest['members']:ck(sha(read(r['repository_path']))==r['sha256'] and len(read(r['repository_path']))==r['size_bytes'],'Source bytes: '+r['archive_path'])
    source=rows(read(P+'sources/AERA/EQUIPMENT_CATALOGUE.csv'));current=rows(read('L2/EQUIPMENT/data/EQUIPMENT_MASTER.csv'));byid={r['id']:r for r in current}
    ck(len(current)==24 and len(byid)==24 and set(current[0])=={'id','name','material','family','craftsmanship'},'24 unique equipment IDs; five descriptive fields only')
    for r in source:ck(byid[r['proposed_id']]=={'id':r['proposed_id'],**{k:v for k,v in r.items() if k!='proposed_id'}},'Exact supplied equipment identity: '+r['proposed_id'])
    pairs=[r for r in current if r['id'].endswith('-MC')];ck(len(pairs)==10,'Ten standard/master-crafted pairs')
    for r in pairs:
        base=byid[r['id'][:-3]];ck(base['craftsmanship']=='standard' and r['craftsmanship']=='master-crafted' and all(r[k]==base[k] for k in ['name','material','family']),'Craftsmanship pair: '+r['id'])
    ck({r['id'] for r in current if r['family']=='shield'}=={'EQ-SHIELD_SMITH','EQ-SHIELD_SIGIL','EQ-SHIELD_WOOD','EQ-SHIELD_MASTER'},'Four distinct shield constructions')
    for p in ['L1/SHAPINGS/SHAPINGS_MASTER.csv','L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json','L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.csv','L2/MAGICAL_IDENTITIES/data/FLIGHT_ALIASES.json','L1/SHAPINGS/RESOLUTION/data/Ranked_Shapings.json','L1/SHAPINGS/COMPLETENESS/data/New_Operations.json']:
        ck(norm(read(p))==norm(old(p)),'Existing catalogue/data unchanged: '+p)
    ck(len(rows(read('L1/SHAPINGS/SHAPINGS_MASTER.csv')))==423 and len(js('L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json'))==124,'Shaping and MI counts unchanged: 423 and 124')
    for p in ['L2/ENCHANTING/02_FOUR_CONFIGURATIONS.md','L2/ENCHANTING/05_GENESIS_COUPLING.md']:
        ck(norm(old(p)).strip() in norm(read(p)),'Complete inherited configurations/coupling retained: '+p)
    for record in js(P+'COVERAGE.json')['checks']:
        ck(all(s in text(record['owner']) for s in record['evidence']),'Reviewed framework coverage: '+record['topic'])
    equipment='\n'.join(text(p) for p in ['L2/EQUIPMENT/README.md','L2/EQUIPMENT/EQUIPMENT_FRAMEWORK.md','L2/EQUIPMENT/data/EQUIPMENT_MASTER.csv'])
    ck(not re.search(r'\b(?:Kaira|illi|City\s*52|City\s*44|ELN|ahm)\b|\b\d+(?:\.\d+)?\s*(?:eln|ELN)\b',equipment),'No downstream currency, prices or narrative in reusable equipment owners')
    expected=set(js(P+'EXPECTED_CHANGES.json')['files']);changed=set(g('diff',*(['--cached'] if a.staged else []),'--name-only',B).decode().splitlines());untracked=set(g('ls-files','--others','--exclude-standard').decode().splitlines());actual=changed if a.staged else changed|untracked
    ck(actual==expected,'Only reviewed equipment changes',**({'unexpected':sorted(actual-expected),'missing':sorted(expected-actual)} if actual!=expected else {}))
    ck(not g('diff','--name-only','--diff-filter=D',B).strip(),'No deletions')
    ck(not any(p.startswith(('provenance/','history/','chat-thread/')) and not p.startswith(P) and p!='provenance/DECISION_LEDGER.md' for p in changed),'All older release provenance unchanged')
    if a.staged:
        for p in expected:ck(norm(read(p))==norm((R/p).read_bytes()),'Index matches reviewed content: '+p)
    files=set(g('ls-files').decode().splitlines())|(set() if a.staged else untracked)
    ck(len({p.casefold() for p in files})==len(files),'No case-insensitive tracked path collisions')
    for p in expected:ck(len(read(p))<100*1024*1024,'Tracked file size: '+p)
    spec=importlib.util.spec_from_file_location('aera_links',R/'provenance/chromatic-denizens-v1.0/validate.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);original=m.anchors;m.anchors=lambda s:original(s)|set(re.findall(r'<a\s+(?:id|name)=[\"\x27]([^\"\x27]+)',s))
    md={p:text(p) for p in files if p.endswith('.md') and (not p.startswith(('provenance/','history/','chat-thread/')) or (p.startswith(P) and '/sources/' not in p))};bad,n=m.links(md,files);ck(not bad,'Local links/anchors: '+str(n),**({'broken':sorted(bad)} if bad else {}))
    for name,r in js(P+'BASELINE_AUDIT.json')['external_repositories_at_upstream_stage'].items():ck(g('rev-parse','HEAD',root=r['root']).decode().strip()==r['head'] and g('status','--porcelain',root=r['root']).decode().strip()==r['status'],'External repository preserved during AERA stage: '+name)
    process=subprocess.run([G,'-C',str(R),'diff','--check',*(['--cached'] if a.staged else [])],env=E,capture_output=True,text=True);ck(process.returncode==0,'Git diff whitespace check',**({'detail':process.stdout+process.stderr} if process.returncode else {}))
except Exception as error:ck(False,'Validation execution',error=repr(error))
failed=[r for r in checks if not r['passed']];report={'result':'FAIL' if failed else 'PASS','baseline':B,'mode':'staged' if a.staged else 'working_tree','checks_run':len(checks),'failed_checks':failed,'equipment_rows':24,'craftsmanship_pairs':10,'shield_variants':4,'shaping_rows':423,'active_MI_records':124,'scope':'Reusable equipment only; no engineering completion or publication claim'}
if a.output:a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(report,ensure_ascii=False,indent=2));sys.exit(bool(failed))
