"""Run the unmodified supplied r09 gate with POSIX inventory-path rendering.
Only str(relative Path) comparisons are adapted for Windows; no assertion changes.
"""
from pathlib import Path
import hashlib,json,sys
package=Path(sys.argv[1]).resolve()
original=(package/'validate_package.py').read_text(encoding='utf-8')
adapted=original
replacements={
"str(p.relative_to(root/'Baseline_r08'))":"p.relative_to(root/'Baseline_r08').as_posix()",
"str(p.relative_to(ov))":"p.relative_to(ov).as_posix()",
"str(f.relative_to(ov))":"f.relative_to(ov).as_posix()",
"str(rel.parent)":"rel.parent.as_posix()",
"str(p.relative_to(root))":"p.relative_to(root).as_posix()",
}
changes=[]
for old,new in replacements.items():
    assert old in adapted,old
    changes.append({'before':old,'after':new,'occurrences':adapted.count(old)})
    adapted=adapted.replace(old,new)
namespace={'__name__':'r09_supplied_validator_windows','__file__':str(package/'validate_package.py')}
exec(compile(adapted,str(package/'validate_package.py'),'exec'),namespace)
result=namespace['validate'](package)
result['execution_compatibility']={'platform':'Windows','original_validator_sha256':hashlib.sha256((package/'validate_package.py').read_bytes()).hexdigest(),'changes':changes,'source_modified':False,'assertions_changed':False}
if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({k:v for k,v in result.items() if k not in {'checks','counts'}},indent=2))
sys.exit(result['result']!='PASS')
