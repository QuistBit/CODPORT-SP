from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0570')
prev=w.parent/'iteration-0569'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0569/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0571' and b['source']['after']['sha256']=='48d3287ec848a17a4930ddd62db040568b06cd93f9c9a8a826c5c7e99efdc8b3'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1939
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit(h+'g_cod1_actor_scripted_controller.inc',
 ("typedef union {GscActorInitReturnRequest init;GscActorControllerRequest step;} C1ControllerRequest;",
  "typedef union {GscActorInitReturnRequest init;GscActorControllerRequest step;} C1ControllerRequest;\ntypedef struct {\n cod1ActorBankOwner_t bank;GscSession*session;GscEntityRef source;int frame;\n uint64_t generation,peer,look,loco;c1XAnimTree_t tree;\n} C1ControllerMap;"),
 (" C1GARecord genericHeaderBefore;",
  " C1ControllerMap map;\n C1GARecord genericHeaderBefore;"),
 ("static int ActorControllerIdentity(const C1ControllerOperation*o){",
  "static int ActorControllerMapCapture(C1ControllerOperation*);\nstatic int ActorControllerMapSame(const C1ControllerOperation*);\nstatic int ActorControllerIdentity(const C1ControllerOperation*o){"),
 ("o->epoch!=cod1EntityEpoch||o->epoch!=cod1GenericEpoch||",
  "o->epoch!=cod1EntityEpoch||\n    (o->map.bank.program?!ActorControllerMapSame(o):o->epoch!=cod1GenericEpoch)||"),
 (" o->busy=1;\n if(!C1ObserveInit(\"ActorControllerCurrent(o)\"",
  " if(!C1ObserveInit(\"ActorControllerMapCapture(o)\",ActorControllerMapCapture(o)))goto fail;\n o->busy=1;\n if(!C1ObserveInit(\"ActorControllerCurrent(o)\""))
edit(h+'g_cod1_actor_face_frame.inc',
 ("static int ActorFaceFrameFence(C1FaceFrameCall *c){",
  "static int ActorControllerMapFrame(const C1FaceFrameCall*);\nstatic int ActorFaceFrameFence(C1FaceFrameCall *c){"),
 ("c->epoch!=cod1EntityEpoch || c->epoch!=cod1GenericEpoch ||",
  "c->epoch!=cod1EntityEpoch ||\n    (c->epoch!=cod1GenericEpoch && !ActorControllerMapFrame(c)) ||"),
 (" ActorXAnimAcceptMetadata(c->tree,c->saved.revision);",
  " if(ActorControllerMapFrame(c))cod1MapTrees.projection[c->lease.actorIndex].record=c->tree->revision;\n else ActorXAnimAcceptMetadata(c->tree,c->saved.revision);"))
edit(h+'g_cod1_actor_scripted_frame.inc',
 (" if(!ActorCurrentRootOrder(map)){free(map);return 0;}",
  " if(cod1GenericMapOwner.program?\n    !C1AGO14_Copy(&cod1GenericSourceOrder,C1GA_COUNT,cod1EntityEpoch,cod1GenericMapOwner.program,\n                  map->first,map->next,map->order,&map->frontier):!ActorCurrentRootOrder(map)){free(map);return 0;}"))
edit(h+'g_cod1_actor_placed_init.inc',
 ("int G_Cod1ActorPlacedMapDataCurrent(const cod1ActorBankOwner_t*b,unsigned declared){",
  "static int ActorPlacedMapDataBound(const cod1ActorBankOwner_t*b,unsigned declared){"),
 ("!cod1PlacedBankBusy&&!cod1GenericOperation.busy&&!cod1GenericEpoch",
  "!cod1PlacedBankBusy&&!cod1GenericEpoch"),
 ("extern GscActorCatalogView G_Cod1MapReceiverView",
  "int G_Cod1ActorPlacedMapDataCurrent(const cod1ActorBankOwner_t*b,unsigned declared){\n return !cod1GenericOperation.busy&&ActorPlacedMapDataBound(b,declared);\n}\nextern GscActorCatalogView G_Cod1MapReceiverView"),
 ("typedef struct {\n cod1ActorRecord_t actor;\n gentity_t entity;\n C1GARecord graph;\n C1ActorLookClock clock;",
  "/* This grant is nested in an actual returned dynamic INIT. The map program\n * is not a legacy catalog receipt; only the one clock-select transaction\n * may use it. The public map lease continues to reject busy frame readers. */\nstatic int ActorControllerMapFrame(const C1FaceFrameCall*c){\n const C1ControllerOperation*o=&cod1ControllerOperation;\n const C1ControllerProviderGate*g=&cod1ControllerProviderGate;\n return c&&c==cod1FaceFrameOperation&&cod1GenericOperation.busy&&!cod1GenericOperation.cancelled&&\n  o->busy&&!o->cancelled&&o->kind==C1CTRL_INIT&&o->map.bank.program&&\n  o->current==ActorSpawnControllerCurrent&&o->context==&cod1SpawnControllerScope&&\n  c->current==ActorControllerCurrent&&c->ctx==o&&c->epoch==o->epoch&&c->now==o->now&&\n  !memcmp(&c->lease,&o->lease,sizeof(o->lease))&&c->tree==cod1GenericActors+o->lease.actorIndex&&\n  !c->frame.selected&&!c->frame.count&&!c->stage.nodes&&!c->xanim&&\n  !g->pending&&g->entered==1&&g->frames==1&&g->parent==C1CP_CLOCK_SELECT&&\n  g->now==o->now&&ActorRefEqual(&g->owner,&o->lease.entity);\n}\nstatic int ActorControllerMapSame(const C1ControllerOperation*o){\n const C1SpawnControllerScope*f=&cod1SpawnControllerScope;\n const C1ControllerMap*m=&o->map;\n const unsigned i=o->lease.actorIndex;\n const C1GARecord*r=cod1GenericActors+i;\n const C1ActorXAnim*x=cod1ActorXAnim+i;\n const cod1ActorRecord_t*a=cod1Actors+i;\n const c1XAnimTree_t*t;\n if(o->kind!=C1CTRL_INIT||o->current!=ActorSpawnControllerCurrent||o->context!=f||\n    !f->active||f->cancelled||!m->session||f->session!=m->session||\n    !m->bank.id||m->bank.id!=f->id||m->bank.program!=f->program||m->bank.epoch!=o->epoch||\n    !ActorRefEqual(&m->source,&f->source)||memcmp(&f->lease,&o->lease,sizeof(o->lease))||\n    f->borrowed!=o->input||o->inputBytes!=sizeof(f->seal)||memcmp(&f->seal,&o->q.init,sizeof(f->seal))||\n    f->run.status!=GSC_ENTITY_ENTRY_RETURNED||!ActorRefEqual(&f->run.entity,&o->lease.entity)||\n    !f->run.task_serial||f->run.task_serial!=f->seal.task_serial||o->now!=f->now||m->frame!=level.framenum||\n    !cod1EntityActive||!ActorPlacedMapDataBound(&m->bank,C1GA_COUNT-1)||\n    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,m->bank.epoch,m->bank.program)||\n    m->peer!=cod1GenericMapPeer||!m->generation||m->generation!=cod1MapTrees.generation||\n    m->look!=cod1GenericLookRevision||m->loco!=cod1LocoResources.revision||\n    cod1GenericOperation.cancelled||cod1NativeAnimEnabled||cod1NativeDObjEnabled||\n    (cod1GenericOperation.busy?!ActorControllerMapFrame(cod1FaceFrameOperation):cod1FaceFrameOperation!=NULL)||\n    cod1MapTrees.poseBusy||cod1MapTrees.closing||cod1MapTrees.moving||cod1MapTrees.deferred[i].used||\n    cod1MapReview||cod1DisplacedReview||cod1ActorLookOperation.busy||!G_Cod1ActorReserveSettled()||\n    a->modelBusy||a->modelMethodBusy||a->dobj.busy||a->spatial.busy||!ActorMapLookModel(&o->lease,a)||\n    !(t=ActorMapTreeForLease(&o->lease))||memcmp(t,&m->tree,sizeof(*t)))return 0;\n return !x->importChecked&&!x->importedRevision&&!x->commandBaseValid&&!x->closureBaseValid&&\n  r->used&&!r->detachedMG&&r->nodes&&r->names&&r->notify&&r->tick==o->now&&\n  !r->notify->nameCount&&!r->notify->serial&&o->treeOwnerIdentity&&\n  o->treeOwnerIdentity==r->notify->ownerIdentity&&o->treeOwnerIdentity==x->identity&&\n  r->revision&&r->revision==cod1MapTrees.projection[i].record&&\n  t->revision&&t->revision==cod1MapTrees.projection[i].tree&&ActorReserveProjection(r);\n}\nstatic int ActorControllerMapCapture(C1ControllerOperation*o){\n const C1SpawnControllerScope*f=&cod1SpawnControllerScope;\n C1ControllerMap*m=&o->map;\n C1MapSetReview check={0};\n int ok;\n if(!cod1GenericMapOwner.program)return !cod1MapTrees.ready;\n if(o->kind!=C1CTRL_INIT||o->context!=f||o->current!=ActorSpawnControllerCurrent||\n    !f->active||f->borrowed!=o->input||!G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1))return 0;\n m->bank=cod1GenericMapOwner;m->session=f->session;m->source=f->source;m->frame=level.framenum;\n m->peer=cod1GenericMapPeer;m->generation=cod1MapTrees.generation;\n m->look=cod1GenericLookRevision;m->loco=cod1LocoResources.revision;\n m->tree=cod1ActorXAnim[o->lease.actorIndex].tree;\n if(!ActorControllerMapSame(o))return 0;\n /* Check the sparse owner against the dense projection, including the\n  * current resources of weighted leaves. Never import or edit a row. */\n check.items=check.local;check.capacity=sizeof(check.local)/sizeof(*check.local);\n ok=C1XAnimStart(&check.tx,&cod1ActorXAnim[o->lease.actorIndex].tree)&&\n    ActorMapReviewRows(&check,&o->genericHeaderBefore,0);\n C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);\n return ok;\n}\ntypedef struct {\n cod1ActorRecord_t actor;\n gentity_t entity;\n C1GARecord graph;\n C1ActorLookClock clock;"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
