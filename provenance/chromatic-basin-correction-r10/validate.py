"""Current revised-r10 acceptance gate; historical releases remain pinned.
Usage: python provenance/chromatic-basin-correction-r10/validate.py --repo . [--staged] [--output PATH]
"""
from pathlib import Path
from collections import Counter
from itertools import combinations
import argparse,csv,hashlib,importlib.util,io,json,os,re,shutil,subprocess,sys,tempfile
sys.dont_write_bytecode=True
BASE='d8c89eeac26f6f73553c77367f52607a70ef5ef0';P='provenance/chromatic-basin-correction-r10/';M='L1/SHAPINGS/SHAPINGS_MASTER.csv'
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--staged',action='store_true');ap.add_argument('--output',type=Path);args=ap.parse_args();root=args.repo.resolve()
git=shutil.which('git');win=Path('C:/Users/rando/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe')
if win.exists():git=str(win)
env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};env['GIT_OPTIONAL_LOCKS']='0'
def g(*a,repo=root):return subprocess.check_output([git,'-C',str(repo),*a],env=env)
def batch(refs):
    refs=list(refs)
    if not refs:return {}
    out=subprocess.run([git,'-C',str(root),'cat-file','--batch'],input=('\n'.join(refs)+'\n').encode(),env=env,capture_output=True,check=True).stdout
    result={};offset=0
    for ref in refs:
        end=out.index(b'\n',offset);header=out[offset:end].split();assert len(header)==3,header;size=int(header[2]);offset=end+1;result[ref]=out[offset:offset+size];offset+=size+1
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
checks=[]
def check(ok,name):checks.append({'check':name,'passed':bool(ok)})
def rejects(callback):
    try:callback()
    except (ValueError,TypeError,KeyError):return True
    return False
try:
    source=js(P+'SOURCE_MANIFEST.json');check(len(source['members'])==2 and source['zip_crc_passed'],'Both supplied files and archive CRC recorded')
    for m in source['members']:check(sha(read(m['repository_path']))==m['sha256'] and len(read(m['repository_path']))==m['size_bytes'],'Exact original source bytes: '+m['path'])
    with tempfile.TemporaryDirectory(prefix='aera-r10-schema-') as td:
        temp=Path(td);modulepath=temp/'basin_schema.py';modulepath.write_bytes(read('L1/SHAPINGS/basin_schema.py'));csvpath=temp/'master.csv';csvpath.write_bytes(read(M))
        spec=importlib.util.spec_from_file_location('aera_basin_schema_current',modulepath);schema=importlib.util.module_from_spec(spec);spec.loader.exec_module(schema)
        master=schema.load_catalogue(csvpath)
    baseline=rows(old(M));byid={r['id']:r for r in master};before={r['id']:r for r in baseline};byname={r['name']:r for r in master}
    check(len(master)==423 and Counter(r['kind'] for r in master)=={'Individual':313,'Summon':106,'Prime':4},'423 named rows: 313 Individual / 106 Summon / 4 Prime')
    check(sum(r['discipline']=='Resolution' for r in master)==94,'94 Resolution named rows')
    check(Counter(r['basin_mode'] for r in master)=={'fixed':408,'full-spectrum':9,'dynamic':6},'Mode counts: 408 fixed / 9 full-spectrum / 6 dynamic')
    required=rows(read(P+'sources/changes.csv'));changed={r['id']:r for r in required if r['id']!='NEW'}
    check(len(changed)==9 and set(before)<=set(byid),'All 421 baseline IDs preserved; nine required existing-row corrections')
    protected=('id','name','discipline','kind','architecture','rank','inherent_abilities')
    for r in baseline:
        current=byid[r['id']]
        check(all(current[k]==r[k] for k in protected),'Existing identity, function, discipline, architecture and rank unchanged: '+r['id'])
        if r['id'] not in changed:check(all(current[k]==v for k,v in r.items()),'All original fields unchanged outside correction: '+r['id'])
    for r in required:
        current=byid[r['id']] if r['id']!='NEW' else byname[r['name']]
        check(all(current[k]==r[k] for k in ['name','basin_mode','basin_min','basin_max','basins']),'Explicit revised instruction applied: '+r['name'])
        check(current['basin_count']==('Dynamic' if r['basin_mode']=='dynamic' else '6'),'Legacy basin_count is unambiguous: '+r['name'])
    check(set(byid)-set(before)=={'AERA-S-0422','AERA-S-0423'},'Only explicit Swarm and Veil named rows added')
    motes=byid['AERA-S-0334'];swarm=byid['AERA-S-0422'];veil=byid['AERA-S-0423']
    check(swarm['name']=='Genesis Swarm' and swarm['discipline']=='Resolution' and swarm['kind']=='Individual' and swarm['architecture']=='Collective' and swarm['rank']=='2','Swarm explicit named inclusion with selected classification')
    check(veil['name']=='Genesis Veil' and veil['discipline']=='Resolution' and veil['architecture']=='Fluidic' and veil['rank']=='3','Veil explicit Fluidic rank-3 row')
    check(byid['AERA-S-0340']['name']=='Veiling' and before['AERA-S-0340']=={k:byid['AERA-S-0340'][k] for k in before['AERA-S-0340']},'Veil remains distinct from unchanged optical Veiling AERA-S-0340')
    check(all(not re.search(r'fire\s*ball',r['name'],re.I) for r in master),'No formal Fireball name')
    check(not any(r['name'] in {'Genesis Moths','Saturation','Eruption Garden'} for r in master),'No extra rows for retired Moths, Saturation or Eruption Garden')
    for r in master:
        selections=list(schema.iter_selections(r))
        check(len(selections)==(63 if r['basin_mode']=='dynamic' else 1),'Valid selected-set cardinality: '+r['id'])
        check(all(schema.validate_selection(r,s)==s for s in selections),'All declared selections are valid: '+r['id'])
        check(rejects(lambda:schema.validate_selection(r,[])),'Empty selected set rejected: '+r['id'])
    for r in master:
        if r['basin_mode']!='dynamic':continue
        for n in range(1,7):
            for selection in combinations(schema.COLORS,n):check(schema.validate_selection(r,selection)==selection,'Dynamic subset '+r['id']+':'+','.join(selection))
        for invalid in [['White'],['Black'],['Red','Red'],[*schema.COLORS,'White']]:check(rejects(lambda:schema.validate_selection(r,invalid)),'Invalid/seventh/repeated basin rejected: '+r['id']+repr(invalid))
        for field,value in [('basin_count','6'),('basin_count',6),('basin_min',0),('basin_max',7),('basin_mode','unknown')]:
            bad={**r,field:value};check(rejects(lambda:schema.parse_requirement(bad)),'Malformed dynamic contract rejected: '+r['id']+field+str(value))
    for r in master:
        if r['basin_mode']=='full-spectrum':
            check(r['basins']==';'.join(schema.COLORS) and r['basin_count']==r['basin_min']==r['basin_max']=='6','Mandatory full spectrum exactly six distinct basins: '+r['id'])
            check(rejects(lambda:schema.validate_selection(r,['Red'])),'Full-spectrum singleton rejected: '+r['id'])
    rich=js('L1/SHAPINGS/RESOLUTION/data/Ranked_Shapings.json');check(len(rich)==94 and {r['id'] for r in rich}=={r['id'] for r in master if r['discipline']=='Resolution'},'94 rich Resolution definitions cover current named rows')
    richbyid={r['id']:r for r in rich}
    check(richbyid['AERA-S-0334']['definition']==richbyid['AERA-S-0422']['definition'],'Rich Swarm and Motes definitions share the same function')
    check(swarm['inherent_abilities']==richbyid['AERA-S-0334']['definition'],'Swarm master function uses the preserved Motes definition')
    check(all(richbyid[i]['shared_function_id']=='AERA-S-0334' and richbyid[i]['shared_function_named_rows']==['AERA-S-0334','AERA-S-0422'] for i in ['AERA-S-0334','AERA-S-0422']),'Both names explicitly identify their shared function')
    assignments=js('L1/SHAPINGS/RESOLUTION/data/Basin_Assignments.json');check(set(assignments)==set(richbyid),'Basin assignments use stable master IDs, preserving shared source IDs')
    for r in rich+list(assignments.values())+js('L1/SHAPINGS/COMPLETENESS/data/New_Operations.json'):
        identity=r['id'];check(schema.parse_requirement(r)==schema.parse_requirement(byid[identity]),'Active rich basin requirement equals master: '+identity)
    originalrich=json.loads(old('L1/SHAPINGS/RESOLUTION/data/Ranked_Shapings.json'))
    for r in originalrich:check(all(richbyid[r['id']].get(k)==r.get(k) for k in ['id','name','discipline','kind','architecture','rank','definition']),'Existing rich function/rank retained: '+r['id'])
    research='L1/SHAPINGS/RESEARCH/WORKING_REGISTER_R07.json';now={r['id']:r for r in js(research)['records']};earlier=json.loads(old(research))['records']
    check(len(now)==134,'Named source universe remains 134 records')
    for r in earlier:check(all(now[r['id']].get(k)==r.get(k) for k in ['id','name','description','status','r06_record','r07_integration_history','r08_disposition_record']),'Original named evidence retained: '+r['id'])
    named=js('L1/SHAPINGS/COMPLETENESS/data/Named_Source_Reconciliation.json');namedbyid={r['source_id']:r for r in named}
    check(set(namedbyid['GR-024']['target_master_ids'])=={'AERA-S-0334','AERA-S-0422'},'One GR-024 source maps to both explicit shared-function names')
    check(namedbyid['GR-006']['target_master_ids']==['AERA-S-0423'],'GR-006 maps to explicit Veil')
    for sid,target in [('GR-080','AERA-S-0355'),('GR7-017','AERA-S-0355'),('GR7-014','AERA-S-0335')]:check(namedbyid[sid]['target_master_ids']==[target],'Alias/application inheritance target: '+sid)
    check(Counter(r['disposition'] for r in named)=={'canonical_shaping':71,'application':25,'modifier':12,'alias':9,'rejected':7,'explicitly_deferred':8,'non_shaping_system':2},'Current 134-source disposition counts reconcile')
    bio='L2/BIOLOGY/BLACK_REALM/data/ORGANISM_REGISTER.json';nowbio={r['id']:r for r in js(bio)};oldbio=json.loads(old(bio))
    for r in oldbio:check(all(nowbio[r['id']].get(k)==r.get(k) for k in ['id','name','behavior','status'] if k in r),'Original organism behavior and evidence retained: '+r['id'])
    for r in oldbio:check(all(nowbio[r['id']].get(k)==v for k,v in r.items()),'All original organism fields retained: '+r['id'])
    consumers=[('L1/SHAPINGS/COMPLETENESS/data/Named_Source_Reconciliation.json','target_basin_requirements',None),('L1/SHAPINGS/COMPLETENESS/data/Biological_Capability_Crosswalk.json','target_basin_requirements',None),(research,'catalogue_target_requirements','records'),(bio,'current_catalogue_links',None)]
    for path,key,container in consumers:
        records=js(path);records=records[container] if container else records
        for r in records:
            targets=r[key];identity=r.get('source_id',r.get('id'))
            if 'target_master_ids' in r:check([t['id'] for t in targets]==r['target_master_ids'],'Complete current requirement targets: '+path+':'+identity)
            if 'catalogue_targets' in r:check([t['id'] for t in targets]==r['catalogue_targets'],'Complete research requirement targets: '+identity)
            for target in targets:
                expected=byid[target['id']]
                check(schema.parse_requirement(target)==schema.parse_requirement(expected) and all(str(target[k])==expected[k] for k in ['id','name','discipline','kind','architecture','rank']),'Consumer matches master identity and requirement: '+path+':'+identity+':'+target['id'])
        if path!=bio:
            previous=json.loads(old(path));previous=previous[container] if container else previous
            currentbyid={r.get('source_id',r.get('id')):r for r in records}
            for r in previous:check(currentbyid[r.get('source_id',r.get('id'))]['r09_record_history']==r,'Complete original consumer record preserved: '+path+':'+str(r.get('source_id',r.get('id'))))
    csvconsumers=[('L1/SHAPINGS/RESEARCH/SOURCE_TO_MASTER_CROSSWALK.csv','target_basin_requirements'),('L1/SHAPINGS/RESEARCH/ALIASES_AND_DISPOSITIONS.csv','catalogue_target_requirements'),('L1/SHAPINGS/RESEARCH/NAME_ALIASES_AND_APPLICATIONS.csv','target_basin_requirements'),('L2/BIOLOGY/BLACK_REALM/data/ORGANISM_INDEX.csv','current_catalogue_links')]
    for path,key in csvconsumers:
        for r in rows(read(path)):
            for target in json.loads(r[key] or '[]'):check(schema.parse_requirement(target)==schema.parse_requirement(byid[target['id']]),'CSV target requirement matches master: '+path+':'+target['id'])
    for r in rows(read('L1/SHAPINGS/RESOLUTION/data/Ranked_Shapings.csv')):check(schema.parse_requirement(r)==schema.parse_requirement(byid[r['id']]) and r['definition']==richbyid[r['id']]['definition'],'Resolution CSV matches master and full definition: '+r['id'])
    counts=js('L1/SHAPINGS/COMPLETENESS/data/Catalogue_Counts.json')
    check(counts['expected_master_sha256_after']==sha(read(M)) and counts['named_master_row_count']==len(master) and counts['basin_mode_counts']==dict(Counter(r['basin_mode'] for r in master)) and counts['distinct_function_groups_after']==len(master)-1,'Computed count owner and master hash reconcile')
    check(old('CONSTITUTION.md').decode().split('## I.')[0].replace('\r\n','\n')==read('CONSTITUTION.md').decode().split('## I.')[0].replace('\r\n','\n'),'Constitution A-H preserved exactly')
    for p in basefiles:
        if p.startswith('provenance/') and p!='provenance/DECISION_LEDGER.md':check(read(p).replace(b'\r\n',b'\n')==old(p).replace(b'\r\n',b'\n'),'Historical provenance/validator preserved: '+p)
    for p in ['L0/CHROMATIC_EXISTENCE.md','L1/SHAPINGS/RESOLUTION/data/Resolution_Architecture_Progressions.json','L1/SHAPINGS/RESOLUTION/data/Resolution_Architecture_Progressions.csv','L1/SHAPINGS/LEGACY_ID_CROSSWALK.csv','L2/MAGICAL_IDENTITIES/data/MAGICAL_IDENTITIES.json']:
        check(read(p).replace(b'\r\n',b'\n')==old(p).replace(b'\r\n',b'\n'),'Protected unchanged owner: '+p)
    spec=importlib.util.spec_from_file_location('aera_link_check',root/'provenance/chromatic-denizens-v1.0/validate.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);anchors=module.anchors;module.anchors=lambda text:anchors(text)|set(re.findall(r'<a\s+(?:id|name)=[\"\x27]([^\"\x27]+)',text))
    md={p:read(p).decode('utf-8-sig') for p in files if p.endswith('.md') and not p.startswith(('provenance/','history/','chat-thread/'))};md.update({p:read(p).decode('utf-8-sig') for p in files if p.startswith(P) and p.endswith('.md') and '/sources/' not in p})
    broken,nlinks=module.links(md,files);check(not broken,'Active links and heading anchors: '+str(nlinks))
    if broken:checks[-1]['broken']=sorted(broken)
    expected=set(js(P+'EXPECTED_CHANGES.json')['files']);actual=set(g('diff','--name-only',BASE).decode().splitlines())|set(g('ls-files','--others','--exclude-standard').decode().splitlines())
    if args.staged:actual=set(g('diff','--cached','--name-only',BASE).decode().splitlines())
    check(actual==expected,'Only reviewed r10 files changed');check(not g('diff','--name-only','--diff-filter=D',BASE).strip(),'No deletions')
    if args.staged:
        for p in expected:check(read(p).replace(b'\r\n',b'\n')==(root/p).read_bytes().replace(b'\r\n',b'\n'),'Index matches reviewed content: '+p)
    for name,r in js(P+'READ_ONLY_REPOSITORIES.json').items():
        if Path(r['root']).exists():check(g('rev-parse','HEAD',repo=r['root']).decode().strip()==r['head'] and g('status','--porcelain',repo=r['root']).decode().strip()==r['status'],'External repository unchanged: '+name)
    proc=subprocess.run([git,'-C',str(root),'diff','--check',*(['--cached'] if args.staged else [])],env=env,capture_output=True,text=True);check(proc.returncode==0,'Git whitespace validation')
    if proc.returncode:checks[-1]['details']=proc.stdout+proc.stderr
except Exception as error:checks.append({'check':'Validation execution','passed':False,'error':repr(error)})
failed=[r for r in checks if not r['passed']];report={'revision':'r10 revised','baseline':BASE,'mode':'staged' if args.staged else 'working_tree','result':'FAIL' if failed else 'PASS','checks_run':len(checks),'failed_checks':failed,'named_rows':423,'declared_function_groups_after_shared_Motes_Swarm_pair':422,'kinds':{'Individual':313,'Summon':106,'Prime':4},'basin_modes':{'fixed':408,'full-spectrum':9,'dynamic':6},'scope':'Actual schema, all dynamic subsets, source preservation and consumer coverage; not engineering closure or publication proof'}
if args.output:args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(report,ensure_ascii=False,indent=2));sys.exit(bool(failed))
