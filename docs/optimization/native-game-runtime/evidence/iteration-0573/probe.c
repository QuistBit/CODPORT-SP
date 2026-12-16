/* Production entity host and callbacks, controlled early map and selection. */
#define G_Cod1DirectFogVisibility ProbeFog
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
static void onSightRead(void);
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
    a->dobj.summary.topologySerial=81;a->dobj.summary.boneCount=73;
    a->assignedModel.topology=a->dobj.summary;
    reg->lease=lease;reg->modelIndex=5;
    strcpy(reg->nativeName,"xmodel/character_german_WehrmactA");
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
static float f32(uint32_t n){float f;memcpy(&f,&n,4);return f;}
static gclient_t numericClient;
static float nearInput,farInput;
static int resourceRead(const char*path,char*data,int cap){
    assert(!strncmp(path,"weapons/sp/probe_",17));
    return snprintf(data,cap,"WEAPONFILE\\aiEffectiveRange\\%.3f\\aiMissRange\\%.3f",nearInput,farInput);
}
static void metadata(cod1ActorRecord_t*a,unsigned i,float low,float high){
    nearInput=low;farInput=high;
    a->scriptStrings.weaponPresent=1;
    sprintf(a->scriptStrings.weapon,"probe_%u",i);
    assert(CW_AddFamily(resourceRead,a->scriptStrings.weapon)>=0);
    a->scriptStrings.weapon[0]='P';
    assert(CW_Find(a->scriptStrings.weapon)>=0);
}
static void readWords(FILE*h,uint32_t*p,size_t count){assert(fread(p,4,count,h)==count);}
static unsigned scored,compared,winners,retiredObserver,retiredTarget,refusedOwners;
static void rankCase(FILE*h,unsigned k){
    uint32_t v[18],q[4][14]={{0}},expected[4],n,ids[3],results[3],numDiff,diffs[3],at=0;
    cod1ActorLease_t players[4]={{0}};
    cod1ActorRecord_t*a=cod1Actors;
    cod1SentientRecord_t*s=cod1Sentients;
    readWords(h,v,18);
    unsigned team=v[0],count=v[2];assert(count<=3&&v[5]<=count);
    ActorPoolReset();CW_ResetRegistry();
    level.time=v[1];level.framenum=k+1;level.maxclients=1;level.clients=&numericClient;
    level.num_entities=147;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1EntityEpoch=77;cod1EntityActive=cod1EntityReady=1;
    g_cod1PlayerNearAccuracy.value=f32(v[8]);g_cod1PlayerNearRange.value=f32(v[9]);
    g_cod1PlayerFarAccuracy.value=f32(v[10]);g_cod1PlayerFarRange.value=f32(v[11]);
    for(unsigned i=0;i<=count;i++){
        GscEntityRef ref={77,i==1?0:i?143+i:144,i+17};
        gentity_t*e=g_entities+ref.slot;memset(e,0,sizeof(*e));
        e->inuse=qtrue;e->s.number=ref.slot;e->r.svFlags=SVF_NOCLIENT;
        cod1EntityGeneration[ref.slot]=ref.generation;
        if(i)readWords(h,q[i],14);
        if(i==1){
            e->client=&numericClient;e->client->pers.connected=CON_CONNECTED;
            if(q[i][0])e->flags|=FL_NOTARGET;
            assert(G_Cod1PlayerSentientReserve(&ref,players+i,NULL,0));
        }else{
            if(!i)memcpy(e->r.currentOrigin,v+15,12);
            assert(G_Cod1ActorReserve(&ref,players+i,NULL,0));
            assert(G_Cod1ActorInitializeNativeData(players+i,0,0,NULL,0));
            cod1ActorRecord_t*owner=cod1Actors+players[i].actorIndex;
            owner->nativeData.entity.nativeEntityFlags|=q[i][0];
            metadata(owner,i,f32(i?q[i][9]:v[12]),f32(i?q[i][10]:v[13]));
        }
        assert(players[i].sentientIndex==i&&ActorLeaseValid(players+i));
        s[i].defaults.team=i?3-team:team;
        s[i].defaults.scariness=f32(i?q[i][8]:v[14]);
        s[i].defaults.threatbias=q[i][6];
        s[i].ignoreMe30=q[i][1];s[i].nativeAttackers3c=q[i][7];
        if(i){
            assert(ActorObservationWriteBody(players,s+i,players+i));
            uint32_t*w=a->observations.row[i].word;
            w[0]=0x13231300|q[i][5];w[5]=q[i][3];w[6]=q[i][2];w[7]=q[i][4];
            memcpy(w+8,q[i]+11,12);
        }
    }
    a->nativeData.actor.pacifist=ActorThreatSigned(v[3]);a->defaults.allocation.pacifistwait=v[4];
    if(v[5])a->favoriteEnemy10f8=players[v[5]].entity;
    a->nativeThreatCount7c8=v[6];a->scriptedController.timer34=ActorThreatSigned(v[7]);
    readWords(h,expected,4);readWords(h,&n,1);assert(n<=count);
    readWords(h,ids,n);readWords(h,results,n);readWords(h,&numDiff,1);assert(numDiff<=n);readWords(h,diffs,numDiff);
    if(count){
        assert(!ActorSpawnNative6BA60(players,NULL,0));++refusedOwners;
        assert(!s->enemy.epoch&&!s->nativeEnemyDeadline38&&a->nativeThreatCount7c8==v[6]);
    }
    for(unsigned j=0;j<n;j++){
        C1ThreatScore score={0};
        unsigned i=ids[j];assert(i&&i<=count);
        assert(ActorThreatScore(players,players+i,a->observations.row+i,&score));
        int evaluated=!v[3]||(q[i][3]&&ActorThreatSigned(v[1]-q[i][3])<(int32_t)v[4]);
        int curve=evaluated&&(q[i][5]||ActorThreatSigned(v[1]-q[i][2])<5000);
        if((uint32_t)score.value!=results[j]||score.compared!=curve||(evaluated&&(at>=numDiff||diffs[at]!=as_bits(score.difference)))){
            printf("case=%u member=%u score=%d original=%d delta=%08x expected=%08x\n",k,i,score.value,
                   ActorThreatSigned(results[j]),as_bits(score.difference),at<numDiff?diffs[at]:0);abort();
        }
        at+=evaluated;compared+=score.compared;scored++;
    }
    assert(at==numDiff);
    c1per14Memory_t before=a->observations;
    assert(ActorThreatFresh(players,team,3-team));
    unsigned winner=expected[0];assert(winner<=count);
    if(winner)assert(ActorRefEqual(&s->enemy,&players[winner].entity));
    else assert(!s->enemy.epoch&&!s->enemy.slot&&!s->enemy.generation);
    assert(!memcmp(&before,&a->observations,sizeof(before)));
    assert((uint32_t)s->nativeEnemyDeadline38==expected[1]&&a->nativeThreatCount7c8==expected[2]);
    assert((uint32_t)a->scriptedController.timer34==expected[3]);
    for(unsigned i=1;i<=count;i++)assert(s[i].nativeAttackers3c==q[i][7]+(winner==i));
    if(winner){
        winners++;assert(!ActorThreatFresh(players,team,3-team));
        unsigned which=k%4<2?winner:0;
        assert(G_Cod1ActorRelease(players+which,NULL,0));
        if(which){
            ++retiredTarget;
            assert(!s->enemy.epoch&&!s->nativeEnemyDeadline38&&!a->observations.row[winner].word[0]);
            assert(!memcmp(a->observations.row[winner].word+1,before.row[winner].word+1,60));
            if(v[5]==winner)assert(!a->favoriteEnemy10f8.epoch);
        }else{
            ++retiredObserver;assert(s[winner].nativeAttackers3c==q[winner][7]);
        }
    }
}
void compareRanks(void){
    FILE*h=fopen("rank.bin","rb");assert(h);
    for(unsigned k=0;k<2700;k++)rankCase(h,k);
    assert(fgetc(h)==EOF&&!ferror(h));fclose(h);
    assert(scored==4116&&compared==2785&&winners==2136&&retiredTarget==1070&&retiredObserver==1066);
    printf("ranks 2700 scores=%u curves=%u selected=%u target=%u observer=%u denied=%u\n",
        scored,compared,winners,retiredTarget,retiredObserver,refusedOwners);
    CW_ResetRegistry();ActorPoolReset();
    memset(g_entities,0,sizeof(g_entities[0])*147);
    level.maxclients=0;level.clients=NULL;
}
static gclient_t client;
static int sightTrial,sightReads,fogReads;
static void onSightRead(void){
 C1ActorSight*o=cod1Sight;
 assert(ActorSightPrivate(o,sizeof(*o))&&G_Cod1EntityStorageProtected(o,sizeof(*o)));
 assert(o->ref&&ActorSightCurrent(o)&&cod1FaceTagOperation&&ActorSightTagOwned(cod1FaceTagOperation,NULL)&&cod1FaceTagOperation->sourceRevision==o->loco);
 C1FActorTagCall copy=*cod1FaceTagOperation;
 copy.borrowed=&copy.actor;
 assert(!ActorSightTagOwned(&copy,NULL));
 copy=*cod1FaceTagOperation;copy.context=&copy;
 assert(!ActorSightTagOwned(&copy,NULL));
 if(++sightReads!=1)return;
 switch(sightTrial){
 case 1:++cod1Sentients[1].observation54;break;
 case 2:++cod1Actors->defaults.cell0774;break;
 case 3:++client.ps.viewheight;break;
 case 4:++g_entities[0].r.currentOrigin[1];break;
 case 5:++cod1EntityGeneration[0];break;
 case 6:++cod1MapTrees.projection[0].record;break;
 case 7:++cod1MapTrees.generation;break;
 case 8:++cod1LocoResources.revision;break;
 case 9:++cod1FaceFrames->gameFrame;break;
 case 10:++cod1SpawnControllerScope.program;break;
 case 11:++cod1ActorRegisteredModels[5].epoch;break;
 case 12:++cod1ActorXAnim->identity;break;
 case 13:++cod1GenericMapPeer;break;
 case 14:++cod1ActorEyes->tick;break;
 case 15:++cod1Actors->scriptedController.initTask;break;
 case 16:++cod1Actors->nativeVisibilityQueriesF0;break;
 case 17:assert(!ActorSpawnNative6AA70(&lease,NULL,0)&&o->cancelled);break;
 case 18:++cod1GenericMapOwner.early;break;
 case 19:++level.time;break;
 case 20:++cod1Actors->assignedModel.registration.lease.serial;break;
 }
}
static void recover(void){
 switch(sightTrial){
 case 1:--cod1Sentients[1].observation54;break;
 case 2:--cod1Actors->defaults.cell0774;break;
 case 3:--client.ps.viewheight;break;
 case 4:--g_entities[0].r.currentOrigin[1];break;
 case 5:--cod1EntityGeneration[0];break;
 case 6:--cod1MapTrees.projection[0].record;break;
 case 7:--cod1MapTrees.generation;break;
 case 8:--cod1LocoResources.revision;break;
 case 9:--cod1FaceFrames->gameFrame;break;
 case 10:--cod1SpawnControllerScope.program;break;
 case 11:--cod1ActorRegisteredModels[5].epoch;break;
 case 12:--cod1ActorXAnim->identity;break;
 case 13:--cod1GenericMapPeer;break;
 case 14:--cod1ActorEyes->tick;break;
 case 15:--cod1Actors->scriptedController.initTask;break;
 case 16:--cod1Actors->nativeVisibilityQueriesF0;break;
 case 18:--cod1GenericMapOwner.early;break;
 case 19:--level.time;break;
 case 20:--cod1Actors->assignedModel.registration.lease.serial;break;
 }
}
qboolean ProbeFog(cod1DirectFogVisibility_t*out){
 assert(cod1Sight&&ActorSightCurrent(cod1Sight));++fogReads;
 memset(out,0,sizeof(*out));out->distance=15000;out->squared=225000000.0f;
 if(sightTrial==21)return qfalse;
 if(sightTrial==22&&fogReads==2)out->retained[0]='x';
 return qtrue;
}
static void exerciseSight(void){
 cod1ActorRecord_t*a=cod1Actors;
 C1ActorEyeCache*cache=cod1ActorEyes;
 cod1ActorLease_t target;
 cod1SentientRecord_t*s=cod1Sentients;
 c1per14Row_t*row=a->observations.row+1;
 GscEntityRef ref={77,0,9};
 char error[256];
 assert(!cache->valid&&!cod1Sight&&!cod1FaceTagResources);
 memset(&client,0,sizeof(client));memset(g_entities,0,sizeof(*g_entities));
 level.clients=&client;level.maxclients=1;client.pers.connected=CON_CONNECTED;
 client.ps.viewheight=60;client.ps.viewangles[YAW]=45;client.ps.leanf=.37f;
 client.ps.stats[STAT_COD1_EDGES]|=COD1_LEAN_ACTIVE;
 g_entities->inuse=qtrue;g_entities->client=&client;cod1EntityGeneration[0]=ref.generation;
 assert(G_Cod1PlayerSentientReserve(&ref,&target,NULL,0)&&target.sentientIndex==1);
 s[0].defaults.team=1;s[1].defaults.team=2;
 s[1].observation54=13;s[1].observation58=0x71;
 g_entities->r.currentOrigin[0]=512.0f;
 g_entities[144].r.currentOrigin[2]=16.0f;
 g_entities[144].r.currentAngles[YAW]=90.0f;
 assert(ActorObservationWriteBody(&lease,s+1,&target));
 row->word[4]=0x1234;row->word[7]=7;
 a->defaults.allocation.maxsightdistsqrd=64.0f;
 a->nativeVisibilityQueriesF0=0xffffffff;
 cod1ActorRecord_t*before=malloc(sizeof(*before));assert(before);
 *before=*a;
 int start=readsDone;
 for(sightTrial=1;sightTrial<=23;sightTrial++){
  error[0]=0;sightReads=fogReads=0;
  if(sightTrial==23)a->defaults.allocation.maxsightdistsqrd=a->defaults.allocation.fovcosine=0;
  assert(!ActorSpawnNative6AA70(&lease,error,sizeof(error)));
  recover();
  if(sightTrial==23){
   assert(strstr(error,"ENGINE point sight raw result required")&&!fogReads);
   a->defaults.allocation=before->defaults.allocation;
  }
  if(sightTrial<=20&&sightReads!=1)printf("bad denial %d reason=%s reads=%d\n",sightTrial,error,sightReads);
  if(sightTrial<=20)assert(sightReads==1&&!fogReads&&!cod1FaceTagResources);
  if(sightTrial==21)assert(sightReads==2&&fogReads==1&&cod1FaceTagResources);
  if(sightTrial==22)assert(!sightReads&&fogReads==2);
  assert(!memcmp(a,before,sizeof(*a))&&!cache->valid&&!cod1Sight&&!cod1FaceTagOperation&&!cod1FaceTagBusy);
  assert(opened==closed&&closed==readsDone&&!remaining&&ActorSpawnControllerCurrent(&cod1SpawnControllerScope));
 }
 free(before);sightTrial=0;fogReads=0;
 assert(ActorSpawnNative6AA70(&lease,error,sizeof(error)));
 assert(fogReads==2&&cache->valid&&cache->direction&&cache->tick==17050&&!memcmp(&cache->lease,&lease,sizeof(lease)));
 assert(row->word[0]==0&&row->word[1]==0&&row->word[2]==17050&&!row->word[3]&&row->word[4]==0x1234&&row->word[7]==7);
 assert(a->nativeVisibilityQueriesF0==0xffffffff&&readsDone==start+22);
 assert(ActorSpawnNative6AA70(&lease,error,sizeof(error))&&fogReads==2);
 C1ActorEyeCache first=*cache;
 /* Retire the FS dictionary but leave the already populated actor-time cache. */
 ActorFaceTagReset();
 assert(!cod1FaceTagResources);
 row->word[2]=0;a->defaults.allocation.visibilitythreshold=0;s[0].rawGoal.entityGoal=ref;
 a->rawGoalCell07e4=0xadcd1100;
 assert(ActorSpawnNative6AA70(&lease,error,sizeof(error))&&fogReads==4);
 assert(!memcmp(&first,cache,sizeof(first))&&readsDone==start+22);
 assert(row->word[0]==1&&!row->word[1]&&row->word[2]==17050&&row->word[3]==17050&&row->word[4]==0x1234);
 assert(row->word[6]==17050&&!row->word[7]&&row->word[11]==13&&row->word[12]==0x71);
 assert(a->rawGoalCell07e4==0xadcd1101&&!a->goalObservationTail[0]&&a->goalObservationTail[1]==17050&&a->goalObservationTail[2]==17050);
 row->word[2]=0;++cache->lease.serial;
 assert(ActorSpawnNative6AA70(&lease,error,sizeof(error))&&fogReads==6);
 assert(!memcmp(&first,cache,sizeof(first))&&readsDone==start+24&&cod1FaceTagResources);
 assert(a->nativeVisibilityQueriesF0==0xffffffff);
 printf("sight denied=23 reads=%d fog=%d tick=%d head=%08x,%08x,%08x axis=%08x,%08x\n",
   readsDone-start,fogReads,cache->tick,as_bits(cache->origin[0]),as_bits(cache->origin[1]),as_bits(cache->origin[2]),
   as_bits(cache->forward[0]),as_bits(cache->forward[1]));
 ActorFaceTagReset();memset(&s[0].rawGoal.entityGoal,0,sizeof(ref));
 /* Keep the returned INIT owner and the row just written by visibility. */
 assert(ActorThreatMapOwner(&lease));
 CW_ResetRegistry();metadata(a,0,500,1300);
 s[0].defaults.scariness=1.0f;
 a->nativeThreatCount7c8=5;
 g_cod1PlayerNearAccuracy.value=.5f;g_cod1PlayerNearRange.value=800;
 g_cod1PlayerFarAccuracy.value=.1f;g_cod1PlayerFarRange.value=2000;
 assert(!s[0].enemy.epoch&&!s[0].nativeEnemyDeadline38&&!s[1].nativeAttackers3c);
 g_entities->flags|=FL_NOTARGET;
 assert(ActorSpawnNative6BA60(&lease,error,sizeof(error))&&!s[0].enemy.epoch);
 g_entities->flags&=~FL_NOTARGET;s[1].ignoreMe30=1;
 assert(ActorSpawnNative6BA60(&lease,error,sizeof(error))&&!s[0].enemy.epoch);
 s[1].ignoreMe30=0;
 for(unsigned b=0;b<10;b++){
  int oldDebug=g_cod1AIDebugThreat.integer;
  switch(b){
   case 0:g_cod1AIDebugThreat.integer=144;break;
   case 1:++cod1FaceFrames->gameFrame;break;
   case 2:++a->observationTargets[1].serial;break;
   case 3:++cod1SpawnControllerScope.program;break;
   case 4:s[0].nativeEnemyDeadline38=level.time;break;
   case 5:a->scriptStrings.weaponPresent=0;break;
   case 6:a->scriptStrings.weapon[0]='X';break;
   case 7:++a->scriptedController.initTask;break;
   case 8:s[0].enemyKnown=0;break;
   case 9:++cod1EntityGeneration[0];break;
  }
  assert(!ActorSpawnNative6BA60(&lease,error,sizeof(error)));
  switch(b){
   case 0:g_cod1AIDebugThreat.integer=oldDebug;break;
   case 1:--cod1FaceFrames->gameFrame;break;
   case 2:--a->observationTargets[1].serial;break;
   case 3:--cod1SpawnControllerScope.program;break;
   case 4:s[0].nativeEnemyDeadline38=0;break;
   case 5:a->scriptStrings.weaponPresent=1;break;
   case 6:a->scriptStrings.weapon[0]='P';break;
   case 7:--a->scriptedController.initTask;break;
   case 8:s[0].enemyKnown=1;break;
   case 9:--cod1EntityGeneration[0];break;
  }
  assert(!s[0].enemy.epoch&&!s[0].nativeEnemyDeadline38&&!s[1].nativeAttackers3c&&a->nativeThreatCount7c8==5);
 }
 assert(ActorSpawnNative6BA60(&lease,error,sizeof(error)));
 assert(ActorRefEqual(&s[0].enemy,&target.entity)&&s[0].nativeEnemyDeadline38==18050&&
    s[1].nativeAttackers3c==1&&!a->nativeThreatCount7c8);
 assert(!ActorSpawnNative6BA60(&lease,error,sizeof(error))&&s[1].nativeAttackers3c==1);
 printf("selected slot=%u deadline=%d count=%u denied=11 filtered=2\n",s[0].enemy.slot,s[0].nativeEnemyDeadline38,s[1].nativeAttackers3c);
 CW_ResetRegistry();
 assert(G_Cod1ActorRelease(&target,NULL,0)&&!s[0].enemy.epoch&&!s[0].nativeEnemyDeadline38);
 level.maxclients=0;level.clients=NULL;
}
static int retired;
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
            assert(m->revision==2&&frame->selected);exerciseSight();
        }else{
            assert(!memcmp(m,&before,sizeof(before))&&!memcmp(frame,&oldFrame,sizeof(oldFrame)));
            assert(a->defaults.cell0774==block);
        }
        assert(!memcmp(&graph,r,sizeof(graph)));check_projection();
    }
    memset(f,0,sizeof(*f));assert(!ActorSpawnControllerCurrent(f));
    level.time=17050;
}
void finish(void){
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
