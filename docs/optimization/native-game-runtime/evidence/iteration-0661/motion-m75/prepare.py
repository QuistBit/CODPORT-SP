"""Materialize only private fixture includes. No tree writes in source or iteration."""
import contextlib, hashlib, io, json, runpy, sys
from pathlib import Path

here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
if not __debug__ or not out.is_relative_to((Path.cwd()/'build/worker').resolve()):
    raise ValueError('require assertions and private worker output')
out.mkdir(parents=True,exist_ok=False)
with contextlib.redirect_stdout(io.StringIO()):
    prior=runpy.run_path(str(here.parent/'motion-m74'/'audit.py'))
read=prior['read']
body=prior['body']
host=prior['host']
def unit(n):
    return read(host+'g_cod1_'+n+'.inc').decode()
reg=unit('actor_registry')
boot=prior['boot']
tx=prior['tx']
eh=read(host+'g_cod1_entity_host.c').decode()
utils=read('src/game/g_utils.c').decode()
dobj=unit('actor_dobj')
delete=unit('entity_delete')
ai=unit('ai_array_host')
receipts=prior['receipts']
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={}
def emit(name,text):
    data=text.encode()
    (out/name).write_bytes(data)
    pins[name]=sha(data)
def funcs(source,names):
    return '\n'.join(body(source,name+'(') for name in names.split('|'))
emit('g_cod1_entity_host.h',prior['after']['src/game/g_cod1_entity_host.h'].decode())
emit('pool.inc',reg[:reg.index('static int cod1ActorCriticalBusy;')+len('static int cod1ActorCriticalBusy;')])
emit('entities.inc','\n'.join([
    funcs(eh,'static void EntityError|uint64_t G_Cod1EntityMapEpoch|int G_Cod1EntitySameAllocation|int G_Cod1EntityCapture|static int AmmoCandidateOwned'),
    body(eh,'static int EntityValidate( void'),
    funcs(reg,'static int ActorRefEqual|static inline int ActorOverlap|static int ActorArguments|static int32_t ActorRetirementStamp|static void ActorRetireSentient|static void ActorRetireActor|static void ActorRetireEntity|static int ActorMapAvailable|static int ActorOwnerAllowed|static float ActorFloatFromBits|static void ActorAllocationDefaults|static int ActorPickActor|static int ActorPickSentient|static int ActorReserve|static int ActorLeaseRecordsValid|static int ActorLeaseValid|int G_Cod1ActorLeaseCurrent|int G_Cod1ActorReadLease'),
    funcs(ai,'static int Cod1AiRefEqual|static int Cod1AiOverlap'),
    funcs(dobj,'static int ActorTopologyStageValid|static int ActorDObjStageValid|static int ActorDObjFree|static int ActorDObjFreeOwner'),
    funcs(delete,'static int EntityDeleteEligible|static int EntityDeleteLease')]))
start=boot.index('static const cod1ActorDeleteOwnerHooks_t deleteOwner=')
emit('owner.inc','\n'.join([
    funcs(boot,'static int Cod1ActorDeleteAuthorized|static int Cod1ActorPrefixOwner|static int Cod1ActorPrefixHeaderCurrent|static int Cod1ActorPrefixCurrent|static int Cod1ActorPrefixAccounting|static int Cod1ActorPrefixCoverage'),
    receipts[:receipts.index('int G_Cod1ActorBootstrapDeleteRead(')],
    boot[start:boot.index(';',start)+1],
    body(prior['selector'],'static int GscTestReadPlacedRetirement(')]))
emit('transaction.inc',tx)
emit('release.inc',body(eh,'int G_Cod1EntityFree(')+'\n'+body(utils,'void G_FreeEntity('))
emit('fixture.c',(here/'fixture.c').read_text(encoding='utf8'))
(out/'sources.json').write_text(json.dumps(dict(parent=prior['parent'],inputs=prior['inputs'],fragments=pins),
                             indent=2,sort_keys=True),encoding='utf8')
print(pins)
