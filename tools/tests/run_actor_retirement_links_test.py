"""Exercise the actual release code and placed Actor delete receipt with a dependent peer.
Run in an MSVC x86 developer shell. Each invocation needs a fresh output directory.
"""
from pathlib import Path
import argparse, hashlib, json, os, re, subprocess, sys
if not __debug__:
    raise RuntimeError('Assertions required')
args=argparse.ArgumentParser(description=__doc__)
args.add_argument('--out',type=Path,required=True)
args.add_argument('--asan',action='store_true')
options=args.parse_args()
root=Path(__file__).resolve().parents[2]
out=options.out.resolve()
if not out.is_relative_to(root/'build') or out.exists():
    raise ValueError('Select a new directory within build')
if os.environ.get('VSCMD_ARG_TGT_ARCH')!='x86' or any(os.environ.get(k) for k in ('CL','_CL_','LINK','_LINK_')):
    raise ValueError('Use an unmodified MSVC x86 environment')
out.mkdir(parents=True)
host='src/game/gsc_host/'
inputs={}
def read(k):
    z=(root/k).read_bytes().replace(b'\r\n',b'\n')
    inputs[k]=hashlib.sha256(z).hexdigest()
    return z

def body(src, sig):
    offset=src.index(sig)
    start=src.index('{',offset)
    assert ';' not in src[offset:start], sig
    tokens=re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|[{}]')
    depth=0
    for t in tokens.finditer(src,start):
        depth+=(t[0]=='{')-(t[0]=='}')
        if not depth:
            return src[offset:t.end()]+'\n'
    raise ValueError(sig)


def unit(n):
    return read(host+'g_cod1_'+n+'.inc').decode()
reg=unit('actor_registry')
boot=unit('actor_bootstrap_host')
tx=unit('entity_delete_transaction')
eh=read(host+'g_cod1_entity_host.c').decode()
utils=read('src/game/g_utils.c').decode()
dobj=unit('actor_dobj')
delete=unit('entity_delete')
ai=unit('ai_array_host')
receipts=unit('actor_delete_receipts')
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={}
def emit(name,text):
    data=text.encode()
    (out/name).write_bytes(data)
    pins[name]=sha(data)
def funcs(source,names):
    return '\n'.join(body(source,name+'(') for name in names.split('|'))
emit('g_cod1_entity_host.h',read('src/game/g_cod1_entity_host.h').decode())
emit('pool.inc',reg[:reg.index('static int cod1ActorCriticalBusy;')+len('static int cod1ActorCriticalBusy;')])
emit('entities.inc','\n'.join([
    funcs(eh,'static void EntityError|uint64_t G_Cod1EntityMapEpoch|int G_Cod1EntitySameAllocation|int G_Cod1EntityCapture|static int AmmoCandidateOwned'),
    body(eh,'static int EntityValidate( void'),
    funcs(reg,'static int ActorRefEqual|static inline int ActorOverlap|static int ActorArguments|static int32_t ActorRetirementStamp|static int32_t ActorThreatSigned|static int ActorThreatTimer|static void ActorThreatRelease|static void ActorRetireSentient|static void ActorRetireActor|static void ActorRetireEntity|static int ActorMapAvailable|static int ActorOwnerAllowed|static float ActorFloatFromBits|static void ActorAllocationDefaults|static int ActorPickActor|static int ActorPickSentient|static int ActorReserve|static int ActorLeaseRecordsValid|static int ActorLeaseValid|int G_Cod1ActorLeaseCurrent|int G_Cod1ActorReadLease'),
    funcs(ai,'static int Cod1AiRefEqual|static int Cod1AiOverlap'),
    funcs(dobj,'static int ActorTopologyStageValid|static int ActorDObjStageValid|static int ActorDObjFree|static int ActorDObjFreeOwner'),
    funcs(eh,'static int EntityControlInlineModel|static int EntityVisibilityEligible|static int EntityTriggerOriginEligible'),
    funcs(delete,'static int EntityDeleteTopology|static int EntityDeleteEligible|static int EntityDeleteLease')]))
start=boot.index('static const cod1ActorDeleteOwnerHooks_t deleteOwner=')
emit('owner.inc','\n'.join([
    funcs(boot,'static int Cod1ActorDeleteAuthorized|static int Cod1ActorPrefixOwner|static int Cod1ActorPrefixHeaderCurrent|static int Cod1ActorPrefixCurrent|static int Cod1ActorPrefixAccounting|static int Cod1ActorPrefixCoverage'),
    receipts[:receipts.index('int G_Cod1ActorBootstrapDeleteRead(')],
    boot[start:boot.index(';',start)+1],
    body(unit('training_turret_host'),'static int GscTestReadPlacedRetirement(')]))
emit('transaction.inc',tx)
emit('release.inc',body(eh,'int G_Cod1EntityFree(')+'\n'+body(utils,'void G_FreeEntity('))
emit('fixture.c',read('tools/tests/actor_retirement_links_test.c').decode())
def run(name,cmd):
    result=subprocess.run(cmd,cwd=out,capture_output=True,env=dict(os.environ,TEMP=str(out),TMP=str(out)))
    data=result.stdout+result.stderr
    (out/(name+'.log')).write_bytes(data)
    (out/(name+'.json')).write_text(json.dumps(dict(command=cmd,exit_code=result.returncode,output_sha256=sha(data)),indent=2),encoding='utf-8')
    if result.returncode:
        print(data.decode('utf-8','replace')[-1800:])
        sys.exit(result.returncode)
    return data

flags=['/nologo','/TC','/std:c11','/W3','/WX','/wd4102','/Od','/MT','/MP1','/UNDEBUG','/DCOD1_GSC_TEST_WIP=1']
if options.asan:flags+=['/fsanitize=address','/Zi']
inc=['/I'+str(root/k)for k in (host,'src/game','src/qcommon')]
run('compile',['cl.exe',*flags,*inc,'/sourceDependencies','dependencies.json','/Fe:retire.exe','fixture.c','/link','/STACK:8388608'])
local={}
for name in json.loads((out/'dependencies.json').read_bytes())['Data']['Includes']:
    path=Path(name)
    if path.is_relative_to(out):
        assert sha(path.read_bytes())==pins[path.name]
    elif path.is_relative_to(root/'src'):
        local[path.relative_to(root).as_posix()]=sha(path.read_bytes().replace(b'\r\n',b'\n'))
    else:
        assert 'microsoft visual studio' in name.lower() or 'windows kits' in name.lower(),name
output=run('test',[str(out/'retire.exe')])
assert output.count(b'failure=')==4 and output.count(b'success x86=1 real_free=1 real_commit=1')==1
assert output.count(b'D04 dependent=512 rejected=4 masks=16 expired=1 preserved_geometry=1')==1
assert output.count(b'R204 triggers=2 rejected=34 real_free=1 post_unlink_guards=2')==1
details=dict(inputs=inputs,fragments=pins,headers=local,asan=options.asan,output=sha(output),executable=sha((out/'retire.exe').read_bytes()))
(out/'verified.json').write_text(json.dumps(details,indent=2,sort_keys=True)+'\n',encoding='utf-8')
print(output.decode().strip())
