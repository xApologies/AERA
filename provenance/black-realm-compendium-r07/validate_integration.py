"""Read-only r07 integration validation; only --output is written.
Preserves source authority and checks inventories, parity, links and repository scope.
"""
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,importlib.util,io,json,os,re,subprocess,sys
sys.dont_write_bytecode=True

ap=argparse.ArgumentParser()
ap.add_argument('--repo',type=Path,required=True)
ap.add_argument('--git',required=True)
ap.add_argument('--mk163',type=Path,required=True)
ap.add_argument('--mkultra',type=Path,required=True)
ap.add_argument('--archive',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
ap.add_argument('--staged',action='store_true')
a=ap.parse_args();R=a.repo.resolve();B='870f792d5d90004947acb315db26c091b14ff890'
P='provenance/black-realm-compendium-r07/';S=P+'sources/';W='L1/SHAPINGS/RESEARCH/'
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*args,root=R):return subprocess.check_output([a.git,*args],cwd=root,env=env)
def b(p):return git('show',':'+p) if a.staged else (R/p).read_bytes()
def txt(p):return b(p).decode('utf-8-sig')
def js(p):return json.loads(b(p))
def csvs(p):return list(csv.DictReader(io.StringIO(txt(p))))
def sha(d):return hashlib.sha256(d).hexdigest()
checks=[];fails=[]
def ck(ok,label):
 checks.append(label)
 if not ok:fails.append(label)

source=js(P+'SOURCE_MAP.json')
ck(sha(a.archive.read_bytes())==source['archive_sha256'],'Original inbound ZIP unchanged')
ck(len(source['files'])==43,'All 43 supplied files accounted')
for f in source['files']:
 data=b(f['repository_path']);ck(len(data)==f['bytes'] and sha(data)==f['sha256'],'Exact source bytes: '+f['package_path'])
manifest=js(S+'MANIFEST.json')
ck(len(manifest)==42 and all(sha(b(S+p))==h for p,h in manifest.items()),'All 42 root manifest hashes')
ind=js(P+'INDEPENDENT_SOURCE_AUDIT.json')
ck(all(not x['failures'] for x in ind['manifests']) and len(ind['manifests'])==6,'Six independent cumulative manifest audits passed')
ck(all(x['crc_failure'] is None for x in ind['archives']),'All nested historical archive CRC audits passed')
master=b('L1/SHAPINGS/SHAPINGS_MASTER.csv');rows=csvs('L1/SHAPINGS/SHAPINGS_MASTER.csv')
ck(master==git('show',B+':L1/SHAPINGS/SHAPINGS_MASTER.csv'),'Complete standard master and metadata unchanged')
ck(sha(master)=='6c26f926c5caaf3bab8dee82891060d2cf200c6741a9f918ff2480c402b07832','Expected standard master SHA-256')
ck(hashlib.sha1(b'blob '+str(len(master)).encode()+b'\0'+master).hexdigest()=='690499727edb0b69f48f61059994554151abd888','Exact r05 reference Git blob; no drift')
ck(len(rows)==len({r['id'] for r in rows})==328 and Counter(r['kind'] for r in rows)=={'Individual':218,'Summon':106,'Prime':4},'328 unique standard rows and unchanged kind counts')
ck(js(P+'CATALOGUE_VALIDATION.json')['status']=='PASS','Existing catalogue validator passed')

current=js(W+'WORKING_REGISTER_R07.json');research=current['records']; by={r['id']:r for r in research}
origin=js(S+'Data/Working_Register_r07.json');prior=js(S+'Baseline_r06/Data/Resolution_and_Modifiers_r06.json')
ck(len(research)==len(by)==len(origin)==134,'All 134 research IDs unique')
for r in origin:
 actual=by[r['id']]
 ck(all(actual[k]==v for k,v in r.items()),'Exact r07 fields: '+r['id'])
 ck(actual['rank'] is None and actual['basins'] is None and actual['standard_catalogue_id'] is None and actual['manufacturing_authorization'] is False,'No invented catalogue/manufacture data: '+r['id'])
 ck(len(actual['mathematical_gates'])==(0 if actual['disposition']=='INACTIVE_HISTORY' else 8),'Required gates for retained research; inactive history has no implementation: '+r['id'])
for r in prior:ck(by[r['id']]['r06_record']==r,'Exact predecessor: '+r['id'])
proj=csvs(W+'ALIASES_AND_DISPOSITIONS.csv')
ck(len(proj)==134 and {r['id'] for r in proj}==set(by),'All research CSV disposition IDs accounted')
for r in proj:ck(all(r[k]==str(by[r['id']][k] or '') for k in r),'CSV/JSON projection parity: '+r['id'])
ck(Counter(r['disposition'] for r in research)=={'SELECTED_CONCEPT_OR_BEHAVIOR_MECHANISM_OPEN':34,'REVIEWED_CONCEPT_MECHANISM_OPEN':12,'WORKSHOP_CANDIDATE_OR_PROPOSAL':76,'ALIAS_OR_EXISTING_OPERATION':5,'INACTIVE_HISTORY':7},'Research status counts reconcile')
reading=[]
for name in ['SELECTED_RESEARCH.md','CANDIDATE_RESEARCH.md','MODIFIERS.md','MANIFOLD_INTERFERENCE.md']:
 body=txt(W+name)
 reading.extend(re.findall(r'^## ((?:GR7?|RH|INT|MOD)-[0-9]+[AB]?)\s',body,re.M))
expected_read={r['id'] for r in research if r['disposition'] not in ('INACTIVE_HISTORY','ALIAS_OR_EXISTING_OPERATION')}
ck(len(reading)==len(set(reading))==122 and set(reading)==expected_read,'122 active reading entries exactly once; inactive and aliases excluded')
ck(by['GR-001']['discipline_route']==by['GR-004']['discipline_route']=='Blue / Genesis Expression','Fall and River Blue routing')
ck(all('OPEN' in by[i]['discipline_route'] for i in ['GR-002A','GR-002B','GR-005']),'Orbit and Constellation remain classification-OPEN')
families=js(W+'ELEMENTAL_SHIELDING.json')
ck(len(families)==8 and {r['element'] for r in families if r['review_origin']=='AUTHOR_REQUESTED_REVIEW'}=={'Air','Fire'},'Eight shielding review families, only Air/Fire author-requested')

bio=js('L2/BIOLOGY/BLACK_REALM/data/ORGANISM_REGISTER.json');bm={r['id']:r for r in bio}
oldbio=js(S+'Baseline_r06/Baseline_r05/Data/Organism_Entries_r05.json')
ck(len(bio)==len(bm)==len(oldbio)==97,'All 97 unique biological records')
ck(Counter(r['section'] for r in bio)=={'Flora':48,'Fauna':49},'Biology counts: 48 flora, 49 fauna')
for r in oldbio:ck(all(bm[r['id']][k]==v for k,v in r.items()),'Exact original organism fields: '+r['id'])
ck(csvs('L2/BIOLOGY/BLACK_REALM/data/ORGANISM_INDEX.csv')==bio,'Full biological CSV/JSON parity')
identity=js('L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json');im={r['id']:r for r in identity}
oldmi=[r for r in js(S+'Baseline_r06/Baseline_r05/Data/Magical_Identities_r05.json') if r['id'].startswith('MI-')]
ck(len(identity)==len(im)==130 and len(oldmi)==60,'60 original identities plus 70 candidates')
for r in oldmi:ck(all(im[r['id']][k]==v for k,v in r.items()),'Exact original identity fields: '+r['id'])
for key,name in re.findall(r'^- (MI-\d{3}) (.+)$',txt(S+'Baseline_r06/Magical_Identity_Candidate_Index.md'),re.M):
 ck(im[key]['name']==name and im[key]['description']=='','Exact candidate name, no invented description: '+key)
ck(csvs('L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.csv')==identity,'Full magical identity CSV/JSON parity')
aliases=js('L2/MAGICAL_IDENTITIES/data/FLIGHT_ALIASES.json');rm={r['id']:r for r in rows}
ck({r['id']:r['alias_of'] for r in aliases}=={'MI-035':'AERA-S-0015','MI-036':'AERA-S-0188','MI-037':'AERA-S-0194','MI-038':'AERA-S-0096'},'Four exact flight aliases, no added master rows')
for r in aliases:ck(rm[r['alias_of']]['name']==r['name'],'Flight target name: '+r['id'])
for r in bio+identity:ck((R/r['source_file']).is_file(),'Source reference resolves: '+r['id'])

base_paths=set(git('ls-tree','-r','--name-only',B).decode().splitlines())
changed=set(git('diff',*(['--cached'] if a.staged else []),B,'--name-only').decode().splitlines())
all_paths=set(git('ls-files','-z',*(() if a.staged else ('--cached','--others','--exclude-standard'))).decode().rstrip('\0').split('\0'))
ck({r['repository_path'] for r in source['files']}<=all_paths,'Every original source is tracked or included, not silently ignored')
expected=set(js(P+'EXPECTED_CHANGES.json')['paths'])
actual=changed|(all_paths-base_paths)
ck(base_paths<=all_paths,'No historical tracked file deleted')
ck(actual==expected,'Exact intended changed path scope')
ck(not git('ls-files','-u'),'No merge conflicts')
ck(git('remote','get-url','origin').decode().strip().removesuffix('.git')=='https://github.com/xApologies/AERA','Correct target repository')
protected=[p for p in base_paths if p.startswith(('L0/','examples/','history/','visuals/','chat-thread/')) or (p.startswith('provenance/') and p not in ('provenance/DECISION_LEDGER.md','provenance/SOURCE_REGISTER.md'))]
ck(not set(protected)&changed,'All prior sources, mathematics, visual assets, examples and chat constitution unchanged')
ck(not any(p.startswith('_inbox/') for p in actual),'No inbox content committed')
for p in sorted(changed&base_paths):
 old=git('show',B+':'+p).replace(b'\r\n',b'\n');now=b(p).replace(b'\r\n',b'\n')
 ck(now.startswith(old.rstrip()),'Prior owner content fully preserved, append-only: '+p)
for p in ['L2/BIOLOGY/01_VAELITH.md','L2/BIOLOGY/02_SPRITES.md','L2/BIOLOGY/03_BLACK_SPRITE_CRYSTAL.md','L1/NEUROGENESIS/03_AEN_TRAINING_AND_FATIGUE.md','L1/NEUROGENESIS/05_WHITE_GENESIS_COLLAPSE.md']:
 ck(p not in changed,'Existing biology/aen/Collapse owner unchanged: '+p)

spec=importlib.util.spec_from_file_location('frozen_links',R/'provenance/chromatic-denizens-v1.0/validate.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
md={p:txt(p) for p in all_paths if p.endswith('.md')}; oldmd={p:git('show',B+':'+p).decode('utf-8-sig') for p in changed&base_paths if p.endswith('.md')}
selected={p:t for p,t in md.items() if p in expected and not p.startswith(S)}
broken,links=mod.links(selected,all_paths)
old_broken,_=mod.links({**md,**oldmd},all_paths)
# Inspect only new link defects; historical unchanged docs/sources retain literal evidence.
new_broken=broken-{e for e in old_broken if e[0] in oldmd}
ck(not new_broken,'All new authored links and anchors resolve: '+repr(sorted(new_broken)))
for r in research:
 loc=S+r['source'].split('#')[0]
 ck(r['id'] in {i['id'] for i in js(loc)},'Logical current source selector: '+r['id'])
 ck(r['source_markdown_heading'] in txt(S+r['source_markdown']),'Exact source Markdown heading: '+r['id'])
for name,root in [('MK163',a.mk163),('MK-ULTRA',a.mkultra)]:
 before=js(P+'STARTING_STATE.json')[name]
 ck(git('rev-parse','HEAD',root=root).decode().strip()==before['head'],'Read-only HEAD preserved: '+name)
 ck(git('status','--porcelain',root=root).decode().strip()==before['status'],'Read-only working state preserved: '+name)
for pin in js(P+'READ_ONLY_SOURCE_PINS.json'):
 root=a.mk163 if pin['repo']=='MK163' else a.mkultra
 ck(sha(git('show',pin['commit']+':'+pin['path'],root=root))==pin['sha256'],'Pinned external source hash: '+pin['path'])
white=subprocess.run([a.git,'diff',*(['--cached'] if a.staged else []),'--check',B],cwd=R,capture_output=True,text=True,env=env)
ck(white.returncode==0,'Git whitespace check')
counts=js(P+'CATALOGUE_COUNTS.json')
ck(counts['standard_master_after']==328 and counts['biological_records']==97 and counts['magical_identity_rows']==130 and counts['r07_working_records']==134,'Published count summary matches actual data')
result={'status':'FAIL' if fails else 'PASS','checks':len(checks),'failures':fails,'baseline':B,'mode':'staged index' if a.staged else 'working tree','files_added':len(expected-base_paths),'files_modified':len(expected&base_paths),'files_deleted':0,'authored_links_checked':links,'standard_catalogue':328,'organisms':97,'identity_rows':130,'research_records':134,'source_files':43,'external_repositories':'UNCHANGED','mathematical_closure_claimed':False,'checked':checks}
a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({k:v for k,v in result.items() if k!='checked'},ensure_ascii=False,indent=2))
raise SystemExit(bool(fails))
