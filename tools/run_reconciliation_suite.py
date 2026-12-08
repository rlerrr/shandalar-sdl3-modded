"""Run the normal card-suite gates with compressed completed diagnostics.

All run_cases.py arguments are supported. Additional optional arguments:
  --batch-known-assertions   Group pre-existing expected assertions separately.
  --exclude-list FILE       Explicit negative filter, applied after full gates.

Passing/unclassified cases retain fail-fast containment. Unexpected outcomes
still reproduce in isolation. Generated outputs must remain under repo/out.
"""
from pathlib import Path
import gzip,json,shutil,sys,threading
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src/magic/tests/duel'))
import run_cases,batch_cases

if '--help' in sys.argv or '-h' in sys.argv:
 print(__doc__)
 raise SystemExit(run_cases.main())
original_arguments=sys.argv[1:]

excluded=set()
split_known='--batch-known-assertions' in sys.argv
if split_known:sys.argv.remove('--batch-known-assertions')
if '--exclude-list' in sys.argv:
 index=sys.argv.index('--exclude-list');exclude_path=Path(sys.argv[index+1]).resolve()
 assert exclude_path.is_relative_to(ROOT/'out')
 excluded={line.strip()for line in exclude_path.read_text(encoding='utf-8').splitlines()if line.strip()}
 if not excluded:raise ValueError('The explicit exclusion list is empty')
 del sys.argv[index:index+2]
 original_match=run_cases.fnmatch.fnmatchcase
 class Selection:
  @staticmethod
  def fnmatchcase(name,pattern):return name not in excluded and original_match(name,pattern)
 run_cases.fnmatch=Selection

output=Path(sys.argv[sys.argv.index('--output')+1]).resolve()
assert output.is_relative_to(ROOT/'out'),output

def compress(path):
 path=path.resolve();assert path.is_relative_to(output),path
 dest=path.with_suffix(path.suffix+'.gz')
 with path.open('rb')as src,gzip.open(dest,'wb',compresslevel=1)as dst:
  shutil.copyfileobj(src,dst,1024*1024)
 assert dest.is_file()and dest.stat().st_size>0
 path.unlink()
 return dest

original=batch_cases.run_batch
local=threading.local()
launch=batch_cases.child_launch
class ExpectedAssertionCommand(list):
 def __iadd__(self,values):
  return super().__iadd__(['--gtest_fail_fast=0'if v=='--gtest_fail_fast'else v for v in values])
def child_launch(args,output):
 command,env=launch(args,output)
 return (ExpectedAssertionCommand(command)if getattr(local,'expected_assertions',False)else command),env
batch_cases.child_launch=child_launch

def compact_one(args,cases,baseline,unimplemented,batch_index,expected=False):
 local.expected_assertions=expected
 try:results=original(args,cases,baseline,unimplemented,batch_index)
 finally:local.expected_assertions=False
 mapping={}
 # The original runner has completed all retries and classification first.
 for p in output.glob(f'batch-{batch_index:05d}-*'):
  if p.is_file()and p.suffix in {'.log','.jsonl','.cases'}:
   mapping[str(p.resolve())]=str(compress(p))
 def compress_reference(row,key):
  raw=row.get(key)
  if not raw:return
  source=Path(raw)
  if not source.is_file():return
  if raw not in mapping:mapping[raw]=str(compress(source))
  row[key]=mapping[raw]
 for row in results:
  for key in ['log','journal','xml']:
   if row.get(key)in mapping:row[key]=mapping[row[key]]
   elif row['status']!='passed':compress_reference(row,key)
  if row.get('isolated'):
   for key in ['log','journal','xml']:compress_reference(row['isolated'],key)
   isolated_json=output/'isolated'/(row['filter']+'.json')
   if isolated_json.is_file():
    isolated_json.write_text(json.dumps(row['isolated'],indent=2)+'\n',encoding='utf-8')
    compress(isolated_json)
  if row['status']!='passed':
   case_json=output/(row['filter']+'.json')
   case_json.write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
   compress(case_json)
 # Persist complete classified batches so an interrupted large run retains
 # exact outcomes, including isolated confirmation, without repeating cases.
 with gzip.open(output/f'results-{batch_index:05d}.json.gz','wt',encoding='utf-8',compresslevel=1)as stream:
  json.dump(results,stream)

 return results

def compact_batch(args,cases,baseline,unimplemented,batch_index):
 if not split_known:return compact_one(args,cases,baseline,unimplemented,batch_index)
 expected=[];other=[]
 for case in cases:
  record=baseline.get(case['filter'])or unimplemented.get(case['filter'])
  (expected if record and record['kind']=='assertion'else other).append(case)
 results=[]
 # Passing/unclassified cases never follow failed assertions in this mode.
 # Existing crash/timeout handling and isolated anomaly confirmation remain
 # inside the original runner. A known assertion is still classified exactly.
 for group,index,continue_assertions in [(expected,2*batch_index,True),(other,2*batch_index+1,False)]:
  if group:results.extend(compact_one(args,group,baseline,unimplemented,index,continue_assertions))
 return results

batch_cases.run_batch=compact_batch
# Preserve the original summary text while avoiding a large uncompressed disk
# peak; this runs only when the normal runner has finished every selected case.
write_text=Path.write_text
def write_summary(path,data,*args,**kwargs):
 if path.parent.resolve()==output and path.name.startswith('summary-')and path.suffix=='.json':
  encoding=kwargs.get('encoding')or(args[0]if args else 'utf-8')
  with gzip.open(path.with_suffix(path.suffix+'.gz'),'wt',encoding=encoding)as stream:
   stream.write(data)
  return len(data)
 return write_text(path,data,*args,**kwargs)
Path.write_text=write_summary
output.mkdir(parents=True,exist_ok=True)
(output/'workflow.json').write_text(json.dumps({
 'runner':'src/magic/tests/duel/run_cases.py',
 'arguments':original_arguments,
 'separate_expected_assertion_groups':split_known,
 'excluded_filters':sorted(excluded),
 'full_manifest_validation':'unchanged',
 'unexpected_outcomes':'confirmed in isolation by the original runner',
 'summaries':'original JSON text stored as gzip',
},indent=2)+'\n',encoding='utf-8')
result=run_cases.main()
for p in output.glob('summary-*.json'):compress(p)
raise SystemExit(result)
