"""Join the compiled map catalog to the existing Actor resource builder."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0426')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0425/candidate-src'
stage=w/'candidate-src'
game=Path('src')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        if x not in data:
            import re
            hits=re.findall(rb'\r?\n'.join(re.escape(part) for part in before.encode().split(b'\n')),data)
            assert len(hits)==1,(p,before[:60])
            x=hits[0]
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    if __name__=='verify':assert (stage/p).read_bytes()==data,p
    else:(stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='0910ff00862d7b62b5ce7e268b7cb5eaea8dceb92779b19c73137248a7cda39e'
if __name__=='verify':assert stage.is_dir()
elif not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
v='game/cod1_gsc/'
h='game/gsc_host/'
def body(name,a,b):
    s=(base/game/name).read_text(encoding="utf-8")
    n=s.index(a)
    return s[n:s.index(b,n)].rstrip()
tag='uint64_t gsc_session_prepared_program_identity(const GscSession *,uint64_t);'
apply(v+'gsc_session.h',[(tag,tag+'''
/* Data-only synchronous snapshot. Free only with gsc_session_free_actor_catalog_copy. */
int gsc_session_prepared_actor_catalog_current(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,size_t);
GscAnimationCatalogEntry *gsc_session_copy_prepared_actor_catalog(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,size_t);
void gsc_session_free_actor_catalog_copy(GscAnimationCatalogEntry*);''')])
tag='static int session_select_copied_animation_namespace('
apply(v+'gsc_session_animation_namespace.inc',[(tag,read('session.inc')+'\n'+tag)])
tag='int G_Cod1ActorPlacedCurrentResourcesLoad(void);'
apply('game/g_cod1_actor_bootstrap.h',[(tag,tag+'''
typedef struct {uint64_t epoch,early,id,program;} cod1ActorBankOwner_t;
int G_Cod1GscPreparedBankLive(const cod1ActorBankOwner_t*);
int G_Cod1GscPreparedBankCurrent(const cod1ActorBankOwner_t*,size_t);
GscAnimationCatalogEntry *G_Cod1GscPreparedBankCopy(const cod1ActorBankOwner_t*,size_t);
int G_Cod1ActorPlacedMapResourcesLoad(const cod1ActorBankOwner_t*);''')])
tag='int G_Cod1GscTestPreparePlacedResources(void){'
apply(h+'g_cod1_gsc_test.c',[(tag,read('bridge.inc')+'\n'+tag),('G_Cod1ActorPlacedCurrentResourcesLoad()&&GscTestEarlyCurrent()', 'GscLoadPlacedBanks()&&GscTestEarlyCurrent()')])
name=h+'g_cod1_turret_animation_bank.inc'
tag='static int TurretBankRead('
apply(name,[(tag,'static int ActorPlacedFileCurrent(void);\n'+tag),
 ('if(bytes<9||bytes>(int)C1AR14_CLIP_LIMIT||!file||epoch!=cod1EntityEpoch||!level.spawning)', 'if(bytes<9||bytes>(int)C1AR14_CLIP_LIMIT||!file||epoch!=cod1EntityEpoch||!level.spawning||!ActorPlacedFileCurrent())'),
 ('if(epoch==cod1EntityEpoch&&level.spawning&&cod1EntityActive)ok=C1AB14_DecodePair', 'if(epoch==cod1EntityEpoch&&level.spawning&&cod1EntityActive&&ActorPlacedFileCurrent())ok=C1AB14_DecodePair')])
name=h+'g_cod1_actor_generic_host.inc'
tag='static uint64_t cod1GenericEpoch,cod1GenericReceipt,cod1GenericNotifyIdentity;'
reset='cod1GenericEpoch=cod1GenericReceipt=0;'
guard='ActorOverlap(p,n,&cod1GenericEpoch,sizeof(cod1GenericEpoch))||'
apply(name,[(tag,tag+'''
static cod1ActorBankOwner_t cod1GenericMapOwner;
static int cod1PlacedBankBusy;
/* A VFS callback can retire the Session within one load stage. This cheap
 * observation never calls the VFS or a map certificate recursively. */
static int ActorPlacedFileCurrent(void){
 return !cod1PlacedBankBusy||(cod1GenericMapOwner.program&&!cod1TurretAnimationReceipt&&
  cod1GenericMapOwner.epoch==cod1EntityEpoch&&G_Cod1GscPreparedBankLive(&cod1GenericMapOwner));
}'''),
 (reset,reset+'\n memset(&cod1GenericMapOwner,0,sizeof(cod1GenericMapOwner));'),
 (guard,guard+'''
    ActorOverlap(p,n,&cod1GenericMapOwner,sizeof(cod1GenericMapOwner))||
    ActorOverlap(p,n,&cod1PlacedBankBusy,sizeof(cod1PlacedBankBusy))||'''),
 (body(name,'static int ActorGenericBuild(void) {','static int ActorGenericFresh('),read('builder.inc'))])
name=h+'g_cod1_actor_locomotion_resources.inc'
apply(name,[('static int ActorLocomotionLoad(void){','static int ActorLocomotionLoad(const cod1ActorBankOwner_t*b){'),
 ('if(ActorLocomotionReady(epoch))return 1;', 'if(b?(ActorGenericMapMatches(b)&&r->epoch==epoch&&!r->busy):ActorLocomotionReady(epoch))return 1;'),
 ('!ActorGenericBuild()||!ActorRestCatalog()', '!ActorGenericBuildFrom(b)||!ActorRestCatalog()')])
name=h+'g_cod1_actor_placed_init.inc'
apply(name,[(body(name,'/* A placed actor','int G_Cod1ActorPlacedInitReturn('),read('placed.inc'))])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
