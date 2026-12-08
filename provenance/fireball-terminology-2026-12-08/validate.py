"""Focused author-directed terminology and preservation audit; writes only its report."""
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,importlib.util,io,json,os,re,subprocess,sys
sys.dont_write_bytecode=True
ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--git',required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--staged',action='store_true');a=ap.parse_args()
R=a.repo.resolve();P='provenance/fireball-terminology-2026-12-08/';B='13c2b3671eb593a2d7d05a7ca89d4483ae2312b8';W='L1/SHAPINGS/RESEARCH/'
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0');checks=[];fails=[];pat=re.compile(r'\bfire\s*balls?\b',re.I)
def git(*x,root=R):return subprocess.check_output([a.git,*x],cwd=root,env=env)
def b(p):return git('show',':'+p) if a.staged else (R/p).read_bytes()
def txt(p):return b(p).decode('utf-8-sig')
def js(p):return json.loads(b(p))
def old(p):return git('show',B+':'+p)
def rows(data):return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
def ck(ok,label):
 checks.append(label)
 if not ok:fails.append(label)
master='L1/SHAPINGS/SHAPINGS_MASTER.csv';data=b(master);m=rows(data);mm={r['id']:r for r in m}
ck(data==old(master),'Entire 328-row master remains byte-identical: all IDs/ranks/basins/specifications preserved')
ck(not pat.search(data.decode('utf-8-sig')),'No Fireball/Fire Ball occurrence in any master field')
ck(len(m)==len(mm)==328,'328 distinct master identifiers')
ck(mm['AERA-S-0034']['name']=='Fire Orb' and mm['AERA-S-0034']['architecture']=='Orb','Fire Orb distinct canonical ID and architecture')
ck(mm['AERA-S-0035']['name']=='Fire Projectile' and mm['AERA-S-0035']['architecture']=='Projectile','Fire Projectile distinct canonical ID and architecture')
ck(js(P+'CATALOGUE_VALIDATION.json')['status']=='PASS','Existing catalogue validator passed')
recordfile=W+'WORKING_REGISTER_R07.json';cur=js(recordfile);before=json.loads(old(recordfile));by={r['id']:r for r in cur['records']};bm={r['id']:r for r in before['records']}
ck(len(by)==134 and set(by)==set(bm),'All 134 source research IDs retained')
for key,row in by.items():
 if key!='GR-085':ck(row==bm[key],'Unrelated research record unchanged: '+key)
 else:
  ck(all(row[k]==bm[key][k] for k in ['id','name','description','status','r06_record','r06_source','source','source_markdown','source_markdown_heading']),'GR-085 literal source fields and historical predecessor preserved')
  ck(row['disposition']=='INACTIVE_HISTORY' and row['alias_target'] is None and row['standard_catalogue_id'] is None and row['mathematical_gates']==[],'GR-085 inactive history, no active catalogue identity, alias or implementation')
for key,row in by.items():
 if row['disposition']!='INACTIVE_HISTORY':ck(not pat.search(row['name']) and not pat.search(str(row['alias_target'] or '')),'No active research name or formal alias: '+key)
proj=rows(b(W+'ALIASES_AND_DISPOSITIONS.csv'))
ck(len(proj)==134 and len({r['id'] for r in proj})==134,'Complete unique research CSV inventory')
for row in proj:ck(all(row[k]==str(by[row['id']].get(k) or '') for k in row),'CSV and JSON disposition parity: '+row['id'])
oldcross=rows(old('L1/SHAPINGS/LEGACY_ID_CROSSWALK.csv'));newcross=rows(b('L1/SHAPINGS/LEGACY_ID_CROSSWALK.csv'))
ck(len(oldcross)==len(newcross)==1245,'All 1245 historical crosswalk IDs retained')
for before,row in zip(oldcross,newcross):
 if row['legacy_id']=='GE-0057':ck({k:v for k,v in row.items() if k!='scope'}=={k:v for k,v in before.items() if k!='scope'},'GE-0057 crosswalk changes only scope wording')
 else:ck(row==before,'Unrelated legacy crosswalk unchanged: '+row['legacy_id'])
ck(not pat.search(txt('L1/SHAPINGS/LEGACY_ID_CROSSWALK.csv')),'No Fireball formal association in legacy crosswalk')
counts=js(W+'COUNT_RECONCILIATION.json');ck(counts['disposition_counts']==dict(Counter(r['disposition'] for r in by.values())),'Updated current disposition counts match data')
headings=[]
for name in ['SELECTED_RESEARCH.md','CANDIDATE_RESEARCH.md','MODIFIERS.md','MANIFOLD_INTERFERENCE.md']:
 text=txt(W+name);headings+=re.findall(r'^## ((?:GR7?|RH|INT|MOD)-[0-9]+[AB]?)\s',text,re.M)
 ck(not any(pat.search(line) for line in text.splitlines() if line.startswith('## ')),'No Fireball active research heading: '+name)
ck(len(headings)==len(set(headings))==121 and 'GR-085' not in headings,'121 active readings without GR-085')
ck(counts['candidate_reading_records']==73 and counts['disposition_counts']['INACTIVE_HISTORY']==8,'73 candidates and 8 inactive histories')
sup=js(P+'GR_085_SUPERSESSION.json');ck(sup['before']==bm['GR-085'] and sup['after']==by['GR-085'],'Exact before/after supersession evidence')
ck(sup['retired_candidate_reading_verbatim'] in old(W+'CANDIDATE_RESEARCH.md').decode('utf-8'),'Removed candidate block preserved verbatim in new provenance')
term=txt('L1/SHAPINGS/TERMINOLOGY.md');ck('informally describe **Fire Orb (AERA-S-0034)** or **Fire Projectile (AERA-S-0035)**' in term and 'not a formal mapping' in term,'Informal either-operation nickname, no formal or exclusive alias')
ck('Fire Orb (Fireball alias)' not in txt('L1/SHAPINGS/README.md') and 'Fireball colloquial alias.' not in txt('L1/SHAPINGS/CATALOGUE_RULES.md'),'Old formal/exclusive alias wording removed')
basepaths=set(git('ls-tree','-r','--name-only',B).decode().splitlines());paths=set(git('ls-files','-z',*(() if a.staged else ('--cached','--others','--exclude-standard'))).decode().rstrip('\0').split('\0'))
changed=set(git('diff',*(['--cached'] if a.staged else []),B,'--name-only').decode().splitlines())|(paths-basepaths);expected=set(js(P+'EXPECTED_CHANGES.json')['paths'])
ck(changed==expected,'Exact intended file scope');ck(basepaths<=paths,'No prior file deleted')
ck(not git('ls-files','-u'),'No conflicts')
ck(not any(p.startswith(('L0/','examples/','history/','visuals/','L2/BIOLOGY/','_inbox/')) for p in changed),'No mathematics, biological records, examples, history, images or inbox changed')
ck(not any(p.startswith('provenance/') and p in basepaths and p!='provenance/DECISION_LEDGER.md' for p in changed),'All prior provenance and release reports unchanged')
oldledger=old('provenance/DECISION_LEDGER.md').replace(b'\r\n',b'\n').rstrip();ck(b('provenance/DECISION_LEDGER.md').replace(b'\r\n',b'\n').startswith(oldledger),'Decision ledger append-only')
spec=importlib.util.spec_from_file_location('links',R/'provenance/chromatic-denizens-v1.0/validate.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
md={p:txt(p) for p in paths if p.endswith('.md')};selected={p:md[p] for p in expected if p.endswith('.md')};broken,linkcount=mod.links(selected,paths)
prior_md={p:old(p).decode('utf-8-sig') for p in expected&basepaths if p.endswith('.md')};prior_broken,_=mod.links({**md,**prior_md},paths)
ck(not broken-{x for x in prior_broken if x[0] in prior_md},'All new/changed local links and anchors resolve')
inv=js(P+'OCCURRENCE_AUDIT.json')['files'];im={r['path']:r for r in inv}
texttypes={'.md','.txt','.csv','.json','.py','.yaml','.yml'}
for p in paths:
 if p.startswith(P) or Path(p).suffix.lower() not in texttypes:continue
 hits=[{'line':i,'text':line} for i,line in enumerate(txt(p).splitlines(),1) if pat.search(line)]
 if hits:ck(p in im and im[p]['after']==hits,'Every current occurrence audited: '+p)
for name,before in js(P+'READ_ONLY_REPOSITORIES.json').items():
 ck(git('rev-parse','HEAD',root=before['root']).decode().strip()==before['head'],'External HEAD unchanged: '+name)
 ck(git('status','--porcelain',root=before['root']).decode().strip()==before['status'],'External working state unchanged: '+name)
ws=subprocess.run([a.git,'diff',*(['--cached'] if a.staged else []),'--check',B],cwd=R,capture_output=True,text=True,env=env);ck(ws.returncode==0,'Whitespace validation')
result={'status':'FAIL' if fails else 'PASS','checks':len(checks),'failures':fails,'baseline':B,'mode':'staged' if a.staged else 'working tree','catalogue_count':328,'master_sha256':hashlib.sha256(data).hexdigest(),'master_bytes_unchanged':True,'formal_fireball_names_or_aliases':0,'source_record_count':134,'active_research_readings':121,'candidate_readings':73,'inactive_source_records':8,'authored_links_checked':linkcount,'files_added':len(expected-basepaths),'files_modified':len(expected&basepaths),'files_deleted':0,'checked':checks}
a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n');print(json.dumps({k:v for k,v in result.items() if k!='checked'},indent=2));raise SystemExit(bool(fails))
