/* Production entity host and callbacks, controlled early map and selection. */
#define G_Cod1MapPrefixView LocalPrefixView
#define gsc_session_spawn_issued_owner_program ProbeIssued
#define G_Cod1SpawnerIntakeIdentity ProbeIntake
#define G_Cod1MapReceiverView ObserveView
#define G_Cod1GscPreparedActorLeaves ProbeLeaves
#define G_Cod1GscPreparedBankLive ProbeBankLive
#define G_Cod1GscPreparedBankCurrent ProbeBankCurrent
#define G_Cod1GscPreparedBankCopy ProbeBankCopy
#define G_Cod1GscFeature47 ProbeFeature
#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
#include "filesystem.inc"
qboolean ProbeMapEntities(void){return qtrue;}
static struct {uint64_t id,epoch,receipt;int prepared,cancelled,attempted,consumed;} gscTestEarlyProgram;
static int gscVehicleFramesSelected,gscTestPreparingEarly,gscTestStopRequested;
static GscSession *gscTestSession;
static uint64_t gscTestId;
int MapCurrent(uint64_t);
#define GscCampaignProgramCurrent MapCurrent
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ObserveView
#include "bridge.inc"
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ProbeMapReceiverView
static cod1ActorLease_t lease;
static cod1ActorBankOwner_t bank;
static GscActorCatalogView ready;
int validations,accepted,invokes,injected,mode;
extern int wide,fault,variant,placedFlow;
int startNow(void);
void beginRow(cod1ActorLease_t);
void endRow(void);
static int installed,observed,expired,rejected,withModel,lookCount,visited;
static int(*oldCurrent)(void*);
static void*oldCtx;
static const GscActorLookRequest*borrow;
static const uint16_t*slots;
static uint64_t identity;
static const void*storage;
static void checkCallback(int(*cur)(void*),void*p){
    assert(cur&&cur(p)==1&&p);
    if(oldCurrent){assert(oldCtx!=p&&!oldCurrent(oldCtx));++expired;}
    oldCurrent=cur;oldCtx=p;
}
static void modelSetup(void){
    cod1ActorRecord_t*a=cod1Actors;
    cod1ActorModelRegistration_t*reg=&a->assignedModel.registration;
    cod1ActorRegisteredModel_t*saved=cod1ActorRegisteredModels+5;
    withModel=variant%2||variant==22;
    assert(!a->dobj.present&&!reg->modelIndex&&!a->registeredAttachments.count);
    if(!withModel)return;
    /* Controlled local post-build state. No engine model or renderer. */
    a->dobj.present=1;a->dobj.summary.version=COD1_DOBJ_VERSION;
    a->dobj.summary.bytes=sizeof(a->dobj.summary);a->dobj.summary.modelCount=1;
    a->dobj.summary.topologySerial=81;a->dobj.summary.boneCount=9;
    a->assignedModel.topology=a->dobj.summary;
    reg->lease=lease;reg->modelIndex=5;
    strcpy(reg->nativeName,"xmodel/test_head");
    memset(saved,0,sizeof(*saved));saved->epoch=lease.entity.epoch;
    strcpy(saved->name,reg->nativeName);saved->resource=reg->resource;
    a->modelComposition.descriptorCount=1;
    strcpy(a->modelComposition.descriptors[0].model,reg->nativeName);
    a->spatial.linked=g_entities[144].r.linked=1;
    assert(ActorMapLookModel(&lease,a));
    if(fault==9)++a->dobj.summary.topologySerial;
    if(fault==10)++reg->lease.serial;
    if(fault==11)++saved->epoch;
    assert(ActorMapLookModel(&lease,a)==(fault<9||fault>11));
}
static void modelClear(void){
    if(!withModel)return;
    memset(&cod1Actors->dobj,0,sizeof(cod1Actors->dobj));
    memset(&cod1Actors->modelComposition,0,sizeof(cod1Actors->modelComposition));
    memset(&cod1Actors->assignedModel,0,sizeof(cod1Actors->assignedModel));
    memset(cod1ActorRegisteredModels+5,0,sizeof(*cod1ActorRegisteredModels));
    cod1Actors->spatial.linked=g_entities[144].r.linked=0;
}
void map_observe(void){
    if(!cod1MapReview||visited)return;
    assert(cod1GenericOperation.busy&&ActorGenericPrivate(cod1MapReview,sizeof(*cod1MapReview)));
    assert(ActorGenericPrivate(cod1MapReview->snapshot,cod1MapReview->snapshotBytes));
    assert(cod1MapReview->tx.tree==&cod1ActorXAnim->tree);
    if(!cod1MapReview->tx.count)assert(fault==5&&!(invokes%2));
    visited=1;++observed;
    if(fault<12||fault==16||((fault==13||fault==14)&&invokes==1))return;
    assert(!injected++&&borrow&&cod1ActorLookOperation.busy);
    switch(fault){
    case 12:++cod1ActorRegisteredModels[5].epoch;break;
    case 13:++cod1GenericActors->revision;break;
    case 14:++cod1ActorLookClocks->tick;break;
    case 15:++((GscActorLookRequest*)borrow)->animation[2].ordinal;break;
    case 17:cod1ActorLookOperation.cancelled=1;break;
    case 18:assert(G_Cod1ActorRelease(&lease,NULL,0));break;
    case 19:++cod1Actors->dobj.summary.topologySerial;cod1Actors->assignedModel.topology=cod1Actors->dobj.summary;break;
    default:abort();
    }
}
static void check_projection_at(int tick){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*o=cod1ActorXAnim;
    c1XAnimTree_t*t=&o->tree;
    unsigned count=0;
    assert(t->slots==slots&&!o->importChecked&&!o->importedRevision&&!o->closureBaseValid&&!o->commandBaseValid);
    assert(!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled&&!cod1GenericReceipt&&!cod1GenericEpoch);
    assert(!cod1MapReview&&!cod1GenericOperation.busy);
    if(!r->used){
        assert(!o->identity&&!t->live&&!r->nodes&&!r->notify&&!r->names);
        assert(!cod1MapTrees.projection[0].record&&!cod1MapTrees.projection[0].tree);
    }else{
        assert(r->revision==installed+1&&r->runtime==ready.instance&&r->catalog==ready.space&&r->tick==tick);
        assert(cod1MapTrees.projection[0].record==r->revision&&cod1MapTrees.projection[0].tree==t->revision);
        assert(!memcmp(&r->lease,&lease,sizeof(lease))&&o->identity==identity&&r->notify->ownerIdentity==identity);
        assert(storage==r->nodes&&!r->notify->nameCount&&!r->notify->serial);
    }
    for(unsigned n=0;n<C1GA_COUNT;n++){
        const c1XAnimRow_t*row=C1XAnimGet(t,n);
        if(row){
            assert(r->used&&row->ordinal==n&&row->generation&&row->slot==t->slots[n]);
            assert(!memcmp(&row->server,r->nodes+n,sizeof(row->server)));
            assert(!memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag)));
            assert(!row->client.currentWeight&&!row->client.goalWeight&&!row->registrationGeneration);
            ++count;
        }else if(r->used){
            c1atl14Node_t fresh={0};fresh.rate=1;
            assert(!memcmp(&fresh,r->nodes+n,sizeof(fresh))&&r->notify->flags[n].cursor==-1);
        }
        if(r->used)assert(!r->notify->flags[n].token&&!r->notify->generation[n]&&
                          !r->notify->pending[n]&&!r->notify->pendingTick[n]);
    }
    assert(count==t->live);
}
static unsigned as_bits(float x){unsigned bits;memcpy(&bits,&x,4);return bits;}
static void load_test(cod1ActorBankOwner_t*b){
    ActorPoolReset();cod1EntityReady=0;
    level.time=startNow();level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1ActorSerial=44;cod1EntityGeneration[144]=3;
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    g_entities[144].r.svFlags=SVF_NOCLIENT;
    assert(G_Cod1ActorPlacedMapResourcesLoad(b));
    GscEntityRef e={77,144,3};
    assert(G_Cod1ActorReserve(&e,&lease,NULL,0)&&lease.serial==45&&!lease.actorIndex);
    assert(ActorMapTreeForLease(&lease)==&cod1ActorXAnim[0].tree);
}
void publish(GscSession*s,uint64_t id,GscActorCatalogView v){
    cod1ActorBankOwner_t b={77,37,id,v.program};
    gscTestEarlyProgram.consumed=0;
    gscTestSession=s;gscTestId=id;
    gscTestEarlyProgram.id=id;gscTestEarlyProgram.epoch=77;gscTestEarlyProgram.receipt=37;
    gscTestEarlyProgram.attempted=gscTestEarlyProgram.prepared=gscVehicleFramesSelected=1;
    level.spawning=qtrue;cod1EntityActive=1;cod1EntityEpoch=77;
    assert(!cod1GenericMapOwner.program&&G_Cod1GscPreparedBankLive(&b));
    dllEntry(filesystem);opened=readsDone=closed=remaining=0;
    assert(_setmode(_fileno(stdin),_O_BINARY)!=-1);
    load_test(&b);
    assert(opened&&readsDone==opened&&closed==opened&&!remaining);
    assert(G_Cod1ActorPlacedMapDataCurrent(&b,v.declared)&&GscMapActorBankReport(0));
    assert(cod1LocoResources.count>0&&cod1LocoResources.leaf[273].root&&cod1LocoResources.leaf[273].body&&cod1LocoResources.leaf[273].metadata);
    level.spawning=qfalse;
    assert(!ActorGenericMapCurrent(&b)&&ActorGenericMapMatches(&b)&&!ActorGenericBuild());
    bank=b;
}
int liveActor(const GscEntityRef *q,uint64_t serial){
    cod1ActorLease_t l;
    return serial==lease.serial&&ActorGoalLease(q,&l)&&!memcmp(&l,&lease,sizeof l);
}
void prepared(GscSession*session,uint64_t id,GscActorCatalogView v){
    assert(session==gscTestSession&&id==gscTestId);
    gscTestEarlyProgram.consumed=1;ready=v;
    assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live&&GscMapActorBankReport(1));
    assert(G_Cod1ActorInitializeNativeData(&lease,0,0,NULL,0));
    assert(cod1Actors->alive&&cod1Actors->nativeDataInitialized&&!cod1Actors->dobj.present);
    assert(G_Cod1ActorLeaseCurrent(&lease)&&ActorTopologyStageValid(&lease,0));
    validations=accepted=invokes=injected=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);
    assert(!cod1GenericMapPeer&&!cod1TurretAnimationReceipt);
    installed=observed=expired=rejected=lookCount=visited=0;
    oldCurrent=NULL;oldCtx=NULL;borrow=NULL;storage=NULL;identity=0;
    slots=cod1ActorXAnim->tree.slots;
    modelSetup();check_projection_at(level.time);
}
static void installedOnce(void){
    if(!installed){storage=cod1GenericActors->nodes;identity=cod1ActorXAnim->identity;}
    ++installed;check_projection_at(level.time);
}
int validate(void *u,const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){
    const GscActorAnimationHost*an=G_Cod1ActorComposedAnimationHost();
    assert((fault==6||fault==7)&&an->validate==ActorGenericValidate);
    checkCallback(cur,p);++validations;
    assert(an->validate(an->user,r,id,now,e,n,cur,p)==1);
    ++accepted;return 1;
}
int invoke(void*u,const GscActorAnimationRequest*q,char*e,size_t n,int(*cur)(void*),void*p){
    const GscActorAnimationHost*an=G_Cod1ActorComposedAnimationHost();
    checkCallback(cur,p);++invokes;visited=0;
    assert(q->method==(fault==6?GSC_ACTOR_ANIMATION_SET:GSC_ACTOR_ANIMATION_KNOB_RESTART));
    assert(q->animation[0].ordinal==273&&an->invoke==ActorImmediateInvoke);
    assert(an->invoke(an->user,q,e,n,cur,p)==1&&visited);
    installedOnce();return 1;
}
static int check(void*u,const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){
    assert(liveActor(r,45)&&id==ready.instance&&now==level.time&&cur(p)==1);
    const GscActorLookHost *h=G_Cod1ActorLookHost();
    assert(h->validate==ActorLookValidate&&h->invoke==ActorLookInvoke);
    ++validations;checkCallback(cur,p);
    GscEntityRef copy=*r;
    assert(!h->validate(h->user,&copy,id,now,e,n,cur,p));++rejected;
    int ok=h->validate(h->user,r,id,now,e,n,cur,p);
    if(!ok)printf("real validation refused case=%d reason=%s\n",fault,e);
    assert(ok&&cur(p)==1&&liveActor(r,45));
    ++accepted;
    assert(!h->validate(h->user,r,id,now,e,n,cur,p));++rejected;
    return ok;
}
static void checkNodes(const GscActorLookRequest*q){
    const C1ActorLookClock*clock=cod1ActorLookClocks;
    const c1XAnimTree_t*t=&cod1ActorXAnim->tree;
    c1al14State_t state;
    memcpy(&state,cod1GenericActors->lookCells,sizeof(state));
    assert(state.ready&&state.stamp==level.time&&!state.slopes[0]&&!state.slopes[1]);
    assert(clock->tick==level.time&&clock->epoch==lease.entity.epoch&&clock->lease==lease.serial);
    for(unsigned j=0;j<3;j++){
        assert(state.nodes[j]==q->animation[j].ordinal);
        const c1XAnimRow_t*row=C1XAnimGet(t,state.nodes[j]);
        if(!j)assert(row&&row->server.goalWeight==1&&row->server.rate==1);
        else if(row)assert(row->server.goalWeight==0);
    }
    if(fault!=5)return;
    for(unsigned i=0;i<C1GA_COUNT;i++){
        const c1XAnimRow_t*row=C1XAnimGet(t,i);
        if(!row)continue;
        const c1atl14Node_t*c=&row->server;
        printf("sample %d %u %u %u %u %u %u %u %u %u\n",lookCount-1,i,as_bits(c->phase),as_bits(c->oldPhase),
            c->cycle,c->oldCycle,as_bits(c->remaining),as_bits(c->goalWeight),as_bits(c->currentWeight),as_bits(c->rate));
    }
}
static int apply(void*u,const GscActorLookRequest*q,GscActorLookReply*out,char*e,size_t n,int(*cur)(void*),void*p){
    const GscActorLookHost*h=G_Cod1ActorLookHost();
    GscActorLookRequest copy=*q;GscActorLookReply before=*out;
    c1XAnimTree_t header=cod1ActorXAnim->tree;
    c1XAnimRow_t saved[16];C1GARecord previous=*cod1GenericActors;
    C1ActorLookClock prior=*cod1ActorLookClocks;
    assert(header.high<=16);
    if(header.high)memcpy(saved,header.rows+1,header.high*sizeof(*saved));
    checkCallback(cur,p);++invokes;visited=0;
    assert(q->runtime_identity==ready.instance&&q->catalog_identity==ready.space&&q->now_ms==startNow());
    assert(liveActor(&q->entity,45)&&q->method==GSC_ACTOR_LOOK_NODES&&accepted==invokes);
    assert(!h->invoke(h->user,&copy,out,e,n,cur,p));++rejected;
    if(fault==16){
        assert(!h->invoke(h->user,q,out,e,n,cur,(void*)((uintptr_t)p-1)));++rejected;
        assert(!h->invoke(h->user,q,(GscActorLookReply*)cod1ActorLookClocks,e,n,cur,p));++rejected;
        assert(!h->invoke(h->user,q,(GscActorLookReply*)cod1Actors,e,n,cur,p));++rejected;
    }
    assert(!memcmp(out,&before,sizeof(before)));
    borrow=q;
    int ok=h->invoke(h->user,q,out,e,n,cur,p);borrow=NULL;
    int success=fault<=8||fault==16||((fault==13||fault==14)&&invokes==1);
    if(ok!=success)printf("look case=%d ok=%d expected=%d visited=%d injected=%d reason=%s\n",fault,ok,success,visited,injected,e);
    assert(ok==success&&visited==(fault<9||fault>11));
    assert(!cod1ActorLookOperation.busy&&!cod1GenericOperation.busy&&!cod1MapReview);
    if(ok){
        assert(cur(p)==1&&!memcmp(&copy,q,sizeof(copy))&&out->kind==GSC_ACTOR_LOOK_RESULT_VOID&&!out->boolean);
        assert(!h->invoke(h->user,q,out,e,n,cur,p));++rejected;
        if(fault==5&&!(invokes%2))assert(cod1ActorXAnim->tree.live==header.live&&cod1ActorXAnim->tree.serial==header.serial);
        ++lookCount;installedOnce();checkNodes(q);
    }else{
        assert(!memcmp(out,&before,sizeof(before)));
        if(fault==13)--cod1GenericActors->revision;
        if(fault==14)--cod1ActorLookClocks->tick;
        if(fault==18){
            assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
        }else{
            assert(!memcmp(&header,&cod1ActorXAnim->tree,sizeof(header))&&!memcmp(&previous,cod1GenericActors,sizeof(previous)));
            assert(!header.high||!memcmp(saved,header.rows+1,header.high*sizeof(*saved)));
            check_projection_at(level.time);
        }
        assert(!memcmp(&prior,cod1ActorLookClocks,sizeof(prior)));
    }
    return ok;
}
const GscActorLookHost *probeLook(void){
    static const GscActorLookHost h={NULL,check,apply};
    return &h;
}
/* Test only. The Session above returned a controlled placed INIT. Substitute
 * the two external dynamic provenance queries at the private controller seam.
 * No synthetic return is accepted by any public entry point. */
static GscEntityRef sourceRef={77,143,4};
static int checks,readsFrame,perturbed;
uint64_t ProbeIntake(const GscEntityRef*r){
    return r&&ActorRefEqual(r,&sourceRef)&&EntityValidate(NULL,r)?33:0;
}
static int always(void*p){return 1;}
uint64_t ProbeIssued(const GscSession*s,uint64_t id,const GscEntityRef*src,const GscEntityRef*owner,uint64_t serial){
    const C1SpawnControllerScope*f=&cod1SpawnControllerScope;
    C1ControllerOperation*o=&cod1ControllerOperation;
    ++checks;
    if(s!=gscTestSession||!id||id!=bank.id||!ProbeIntake(src)||serial!=lease.serial||
       !ActorRefEqual(owner,&lease.entity)||f->run.task_serial!=f->seal.task_serial)return 0;
    if(o->busy&&o->checking&&cod1FaceFrameOperation){
        assert(ActorControllerMapFrame(cod1FaceFrameOperation));
        assert(!G_Cod1ActorPlacedMapDataCurrent(&bank,C1GA_COUNT-1));
        if(++readsFrame==2&&variant>=20&&variant<=29){
            ++perturbed;
            switch(variant){
            case 20:return 0;
            case 21:assert(!ActorControllerCurrent(o));break;
            case 22:++cod1Actors->defaults.cell0774;break;
            case 23:++cod1GenericMapOwner.early;break;
            case 24:++cod1MapTrees.generation;break;
            case 25:++cod1GenericLookRevision;break;
            case 26:++cod1GenericMapPeer;break;
            case 27:++cod1ActorXAnim->tree.serverPoseRevision;break;
            case 28:assert(!G_Cod1ActorScriptedClockSelect(owner,level.time,ActorControllerCurrent,o));break;
            case 29:assert(G_Cod1ActorRelease(&lease,NULL,0));break;
            }
        }
    }
    return bank.program;
}
static int retired;
void publishRow(void);
void retireRow(int);
static cod1ActorRecord_t savedActor;
static C1GARecord savedGraph;
static C1ActorXAnim savedState;
static C1FaceFrame savedFrame;
static int ticks;
static void captureOwner(void){
    cod1ActorRecord_t*a=cod1Actors;
    C1GARecord*r=cod1GenericActors;
    assert(a->scriptedController.entered&&a->scriptedController.runtime==r->runtime&&!a->spawnCompletion.operation);
    if(placedFlow){
        publishRow();
        assert(FreshBootstrapTarget(&lease));
    }else{
        /* Only the external closed factory receipt is controlled, as in E0579. */
        a->spawnCompletion.operation=61;a->spawnCompletion.program=bank.program;
        a->spawnCompletion.runtime=r->runtime;a->spawnCompletion.catalog=r->catalog;
        a->spawnCompletion.serial=lease.serial;
    }
    g_entities[144].health=1;
    if(!placedFlow)assert(ActorFactoryCompletedTarget(&lease,r->runtime,r->catalog));
    assert(!cod1NormalRecords[0]&&ActorControllerFreshDomain(a)&&!a->critical.top);
    savedActor=*a;savedGraph=*r;savedState=*cod1ActorXAnim;savedFrame=*cod1FaceFrames;ticks=0;
}
static int queries;
static int external(void*p){++queries;return p==&queries;}
void checkStep(int phase,int ordinal,uint64_t gen,int now){
    cod1ActorRecord_t*a=cod1Actors;
    cod1ActorLease_t l=lease;
    C1FaceFrame*f=cod1FaceFrames;
    C1GARecord*r=cod1GenericActors;
    cod1ActorCriticalState_t expected=ActorStateQueueKernel(&savedActor);
    cod1ActorCriticalState_t live=ActorStateQueueKernel(a);
    cod1ActorScriptedAux_t accepted=savedActor.scriptedAux;
    if(ordinal){
        assert(Cod1ActorScriptedQueuePush(&expected)==1);
        assert(expected.top==1&&expected.stack[1]==9&&expected.stack[0]==4&&expected.command_count==1);
        assert(expected.commands[0].operation==2&&expected.commands[0].state==9);
        accepted.prefix=FRESH_PREFIX_QUEUE_COMMITTED;accepted.admitted=1;++accepted.revision;
    }else assert(!expected.top&&!expected.command_count);
    assert(!memcmp(&live,&expected,sizeof(live))&&!memcmp(&accepted,&a->scriptedAux,sizeof(accepted)));
    assert(!memcmp(&a->scriptedController,&savedActor.scriptedController,sizeof(a->scriptedController)));
    assert(!a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&!cod1NormalRecords[0]);
    assert(!memcmp(r,&savedGraph,sizeof(*r))&&!memcmp(cod1ActorXAnim,&savedState,sizeof(savedState)));
    assert(!memcmp(f,&savedFrame,sizeof(*f))&&f->selected&&f->scripted&&!f->open&&f->tick==startNow());
    assert(!a->scriptedController.currentSource&&!a->scriptedController.selectionSerial);
    assert(ActorControllerFreshDomain(a)&&ActorLeaseValid(&l)&&!cod1ControllerOperation.busy);
    if(phase==0){
        assert(now==level.time+50);level.previousTime=level.time;level.time=now;++level.framenum;++ticks;
        return;
    }
    assert(gen&&level.time==now);
    if(phase==1){
        int closure=ActorFaceFrameClosureInner(r);
        int adjacent=ActorFrameCadence(f,now,gen);
        assert(adjacent==(ticks==1));
        queries=0;
        assert(!G_Cod1ActorFaceFrameBegin(&l.entity,now,gen,external,&queries));
        assert(!cod1FaceFrameOperation&&!cod1GenericOperation.busy);
        printf("opening queued=%d adjacent=%d closure=%d inspected=%d begin=0\n",!!ordinal,adjacent,closure,queries);
        return;
    }
    if(phase!=2)return;
    ++l.serial;assert(!ActorLeaseValid(&l));l=lease;
    ++l.entity.generation;assert(!ActorLeaseValid(&l));l=lease;
    if(placedFlow){
        assert(FreshBootstrapTarget(&l));
        retireRow(1);assert(!FreshBootstrapTarget(&l));
        retireRow(0);assert(FreshBootstrapTarget(&l));
    }else{
        assert(ActorFactoryCompletedTarget(&l,r->runtime,r->catalog));
        ++a->spawnCompletion.serial;assert(!ActorFactoryCompletedTarget(&l,r->runtime,r->catalog));
        --a->spawnCompletion.serial;assert(ActorFactoryCompletedTarget(&l,r->runtime,r->catalog));
    }
    uint64_t serial=0;
    assert(FoleyPrivateQueuedController(&l.entity,now,gen,&serial)==(ordinal?-1:0)&&serial==0);
    GscActorControllerRequest q={0};
    q.entity=l.entity;q.actor_serial=l.serial;q.frame_generation=gen;q.now_ms=now;
    q.runtime_identity=r->runtime;q.catalog_identity=r->catalog;
    C1ControllerOperation view={0};
    view.kind=C1CTRL_SELECT;view.now=now;view.lease=l;view.epoch=l.entity.epoch;view.q.step=q;
    view.input=&q;view.inputBytes=sizeof(q);view.current=external;view.context=&queries;
    assert(!ActorControllerClosedFrame(&view)&&!ActorControllerMapCapture(&view));
    GscActorControllerSelection out,old;
    memset(&out,0x55,sizeof(out));memcpy(&old,&out,sizeof(out));
    queries=0;
    assert(!G_Cod1ActorSelectWithCleanup(NULL,&q,&out,NULL,0,external,&queries,NULL));
    assert(!queries&&!memcmp(&out,&old,sizeof(out))&&!cod1ControllerOperation.busy);
    check_projection_at(startNow());
    printf("closed placed=%d wide=%d ordinal=%d tick=%d delta=%d command=%d actual=%d future=%d selected=%d record=%d faceDelta=%d stale=3 session=0 host=0\n",
        placedFlow,wide,ordinal,ticks,now-startNow(),live.command_count,a->turretMount.currentStack[0],live.stack[live.top],
        a->scriptedController.currentSource,cod1NormalRecords[0]!=NULL,f->tick-startNow());
}
void exercise(const GscPlacedInitRun*t){
    C1SpawnControllerScope*f=&cod1SpawnControllerScope;
    GscActorInitReturnRequest q={0},copy;
    C1GARecord*r=cod1GenericActors;
    cod1ActorRecord_t*a=cod1Actors;
    cod1ActorScriptedController_t*m=&a->scriptedController;
    C1FaceFrame*frame=cod1FaceFrames;
    C1ActorXAnim*x=cod1ActorXAnim;
    static const int times[]={0,1,50,17050,INT_MAX-2000};
    static const unsigned lows[]={0,0x1042,0xffff};
    static const unsigned blocks[]={0,1,0x100,0x80000000u};
    unsigned low=lows[(variant+wide)%3],block=blocks[(variant+2*wide)%4];
    int now=variant<10?times[variant/2]:17050;
    int success=variant<10,ok;
    assert(t->entry.status==GSC_ENTITY_ENTRY_RETURNED&&t->entry.task_serial&&t->entry_scope_released);
    assert(t->runtime_identity==r->runtime&&t->catalog_identity==r->catalog&&t->program_identity==bank.program);
    assert(!f->active&&!cod1ControllerOperation.busy&&!cod1ControllerProviderGate.entered);
    assert(m->initialized&&!m->entered&&m->actorSerial==lease.serial&&m->revision==1);
    assert(installed==1&&lookCount==1&&!frame->selected&&ActorControllerFreshDomain(a));
    assert(!a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4);
    /* Vary the controlled GAME timestamps after the component INIT. */
    level.time=now;r->tick=now;cod1ActorLookClocks->tick=now;
    a->defaults.pathWords[(0x6f8-0x374)/4]=low;
    a->defaults.cell0774=block;
    a->nativeData.entity.cell01a4=0xabcd;a->nativeData.entity.cell01a8=0xdeaf;
    g_entities[143].inuse=1;g_entities[143].s.number=143;cod1EntityGeneration[143]=4;
    q.entity=lease.entity;q.runtime_identity=r->runtime;q.catalog_identity=r->catalog;
    q.task_serial=t->entry.task_serial;q.now_ms=now;
    memset(f,0,sizeof(*f));f->session=gscTestSession;f->id=bank.id;f->program=bank.program;f->source=sourceRef;
    f->lease=lease;f->run=t->entry;f->seal=q;f->borrowed=&q;f->now=now;f->active=1;
    checks=readsFrame=perturbed=retired=cleanup=0;
    assert(ActorSpawnControllerCurrent(f));
    copy=q;
    assert(!ActorControllerInitReturnSelected(NULL,&copy,NULL,0,ActorSpawnControllerCurrent,f,1));
    assert(!ActorControllerInitReturn(NULL,&q,NULL,0,always,NULL));
    assert(!G_Cod1ActorScriptedClockSelect(&q.entity,now,always,NULL)&&!frame->selected);
    assert(!m->entered&&r->revision==2&&cod1MapTrees.projection[0].record==r->revision);
    C1ActorXAnim saved=*x;C1GARecord graph=*r;C1FaceFrame oldFrame=*frame;
    c1XAnimRow_t rows[32];assert(x->tree.high<32&&x->tree.live>0);
    memcpy(rows,x->tree.rows+1,x->tree.high*sizeof(*rows));
    cod1ActorScriptedController_t before=*m;C1ActorLookClock oldLook=*cod1ActorLookClocks;
    unsigned first=rows[0].ordinal;
    switch(variant){
    case 10:++f->source.generation;break;
    case 11:++f->program;break;
    case 12:++f->id;break;
    case 13:++cod1ActorRegisteredModels[5].epoch;break;
    case 14:++cod1MapTrees.projection[0].record;break;
    case 15:++cod1MapTrees.projection[0].tree;break;
    case 16:++q.runtime_identity;f->seal=q;break;
    case 17:++f->run.task_serial;break;
    case 18:++r->tick;break;
    case 19:++cod1GenericReceipt;break;
    case 30:++r->nodes[first].oldCycle;break;
    case 31:++x->identity;break;
    }
    ok=ActorControllerInitReturnSelected(NULL,&q,NULL,0,ActorSpawnControllerCurrent,f,1);
    printf("clock wide=%d variant=%d model=%d now=%d low=%u block=%u ok=%d checks=%d reads=%d drift=%d\n",
        wide,variant,withModel,now,low,block,ok,checks,readsFrame,perturbed);
    assert(ok==success&&perturbed==(variant>=20&&variant<=29));
    assert(!cod1ControllerOperation.busy&&!cod1ControllerProviderGate.entered&&!cod1ControllerProviderGate.pending&&
           !cod1FaceFrameOperation&&!cod1GenericOperation.busy&&!cod1MapReview);
    switch(variant){
    case 13:--cod1ActorRegisteredModels[5].epoch;break;
    case 14:--cod1MapTrees.projection[0].record;break;
    case 15:--cod1MapTrees.projection[0].tree;break;
    case 18:--r->tick;break;
    case 19:--cod1GenericReceipt;break;
    case 22:--a->defaults.cell0774;break;
    case 23:--cod1GenericMapOwner.early;break;
    case 24:--cod1MapTrees.generation;break;
    case 25:--cod1GenericLookRevision;break;
    case 26:--cod1GenericMapPeer;break;
    case 27:--x->tree.serverPoseRevision;break;
    case 29:retired=1;break;
    case 30:--r->nodes[first].oldCycle;break;
    case 31:--x->identity;break;
    }
    assert(cleanup==(retired?2:0));
    if(retired){
        assert(!ActorMapTreeForLease(&lease)&&!r->used&&!frame->selected&&!x->tree.live);
    }else{
        assert(!memcmp(&saved,x,sizeof(saved))&&!memcmp(rows,x->tree.rows+1,x->tree.high*sizeof(*rows)));
        assert(!memcmp(&oldLook,cod1ActorLookClocks,sizeof(oldLook)));
        assert(a->nativeData.entity.cell01a4==0xabcd&&a->nativeData.entity.cell01a8==0xdeaf);
        assert(a->defaults.pathWords[(0x6f8-0x374)/4]==low&&!a->defaults.pathWords[(0x6f4-0x374)/4]);
        if(ok){
            ++graph.revision;++installed;
            assert(readsFrame==2&&ActorSpawnControllerCurrent(f)&&m->entered&&m->initTask==q.task_serial&&
                m->entered_ms==now&&m->runtime==r->runtime&&m->catalog==r->catalog&&!m->currentSource&&m->revision==2);
            assert(!a->defaults.cell0774&&m->timer28==500&&m->timer2c==now+50&&m->timer34==now+2000);
            assert(frame->selected&&frame->scripted&&frame->scriptedCount>2&&!frame->count&&!frame->open&&
                   frame->identity==x->identity&&frame->tick==now&&frame->gameFrame==level.framenum&&
                   !memcmp(&frame->lease,&lease,sizeof(lease))&&frame->runtime==r->runtime&&frame->catalog==r->catalog);
            C1ActorRootOrderScratch order;
            assert(C1AGO14_Build(cod1GenericDefinitions,C1GA_COUNT,order.first,order.next,order.order,&order.frontier));
            for(unsigned k=0;k<frame->scriptedCount;k++)assert(frame->scriptedNative[k]==order.order[frame->scriptedSource[k]]);
            printf("timers %d %u %u %d %d %d %u %u %u\n",now,low,block,m->timer28,m->timer2c,m->timer34,
                a->defaults.pathWords[(0x6f4-0x374)/4],a->defaults.pathWords[(0x6f8-0x374)/4],a->defaults.cell0774);
            assert(!ActorControllerInitReturnSelected(NULL,&q,NULL,0,ActorSpawnControllerCurrent,f,1));
            assert(!G_Cod1ActorScriptedClockSelect(&q.entity,now,always,NULL));
            assert(m->revision==2&&frame->selected);
        }else{
            assert(!memcmp(m,&before,sizeof(before))&&!memcmp(frame,&oldFrame,sizeof(oldFrame)));
            assert(a->defaults.cell0774==block);
        }
        assert(!memcmp(&graph,r,sizeof(graph)));check_projection_at(level.time);
    }
    memset(f,0,sizeof(*f));assert(!ActorSpawnControllerCurrent(f));
    level.time=17050;
    captureOwner();
}
void finish(void){
    if(oldCurrent){assert(!oldCurrent(oldCtx));++expired;}
    assert(expired==2*invokes&&injected==(fault>=12&&fault!=16));
    assert(installed==1+(variant<10));
    printf("end wide=%d case=%d model=%d installed=%d look=%d reviews=%d expired=%d rejected=%d live=%d\n",
        wide,fault,withModel,installed,lookCount,observed,expired,rejected,cod1ActorXAnim->tree.live);
    assert(ticks==2);
    if(placedFlow){
        endRow();
        if(!withModel)cod1Actors->spatial.linked=g_entities[144].r.linked=0;
    }
    modelClear();
    if(!retired)assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
    ActorLookReset();ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
/* This path actually uses the public placed-INIT operation and the normal
 * return from the Session. Control only its pre-existing completed row,
 * model inputs and prelude. No script or GAME store supplies the clock. */
static int(*parentCurrent)(void*);
static void*parentContext;
static int returnCalls,frameCalls,damaged;
static int observeCurrent(void*p){
    assert(p==parentContext&&parentCurrent&&parentCurrent(p));
    C1ControllerOperation*o=&cod1ControllerOperation;
    if(o->busy&&o->checking&&cod1FaceFrameOperation){
        assert(ActorControllerMapFrame(cod1FaceFrameOperation));
        assert(!G_Cod1ActorPlacedMapDataCurrent(&bank,C1GA_COUNT-1));
        assert(!o->map.session&&o->map.placed==cod1PlacedControllerScope.borrowed);
        if(++frameCalls==2&&variant>=20&&variant<=29){
            ++damaged;
            switch(variant){
            case 20:return 0;
            case 21:assert(!ActorControllerCurrent(o));break;
            case 22:++cod1Actors->defaults.cell0774;break;
            case 23:++cod1GenericMapOwner.early;break;
            case 24:++cod1MapTrees.generation;break;
            case 25:++cod1GenericLookRevision;break;
            case 26:++cod1GenericMapPeer;break;
            case 27:++cod1ActorXAnim->tree.serverPoseRevision;break;
            case 28:assert(!G_Cod1ActorScriptedClockSelect(&lease.entity,level.time,ActorControllerCurrent,o));break;
            case 29:++o->map.bank.program;break;
            }
        }
    }
    return 1;
}
int observeReturn(void*u,const GscPlacedInitReturnRequest*input,char*error,size_t n,int(*cur)(void*),void*ctx){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*x=cod1ActorXAnim;
    GscPlacedInitReturnRequest copy=*input;
    const GscPlacedInitReturnRequest*given=input;
    unsigned first=x->tree.rows[1].ordinal;
    assert(placedFlow&&!parentCurrent&&!parentContext&&cur(ctx)==1);
    assert(input->init.now_ms==0&&input->host_now_ms==level.time&&input->session_id==bank.id&&
        input->program_identity==bank.program&&input->init.runtime_identity==ready.instance&&
        input->init.catalog_identity==ready.space&&input->init.task_serial);
    assert(cod1PlacedControllerScope.active&&!cod1SpawnControllerScope.active);
    ++returnCalls;
    parentCurrent=cur;parentContext=ctx;
    switch(variant){
    case 10:given=&copy;break;
    case 11:++cod1GenericMapOwner.program;break;
    case 12:++cod1GenericMapOwner.id;break;
    case 13:++cod1ActorRegisteredModels[5].epoch;break;
    case 14:++cod1MapTrees.projection[0].record;break;
    case 15:++cod1MapTrees.projection[0].tree;break;
    case 16:++copy.init.runtime_identity;given=&copy;break;
    case 17:++copy.init.task_serial;given=&copy;break;
    case 18:++r->tick;break;
    case 19:++cod1GenericReceipt;break;
    case 30:++r->nodes[first].oldCycle;break;
    case 31:++x->identity;break;
    }
    int ok=G_Cod1ActorPlacedInitReturn(u,given,error,n,observeCurrent,ctx);
    switch(variant){
    case 11:--cod1GenericMapOwner.program;break;
    case 12:--cod1GenericMapOwner.id;break;
    case 13:--cod1ActorRegisteredModels[5].epoch;break;
    case 14:--cod1MapTrees.projection[0].record;break;
    case 15:--cod1MapTrees.projection[0].tree;break;
    case 18:--r->tick;break;
    case 19:--cod1GenericReceipt;break;
    case 22:--cod1Actors->defaults.cell0774;break;
    case 23:--cod1GenericMapOwner.early;break;
    case 24:--cod1MapTrees.generation;break;
    case 25:--cod1GenericLookRevision;break;
    case 26:--cod1GenericMapPeer;break;
    case 27:--x->tree.serverPoseRevision;break;
    case 30:--r->nodes[first].oldCycle;break;
    case 31:--x->identity;break;
    }
    if(ok)assert(!G_Cod1ActorPlacedInitReturn(u,input,error,n,cur,ctx));
    parentCurrent=NULL;parentContext=NULL;
    return ok;
}
int exercisePlaced(const GscActorBootstrapServices*api,GscPlacedInitRun*out,char*e,size_t n){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*x=cod1ActorXAnim;
    cod1ActorRecord_t*a=cod1Actors;
    C1FaceFrame*frame=cod1FaceFrames;
    cod1ActorScriptedController_t*m=&a->scriptedController;
    cod1ActorScriptedController_t before=*m;
    unsigned low=(variant%2?0x1042:0xffff),block=(wide?1:0x100);
    static GscPlacedInitRun repeated;
    cod1ActorLease_t given=lease;
    int now=level.time;
    assert(placedFlow&&now==startNow()&&api->placed_init_return_current&&!api->placed_cohort);
    assert(!cod1PlacedInitBusy&&!cod1PlacedControllerScope.active&&!cod1SpawnControllerScope.active);
    beginRow(lease);
    a->positionPostinit=a->placedTargetApplied=a->spatial.linked=g_entities[144].r.linked=1;
    a->defaults.pathWords[(0x6f8-0x374)/4]=low;
    a->defaults.cell0774=block;
    a->nativeData.entity.cell01a4=0xabcd;a->nativeData.entity.cell01a8=0xdeaf;
    assert(!a->placedInitAttempted&&G_Cod1ActorBootstrapPostinitCurrent(&given));
    assert(!m->entered&&!frame->selected&&m->initialized&&m->revision==1);
    retired=cleanup=returnCalls=frameCalls=damaged=0;
    int ok=G_Cod1ActorPlacedInitInitial(api,&given,out,e,n);
    printf("placed wide=%d variant=%d model=%d now=%d low=%u block=%u ok=%d returns=%d frames=%d drift=%d\n",
        wide,variant,withModel,now,low,block,ok,returnCalls,frameCalls,damaged);
    if(ok!=(variant<10)||returnCalls!=1)printf("problem %s\n",e);
    assert(ok==(variant<10)&&returnCalls==1&&damaged==(variant>=20&&variant<=29));
    assert(installed==1&&lookCount==1&&a->placedInitAttempted&&!cleanup);
    assert(!cod1PlacedControllerScope.active&&!cod1PlacedInitBusy&&!cod1ControllerOperation.busy&&
        !cod1ControllerProviderGate.entered&&!cod1ControllerProviderGate.pending&&
        !cod1GenericOperation.busy&&!cod1MapReview&&!cod1FaceFrameOperation);
    if(ok){
        ++installed;
        assert(frameCalls==2&&out->entry.task_serial&&out->currentstate_completed&&out->root_pop_observed);
        assert(G_Cod1ActorPlacedInitCohortCurrent(&given,out));
        assert(out->entry_scope_released&&out->entry.status==GSC_ENTITY_ENTRY_RETURNED&&!out->active_children);
        assert(m->entered&&m->initTask==out->entry.task_serial&&m->entered_ms==now&&m->revision==2);
        assert(m->runtime==ready.instance&&m->catalog==ready.space&&!m->currentSource&&r->revision==3);
        assert(frame->selected&&frame->scripted&&frame->scriptedCount>2&&!frame->count&&!frame->open&&
            frame->identity==x->identity&&frame->tick==now&&frame->gameFrame==level.framenum&&
            !memcmp(&frame->lease,&lease,sizeof(lease))&&frame->runtime==r->runtime&&frame->catalog==r->catalog);
        assert(!a->defaults.cell0774&&m->timer28==500&&m->timer2c==now+50&&m->timer34==now+2000);
        assert(!a->defaults.pathWords[(0x6f4-0x374)/4]&&a->defaults.pathWords[(0x6f8-0x374)/4]==low);
        assert(a->nativeData.entity.cell01a4==now&&a->nativeData.entity.cell01a8==2);
        printf("stored %d %u %u %d %d %d %u %u %u %u %u\n",now,low,block,m->timer28,m->timer2c,m->timer34,
            a->defaults.pathWords[(0x6f4-0x374)/4],a->defaults.pathWords[(0x6f8-0x374)/4],a->defaults.cell0774,
            a->nativeData.entity.cell01a4,a->nativeData.entity.cell01a8);
        assert(!G_Cod1ActorPlacedInitInitial(api,&given,&repeated,NULL,0));
        assert(G_Cod1ActorPlacedInitCohortCurrent(&given,out)&&m->revision==2);
    }else{
        assert(!frame->selected&&!memcmp(&before,m,sizeof(before))&&r->revision==2);
        assert(a->nativeData.entity.cell01a4==0xabcd&&a->nativeData.entity.cell01a8==0xdeaf);
        assert(a->defaults.cell0774==block&&!G_Cod1ActorPlacedInitCohortCurrent(&given,out));
    }
    check_projection_at(level.time);
    assert(ok);captureOwner();
    return ok;
}
