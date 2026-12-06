"""Current AERA replacement preservation/scope/link audit. Run from any directory.
Use --staged to verify the actual Git index before publication.
"""
from pathlib import Path
import argparse,collections,csv,hashlib,importlib.util,io,json,re,subprocess

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--staged',action='store_true');a=ap.parse_args()
 root=Path(__file__).resolve().parents[2]
 folder=root/'provenance/catalogue-replacement-2026-12-05'
 g='C:/Users/rando/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe'
 def git(*x):return subprocess.check_output([g,*x],cwd=root)
 def textgit(*x):return git(*x).decode('utf-8').strip()
 def sha(b):return hashlib.sha256(b).hexdigest()
 checks=0;fail=[]
 def check(test,label):
  nonlocal checks
  checks+=1
  if not test:fail.append(label)
 e=json.loads((folder/'EXPECTED_CHANGES.json').read_text());base=e['baseline']
 before=set(textgit('ls-tree','-r','--name-only',base).splitlines())
 files=set(git('ls-files','-z',*(() if a.staged else ('--cached','--others','--exclude-standard'))).decode().strip('\0').split('\0'))
 def current(p):return git('show',':'+p) if a.staged else (root/p).read_bytes()
 old={p:git('show',base+':'+p) for p in sorted(before)}
 now={p:current(p) for p in sorted(files)}
 check(before<=files,'No prior file deleted')
 changed=set(textgit('diff',*(['--cached'] if a.staged else []),'--name-only',base).splitlines()) | (files-before)
 check(changed==set(e['files']),'Exact intended changed path scope')
 check(not git('ls-files','-u'),'No unmerged records')
 check(textgit('branch','--show-current')=='main','Target branch main')
 check(textgit('remote','get-url','origin').rstrip('/').removesuffix('.git')=='https://github.com/xApologies/AERA','Target remote AERA')
 check(not any('_inbox' in Path(p).parts or p.startswith('.aera-tmp/') or p.endswith('.zip') for p in changed),'No inbound/archive/scratch staging')
 norm=lambda b:b.replace(b'\r\n',b'\n')
 for p in sorted(before-set(e['files'])):
  check(now[p]==old[p] if a.staged or Path(p).suffix.lower() not in {'.md','.txt','.json','.csv','.py','.yaml','.yml'} else norm(now[p])==norm(old[p]),'Preserved '+p)
 for p in ['CONSTITUTION.md','chat-thread/CHAT_THREAD_CONSTITUTION.md','L2/BIOLOGY/02_SPRITES.md','L0/GENESIS_FIELD.md']:
  check(p not in changed,'Protected owner '+p)
 meta=json.loads(now['provenance/catalogue-replacement-2026-12-05/INTEGRITY.json'])
 check(sha(old['L1/SHAPINGS/SHAPINGS_MASTER.csv'])==meta['retired_catalogue']['sha256'],'Retired catalogue hash')
 for p,v in meta['files'].items():
  b=now['provenance/catalogue-replacement-2026-12-05/sources/'+p]
  check(sha(b)==v['sha256'] and len(b)==v['bytes'],'Exact source '+p)
 check(now['L1/SHAPINGS/SHAPINGS_MASTER.csv']==now['provenance/catalogue-replacement-2026-12-05/sources/SHAPINGS_MASTER.csv'],'Active CSV exact supplied bytes')
 def csvrows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
 oldrows=csvrows(old['L1/SHAPINGS/SHAPINGS_MASTER.csv']);rows=csvrows(now['L1/SHAPINGS/SHAPINGS_MASTER.csv']);cross=csvrows(now['L1/SHAPINGS/LEGACY_ID_CROSSWALK.csv'])
 check(len(cross)==1245 and len({r['legacy_id'] for r in cross})==1245,'One crosswalk disposition per retired ID')
 check({r['legacy_id'] for r in cross}=={r['mk727_card_id'] for r in oldrows},'Complete old ID accounting')
 rowmap={r['id']:r for r in rows};oldmap={r['mk727_card_id']:r for r in oldrows}
 for r in cross:
  check(r['legacy_name']==oldmap[r['legacy_id']]['name'],'Exact legacy name '+r['legacy_id'])
  if r['replacement_id']:
   check(r['replacement_id'] in rowmap and r['replacement_name']==rowmap[r['replacement_id']]['name'],'Resolved mapping '+r['legacy_id'])
  else:check(r['disposition']=='RETIRED_NO_VERIFIED_EQUIVALENT','No guessed mapping '+r['legacy_id'])
 check(sum(bool(r['replacement_id']) for r in cross)==15,'Only fifteen reviewed identity maps')
 for oldid,newid in {'GE-0057':'AERA-S-0034','GE-0537':'AERA-S-0010','GE-0043':'AERA-S-0013','DG-0031':'AERA-S-0188'}.items():
  check(next(r for r in cross if r['legacy_id']==oldid)['replacement_id']==newid,'Author-mandated mapping '+oldid)
 for cls,c,b in [('FOUNDATIONAL','1700','700'),('COMMON_SPECIALIZATION','3100','1200'),('ADVANCED','5700','2200'),('POWERFUL','11000','3700'),('EXCEPTIONAL','17000','5700')]:
  check(any(r['pricing_class']==cls and r['red_base_cost']==c and r['proposed_binding_Red_eln']==b for r in oldrows),'Historical price evidence '+cls)
 check(now['L1/SHAPINGS/CATALOGUE_RULES.md'].decode().startswith(now['provenance/catalogue-replacement-2026-12-05/sources/REALM_AND_RULES.md'].decode().rstrip()),'Complete supplied functional rules retained')
 op=now['provenance/catalogue-replacement-2026-12-05/sources/OPEN.md'].decode().split('\n',1)[1].strip()
 check(op in now['L1/SHAPINGS/AUTHORITY_AND_OPEN.md'].decode(),'All original OPEN qualifications retained')
 spec=importlib.util.spec_from_file_location('frozen_link_tools',root/'provenance/chromatic-denizens-v1.0/validate.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 md={p:b.decode('utf-8-sig') for p,b in now.items() if p.endswith('.md')};oldmd={p:b.decode('utf-8-sig') for p,b in old.items() if p.endswith('.md')}
 oldbroken,_=mod.links(oldmd,before);broken,links=mod.links(md,files)
 check(not broken-oldbroken,'No new broken links: '+repr(sorted(broken-oldbroken)))
 for p in sorted(changed):
  if p in md:
   check('\ufffd' not in md[p] and not re.search(r'^(<<<<<<< |=======\s*$|>>>>>>> )',md[p],re.M),'Encoding/merge markers '+p)
 check(json.loads(now['provenance/catalogue-replacement-2026-12-05/INDEPENDENT_CATALOGUE_VALIDATION.json'])['status']=='PASS','Independent current catalogue validation')
 check(json.loads(now['provenance/catalogue-replacement-2026-12-05/HISTORICAL_TEST_RESULT.json'])['status']=='PASS','Original historical package validator')
 diff=subprocess.run([g,'diff',*(['--cached'] if a.staged else []),'--check'],cwd=root,capture_output=True,text=True)
 check(diff.returncode==0,'Whitespace check '+diff.stdout+diff.stderr)
 out={'status':'FAIL' if fail else 'PASS','mode':'staged' if a.staged else 'working','checks':checks,'failures':fail,'baseline':base,'changed_files':dict(collections.Counter(e['files'].values())),'baseline_files_preserved':len(before),'untouched_baseline_files':len(before-set(e['files'])),'markdown_links_checked':links,'new_broken_links':sorted(broken-oldbroken),'preexisting_broken_links':sorted(oldbroken),'legacy_identities_mapped':15,'retired_without_verified_equivalent':1230,'source_files_verified':5,'protected_resolution_and_constitutions':'UNCHANGED'}
 (folder/'VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(out,indent=2));raise SystemExit(bool(fail))
if __name__=='__main__':main()
