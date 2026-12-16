/* Production entity host and callbacks, controlled early map and selection. */
#define G_Cod1MapPrefixView ProbePrefixView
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
#undef G_Cod1MapPrefixView
#define G_Cod1MapPrefixView OriginalPrefixView
#include "bridge.inc"
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ProbeMapReceiverView
static cod1ActorLease_t lease;
static cod1ActorBankOwner_t bank;
static GscActorCatalogView ready;
int validations,accepted,invokes,injected,mode;
extern int wide,fault,variant;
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
extern int trial;
static int grants,readsAfter,drifts,admission,deniedView,expiredView;
static cod1ActorCriticalState_t expected;
static cod1ActorScriptedAux_t initialAux;
static C1ActorXAnim savedState;
static C1GARecord savedGraph;
static int(*prefixCurrent)(void*);
static void*prefixContext;
static GscActorScriptedPrefixRequest priorRequest;
static int fake(void*x){return 1;}
static int retired;
GscActorCatalogView ProbePrefixView(const cod1ActorBankOwner_t*b,const GscActorScriptedPrefixHost*h,
 const GscActorScriptedPrefixRequest*q,int(*cur)(void*),void*p,int claim,uint64_t serial){
 if(q==&priorRequest)return OriginalPrefixView(b,h,q,cur,p,claim,serial);
 GscActorCatalogView v;GscActorScriptedPrefixRequest copy=*q;
 GscActorScriptedPrefixHost other=*h;
 other.user=(void*)q;
 assert(h==&freshPrefixHost&&cur&&p&&q->now_ms==17050&&serial==lease.serial);
 assert(!strcmp(q->notify,"sample")&&q->argc==4+trial%3);
 assert(!strcmp(q->animation.name,trial&1?"chess_standguy_thinkidle":"chess_sitguy_thinkidle"));
 assert(q->origin_bits[1]==0xc0000000U&&q->angles_bits[2]==0x42300000U);
 assert(!OriginalPrefixView(b,h,&copy,cur,p,claim,serial).source);
 assert(!OriginalPrefixView(b,h,q,fake,p,claim,serial).source);
 assert(!OriginalPrefixView(b,h,q,cur,NULL,claim,serial).source);
 assert(!OriginalPrefixView(b,&other,q,cur,p,claim,serial).source);
 assert(!OriginalPrefixView(b,h,q,cur,p,claim,serial+1).source);
 assert(!OriginalPrefixView(b,h,q,cur,p,!claim,serial).source);
 deniedView+=6;
 if(claim&&prefixCurrent){
    assert(p!=prefixContext&&!prefixCurrent(prefixContext));
    assert(!OriginalPrefixView(b,h,q,cur,prefixContext,claim,serial).source);
    ++expiredView;
 }
 v=OriginalPrefixView(b,h,q,cur,p,claim,serial);
 assert(v.source&&v.program==bank.program&&v.instance==ready.instance&&v.space==ready.space);
 assert(v.command[0].index&&(!v.command[1].index==!q->root_present)&&(!v.rows_available==!!wide));
 if(claim){
    assert(!OriginalPrefixView(b,h,q,cur,p,1,serial).source);
    ++grants;priorRequest=*q;prefixCurrent=cur;prefixContext=p;
 }else ++readsAfter;
 return v;
}
static void prefixObserve(void){
 if(!freshOperation.busy||!cod1GenericOperation.busy||drifts)return;
 assert(freshOperation.stage&&freshOperation.stage->dynamic&&grants==1&&!readsAfter);
 ++drifts;
 switch(trial){
 case 12:++cod1GenericMapPeer;break;
 case 13:++cod1ActorRegisteredModels[5].epoch;break;
 case 14:++cod1MapTrees.generation;break;
 case 15:++cod1ActorXAnim->tree.serverPoseRevision;break;
 case 16:++cod1MapTrees.projection[0].record;break;
 case 17:++cod1LocoResources.revision;break;
 case 18:++cod1Actors->spawnCompletion.program;break;
 case 19:assert(!prefixCurrent(prefixContext));break;
 case 20:assert(!FreshPrefixInvoke(NULL,NULL,NULL,NULL,NULL,0,NULL,NULL));break;
 case 21:assert(G_Cod1ActorRelease(&lease,NULL,0));retired=1;break;
 }
}
void map_observe(void){
    prefixObserve();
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
static void check_projection(void){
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
        assert(r->revision==installed+1&&r->runtime==ready.instance&&r->catalog==ready.space&&r->tick==level.time);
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
    level.time=17050;level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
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
    modelSetup();check_projection();
}
static void installedOnce(void){
    if(!installed){storage=cod1GenericActors->nodes;identity=cod1ActorXAnim->identity;}
    ++installed;check_projection();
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
    assert(q->runtime_identity==ready.instance&&q->catalog_identity==ready.space&&q->now_ms==17050);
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
            check_projection();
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
        assert(!memcmp(&graph,r,sizeof(graph)));check_projection();
    }
    memset(f,0,sizeof(*f));assert(!ActorSpawnControllerCurrent(f));
    level.time=17050;
    /* Controlled receipt of the already closed dynamic producer. Both
     * programs and all Actor/session/VM identities remain real. */
    a->spawnCompletion.operation=61;a->spawnCompletion.program=bank.program;
    a->spawnCompletion.runtime=r->runtime;a->spawnCompletion.catalog=r->catalog;
    a->spawnCompletion.serial=lease.serial;
    g_entities[144].health=1;
    assert(ActorFactoryCompletedTarget(&lease,r->runtime,r->catalog));
    assert(a->scriptedAux.actorSerial==lease.serial&&!cod1NormalRecords[0]);
    grants=readsAfter=drifts=deniedView=0;
    savedState=*x;savedGraph=*r;initialAux=a->scriptedAux;
    if(trial==4||trial==6){a->critical.stack[1]=trial==4?0:9;a->critical.top=1;}
    if(trial==8)++a->spawnCompletion.serial;
    if(trial==9)++a->spawnCompletion.program;
    if(trial==10)g_entities[144].health=0;
    if(trial==11)++a->scriptedController.runtime;
    expected=ActorStateQueueKernel(a);admission=-1;
    if(trial<8){
        admission=Cod1ActorScriptedQueuePush(&expected);
        assert(admission==(trial!=4)&&expected.top==1&&expected.stack[1]==(trial==4?0:9)&&expected.stack[0]==4);
        assert(expected.command_count==(trial!=4));
        if(trial!=4)assert(expected.commands[0].operation==(trial==6?1:2)&&expected.commands[0].state==9);
    }
}
void finish(void){
    if(prefixCurrent)assert(!prefixCurrent(prefixContext));
    assert(!freshOperation.busy&&!freshOperation.stage&&!cod1GenericOperation.busy&&!cod1NormalRecords[0]);
    assert(grants==(trial<8||(trial>=12&&trial<=21))&&readsAfter==(trial<8));
    assert(drifts==grants&&deniedView==6*(grants+readsAfter));
    if(trial==12)--cod1GenericMapPeer;
    if(trial==13)--cod1ActorRegisteredModels[5].epoch;
    if(trial==14)--cod1MapTrees.generation;
    if(trial==15)--cod1ActorXAnim->tree.serverPoseRevision;
    if(trial==16)--cod1MapTrees.projection[0].record;
    if(trial==17)--cod1LocoResources.revision;
    if(!retired){
        cod1ActorRecord_t*a=cod1Actors;
        cod1ActorCriticalState_t live=ActorStateQueueKernel(a);
        cod1ActorScriptedAux_t aux=initialAux;
        if(trial<8){aux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;aux.admitted=admission;++aux.revision;}
        assert(!memcmp(&expected,&live,sizeof(live))&&!memcmp(&a->scriptedAux,&aux,sizeof(aux)));
        assert(!memcmp(&savedGraph,cod1GenericActors,sizeof(savedGraph))&&!memcmp(&savedState,cod1ActorXAnim,sizeof(savedState)));
        assert(!a->turretMount.currentTop&&a->turretMount.currentStack[0]==4);
        if(prefixCurrent){
            GscEntityExecutionCertificate out={0};int admitted=-1;char e[200]={0};
            assert(!FreshPrefixInvoke(NULL,&priorRequest,&out,&admitted,e,sizeof(e),prefixCurrent,prefixContext));
            assert(!FreshPrefixInvoke(NULL,&priorRequest,&out,&admitted,e,sizeof(e),fake,NULL));
            assert(!out.current&&admitted==-1);
            live=ActorStateQueueKernel(a);
            assert(!memcmp(&expected,&live,sizeof(live))&&!memcmp(&a->scriptedAux,&aux,sizeof(aux)));
        }
        check_projection();
    }else assert(trial==21&&cleanup==2&&!ActorMapTreeForLease(&lease));
    printf("prefix trial=%d grants=%d after=%d during=%d denied=%d expired=%d admission=%d retired=%d\n",
        trial,grants,readsAfter,drifts,deniedView,expiredView,admission,retired);

    if(oldCurrent){assert(!oldCurrent(oldCtx));++expired;}
    assert(expired==2*invokes&&injected==(fault>=12&&fault!=16));
    assert(installed==1+(variant<10));
    printf("end wide=%d case=%d model=%d installed=%d look=%d reviews=%d expired=%d rejected=%d live=%d\n",
        wide,fault,withModel,installed,lookCount,observed,expired,rejected,cod1ActorXAnim->tree.live);
    modelClear();
    if(!retired)assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
    ActorLookReset();ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
