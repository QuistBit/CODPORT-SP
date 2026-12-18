"""Read-only X42 -> sparse historical X45 fields. No live call or reservation."""
import argparse,hashlib,json,re
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
PINS={
 'x42/check.py':'0e83484df016d089a49be56638f5f62d4de9ac89232eabf21133d4344d309925',
 'x42/reasons.json':'3688bd726458a49bc2aa2f64a0738f431c5ab36196a79ab1d5ee1caf7f49bb2e',
 'x42/trace.inc':'a80b8a3b9f22dcb6bf252f36880ec235e903f519cc4bd0e8ac776850826433e8',
 'x42/stage.py':'716a501098ed2c8833687bd8f30a4fd2b82cc190d6040e97385ad6a1cd066de9',
 'x42/receipt.json':'7295dc7658acf4ac49f38310d5766f50d56aef039e46644cf726f18b2f437d0c',
 'x43/phase.h':'ca3c7b4f41c1176bcd482ce1e09efb3aaf5cd99082adb316df7e304db2f4c8fa',
 'x45/first.h':'76f1067d6f23ea7494c0da617246faf6ee43ac21e6e63caed84ee60bca151bf4'}
def sha(data):return hashlib.sha256(data).hexdigest()
def source_sha(data):return sha(data.replace(b'\r\n',b'\n'))
def need(x,message):
 if not x:raise ValueError(message)
def pinned(n):
 p=HERE.parent/n
 b=p.read_bytes()
 need(source_sha(b)==PINS[n],n+' changed')
 return b.decode('utf-8-sig')
texts={n:pinned(n) for n in PINS}
checkpath=HERE.parent/'x42/check.py'
env=dict(__file__=str(checkpath),__name__='x42_checker')
exec(compile(texts['x42/check.py'],str(checkpath),'exec'),env)
x42=SimpleNamespace(**env)
# Read the actual nested field lists so that missing fields cannot disappear.
defs={}
for h in ('x43/phase.h','x45/first.h'):
 text=re.sub(r'/\*.*?\*/','',texts[h],flags=re.S)
 for block,name in re.findall(r'typedef struct\s*\{([^{}]*)\}\s*(X4\w+);',text):
  defs[name]=block
def fields(name,prefix=''):
 for line in defs[name].strip().split(';'):
  if not line.strip():continue
  kind,items=line.split(None,1)
  for item in items.split(','):
   key=prefix+item.strip()
   if kind in defs:yield from fields(kind,key+'.')
   elif kind in ('X43U','uint32_t'):yield key.split('[')[0]
   else:raise ValueError('unknown field '+key)
INPUT=set(fields('X45Input'))
THINK=sorted(f for f in fields('X45Think') if not f.startswith('observed.'))
DIRECT={
 'vm.key.slot':'after.slot','vm.key.allocation':'after.alloc','vm.key.actor':'after.actor',
 'vm.key.epoch':'after.epoch','vm.key.session':'after.session','vm.key.early':'after.early',
 'vm.key.program':'after.program','vm.key.runtime':'after.runtime','vm.key.catalog':'after.catalog',
 'vm.key.treeOwner':'after.identity','vm.key.init':'after.init','vm.key.aux':'after.aux',
 'vm.key.previous':'after.p','vm.key.now':'after.h','vm.key.gameFrame':'after.f',
 'vm.controller':'after.controller','vm.tree':'after.tree','vm.record':'after.record',
 'originEpoch':'start.epoch','originSession':'start.session','outer':'route.outer',
 'recordVisit':'route.record','motionVisit':'route.motion','terminal':'route.terminal',
 'scriptPassed':'route.passed','ai':'route.ai'}
# Derived *only* after X42 checked both rc=1 samples and the M49 route.
# Numbers name first-failure predicates which could not have fired.
PROVED={
 'liveLease':(1,127,144,203,424),'ownerCurrent':(1,130,135,143,144,318,319),
 'projectionCurrent':(1,165,167,507,508),'vm.projectedRecord':('record',167,507),
 'vm.projectedTree':('tree',165,508),'faceIdentity':('identity',143,486,487),
 'enteredMs':('h',212,466),'tick':('h',210,481),'gameFrame':('f',211,482),
 'handler':(2,453),'due':('h',454),'faceFrame':(0,207,475),'done':(0,206,476),
 'open':(0,205,477),'count':(0,208,478),'nextNote':(0,209,479),'poison':(0,140,480),
 'hostNow':(0,331),'logicalMs':(0,325),'bucket':(0,332),'frameOpen':(0,330),
 'frameGeneration':(0,329),'selected':(1,138),'scripted':(1,139),
 'actual':(4,458,459),'critical':(4,456,457),'vm.state':(4,456,457,458,459),
 'vm.selection':(0,213,472),'vm.source':(0,215,471),'resumed4':(0,470),
 'vm.queuedCommand':(0,218,455),'vm.normal':(0,217),'normalEmpty':(1,217,221),
 'prefixUnused':(1,222),'unattached':(1,220),'linked':(1,426),
 'scriptIdle':(1,439,440)}
need(set(DIRECT).isdisjoint(PROVED) and (set(DIRECT)|set(PROVED))<=INPUT,'X45 schema')
need(all(n in x42.CODES for _,*ns in PROVED.values() for n in ns),'reason coverage')
def projection(z):
 r=z['route'];u=z['after']
 need(0<=r['outer']<1024,'contradictory entry')
 need(0<u['slot']<1024 and 0<u['alloc']<2**32 and 0<u['f']<2**31,'invalid game identity')
 for k in ('epoch','session','early','program','runtime','catalog','actor','identity','controller','aux','init','tree','record'):
  need(0<=u[k]<2**64,'outside uint64 '+k)
 need(u['controller']>0,'missing controller revision')
 direct={name:z[group][field] for name,origin in DIRECT.items() for group,field in [origin.split('.')]}
 derived={name:u[v] if isinstance(v,str) else v for name,(v,*codes) in PROVED.items()}
 if r['role']==1:derived['outerGeneration']=u['alloc']
 return direct,derived
class History:
 """For one explicitly scoped launch only. No global command ledger."""
 def __init__(self):
  self.entries={}
 def check(self,launch,view):
  need(isinstance(launch,str) and launch.strip(),'launch scope missing')
  key=(launch,*(view['vm.key.'+k] for k in ('epoch','session','slot','allocation')))
  if key not in self.entries:
   self.entries[key]=view.copy()
   return 'first_evidence_in_scope'
  prior=self.entries[key]
  return 'replayed_evidence' if prior==view else 'conflicting_evidence'
def project(data,slot=178,expected=None,sha256=None,history=None,launch=None):
 digest=sha(data)
 o=dict(sha256=digest,trace='incomplete',history='unknown',direct={},derived={},
        missing_input=sorted(INPUT),missing_think=THINK,think='unobserved',
        previous_main='unknown',activation_repeat='unknown',authorization='none',
        reserved=False,executable=False)
 try:
  need(sha256 is None or sha256.lower()==digest,'SHA256 mismatch')
  lines=data.decode('utf-8','replace').splitlines()
  for line in lines:
   if '[M48]' not in line:continue
   tail=line.split('[M48]',1)[1]
   if str(slot) in re.findall(r'\bslot=(-?\d+)\b',tail):
    for k in ('t','outer','slot','role','serial','status','valid','grant'):
     need(len(re.findall(r'\b'+k+r'=',tail))<=1,'ambiguous M48 '+k)
  z=x42.verify(lines,slot,expected)
  o['x42']=z
  if not z['observed']:
   o['trace']='refused'
   return o
  direct,derived=projection(z)
  if history is not None:
   o['history']=history.check(launch,{**direct,**derived})
   if o['history']!='first_evidence_in_scope':
    o['trace']='suppressed'
    return o
  o.update(trace='partial_input',direct=direct,derived=derived,
           missing_input=sorted(INPUT-set(direct)-set(derived)))
 except ValueError as exc:
  o['error']=str(exc)
  if str(exc)=='duplicate owner visit':o['history']='multiple_visits_in_trace'
 return o
def main():
 p=argparse.ArgumentParser()
 p.add_argument('log',type=Path)
 p.add_argument('--expected',type=int)
 p.add_argument('--slot',type=int,default=178)
 p.add_argument('--sha256')
 p.add_argument('--explain',action='store_true')
 a=p.parse_args()
 result=project(a.log.read_bytes(),a.slot,a.expected,a.sha256)
 if a.explain:
  result['direct_sources']=DIRECT
  result['predicate_sources']={k:{i:x42.CODES[i] for i in v[1:]} for k,v in PROVED.items()}
  if 'outerGeneration' in result['derived']:result['predicate_sources']['outerGeneration']='M47 direct same captured subject and outer'
 print(json.dumps(result,indent=2,ensure_ascii=False))
 return {'partial_input':0,'refused':1,'incomplete':2,'suppressed':3}[result['trace']]
if __name__=='__main__':raise SystemExit(main())
