/* Production entity host and callbacks, controlled early map and selection. */
#define G_Cod1MapTagView ProbeMapTagView
#define G_Cod1ScriptFrameEntered ProbeFrameEntered
#define G_Cod1MapReceiverView ObserveView
#define G_Cod1GscPreparedActorLeaves ProbeLeaves
#define G_Cod1GscPreparedBankLive ProbeBankLive
#define G_Cod1GscPreparedBankCurrent ProbeBankCurrent
#define G_Cod1GscPreparedBankCopy ProbeBankCopy
#define G_Cod1GscFeature47 ProbeFeature
#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
#include <xmmintrin.h>
static int provideModel(const cod1ScriptModelRequest_t*,cod1ScriptModelResult_t*);
static int provideTag(const cod1ScriptTagRequest_t*,cod1ScriptTagResult_t*);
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
extern int wide,fault,variant,reuse;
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
    withModel=fault==4||fault==5||(fault>=9&&fault<=12)||fault==14||fault==16||fault==19;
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
static GscEntityRef former={77,144,2};
static ScriptModelThreadOwner previous;
static unsigned rebirths,methods,staleRequests,incompatible;
static void replaceProp(void){
    gentity_t*e=g_entities+144;
    ScriptModelThreadOwner*r=scriptModelThreads+144;
    memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));
    e->inuse=qtrue;e->s.number=144;e->r.svFlags=SVF_NOCLIENT;
    if(!reuse)return;
    cod1EntityGeneration[144]=former.generation;
    e->classname=variant&1?"script_origin":"script_model";
    e->s.eType=ET_GENERAL;e->s.density=variant&1?0:COD1_SCRIPT_MODEL_NET_MARKER;
    ScriptModelThreadBorn(&former);
    assert(r->kind==1+(variant&1)&&ScriptModelThreadCurrent(&former,2));
    previous=*r;
    assert(G_Cod1EntityFree(&former)&&G_Cod1ScriptTreeBeforeClear(&former));
    memset(e,0,sizeof(*e));e->s.number=144;e->inuse=qtrue;e->r.svFlags=SVF_NOCLIENT;
    G_Cod1EntityBorn(e);
    assert(cod1EntityGeneration[144]==3&&!G_Cod1EntitySameAllocation(&former));
    assert(!memcmp(&previous,r,sizeof(*r))&&r->born&&!r->broken);
    ++rebirths;
}
static void methodTest(const GscEntityRef*r,uint64_t id,int now,int(*cur)(void*),void*p,int method){
    GscEntityRef copy=*r;
    assert(MapSessionLookReceiverMethod(r,id,now,cur,p)==method);
    assert(!MapSessionLookReceiverMethod(&copy,id,now,cur,p));
    assert(!MapSessionLookReceiverMethod(r,id+1,now,cur,p));
    assert(!MapSessionLookReceiverMethod(r,id,now+1,cur,p));
    assert(!MapSessionLookReceiverMethod(r,id,now,cur,(void*)((uintptr_t)p-1)));
    assert(MapSessionLookReceiverMethod(r,id,now,cur,p)==method);
    methods++;
}
static void load_test(cod1ActorBankOwner_t*b){
    ActorPoolReset();cod1EntityReady=0;
    level.time=17050;level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1ActorSerial=44;cod1EntityGeneration[144]=3;
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    g_entities[144].r.svFlags=SVF_NOCLIENT;
    replaceProp();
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

static uint32_t firstWords[41];
void compareTagRows(void){
    uint32_t v[41],res[19];unsigned count=0;
    FILE*h=fopen("tags.bin","rb");assert(h);
    while(fread(v,4,41,h)==41){
        float row[4][3],o[3],a[3],m[16],angles[3];
        if(!count)memcpy(firstWords,v,sizeof(v));
        memcpy(o,v,12);memcpy(a,v+3,12);
        for(int j=0;j<4;j++)memcpy(row[j],v+6+4*j,12);
        unsigned savedMx=_mm_getcsr();unsigned short savedCW,after,odd=0x077f;
        __asm fnstcw savedCW
        __asm fldcw odd
        _mm_setcsr(0xbfc0);
        assert(ScriptTagWorld(o,a,row,m));
        assert(ScriptTagAngles(m,angles));
        __asm fnstcw after
        assert(after==odd&&_mm_getcsr()==0xbfc0);
        _mm_setcsr(savedMx);
        __asm fldcw savedCW
        memcpy(res,m,64);memcpy(res+16,angles,12);
        assert(!memcmp(res,v+22,sizeof(res)));
        count++;
    }
    assert(count==2048&&!ferror(h));fclose(h);
    printf("PC53 compared=%u matrices=%u angles=%u fp-restored=%u\n",count,count*16,count*3,count);
}
static GscEntityRef prop={77,145,3};
static c1dtTopology_t top;
static c1mrResource_t resource;
static int lookups,samples,validTags,tagCalls,sent,expiredTags,frameOk;
static int(*tagCurrent)(void*);
static void*tagCtx;
static const GscActorLookRequest*activeTag;
static GscActorLookReply*activeOut;
static char*failureBuffer;
static size_t failureCap;
static int reentry;
int ProbeFrameEntered(void){return frameOk&&!level.spawning&&!level.restarted&&level.time==17050;}
static int provideModel(const cod1ScriptModelRequest_t*q,cod1ScriptModelResult_t*out){
    assert(q->version==COD1_TREE_API&&q->bytes==sizeof(*q));
    assert(q->modelIndex==107&&!strcmp(q->path,"xmodel/chessgame_animnode")&&q->gameTime==17050);
    assert(q->key.slot==145&&q->key.epoch==77&&q->key.generation==3&&q->key.lease&&q->expected<2);
    memset(out,0,sizeof(*out));
    out->version=q->version;out->bytes=sizeof(*out);out->frame=47;
    out->topology=81+q->expected;out->revision=q->expected+1;
    return COD1_DOBJ_OK;
}
static void readAsset(const char*path,unsigned char*buf,int n){
    uint32_t length;
    printf("?%s\n",path);
    assert(fread(&length,4,1,stdin)==1&&length==(unsigned)n);
    assert(fread(buf,1,n,stdin)==n);
}
static void setupTag(void){
    unsigned char head[80],parts[124];c1dtModelInput_t in={0};
    gentity_t*e=g_entities+prop.slot;
    ScriptModelThreadOwner*r=scriptModelThreads+prop.slot;
    readAsset("xmodel/chessgame_animnode",head,80);
    readAsset("xmodelparts/chessgame_animnode1",parts,124);
    assert(C1MR_DecodeResource("xmodel/chessgame_animnode",head,80,"chessgame_animnode1",parts,124,&resource));
    in.resource=&resource;in.tagName="";
    assert(C1DT_Build(&in,1,&top)==C1DT_OK&&top.boneCount==3);
    lookups=samples=validTags=tagCalls=sent=expiredTags=reentry=0;
    tagCurrent=NULL;frameOk=1;
    level.num_entities=146;level.framenum=83;cod1EntityGeneration[prop.slot]=3;
    memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));e->s.number=145;e->inuse=qtrue;
    e->classname="script_model";e->s.eType=ET_GENERAL;e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
    ScriptModelThreadBorn(&prop);
    assert(ScriptModelThreadCurrent(&prop,3)&&ScriptTreeBeginLease(&prop,r));
    e->s.modelindex=107;e->model="xmodel/chessgame_animnode";e->r.linked=qtrue;
    memcpy(e->r.currentOrigin,firstWords,12);memcpy(e->r.currentAngles,firstWords+3,12);
    assert(ScriptTreeRefresh(&prop,r));
    assert(!cod1ActorByEntity[prop.slot]&&!cod1SentientByEntity[prop.slot]);
}
void exercise(const GscPlacedInitRun*t){
    assert(t->entry.task_serial&&t->entry.status==GSC_ENTITY_ENTRY_RETURNED);
    assert(installed==1&&lookCount==1);
    setupTag();
}
static int provideTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){
    ScriptModelThreadOwner*r=scriptModelThreads+145;
    gentity_t*e=g_entities+145;
    assert(activeTag&&activeOut&&cod1ActorLookOperation.busy&&tagCurrent(tagCtx));
    assert(q->version==COD1_SCRIPT_TAG_API&&q->bytes==sizeof(*q));
    assert(q->model.version==COD1_TREE_API&&q->model.bytes==sizeof(q->model));
    assert(!q->cursor&&!q->space.definition&&q->model.gameTime==17050&&q->model.modelIndex==107);
    assert(!strcmp(q->model.path,e->model)&&!memcmp(&q->model.key,&r->tree.key,sizeof(r->tree.key)));
    assert(q->model.expected==r->tree.revision&&q->model.topology==r->tree.topology);
    assert(!strcmp(q->name,activeTag->tag));
    int index=CDS_Index(&top,q->name);
    memset(out,0,sizeof(*out));
    out->version=q->version;out->bytes=sizeof(*out);
    out->topology=q->model.topology;out->revision=q->model.expected;out->frame=47;
    if(q->expectedIndex==-1){
        lookups++;
        if(variant==6){assert(index==COD1_DOBJ_TAG_ABSENT);out->index=-1;return index;}
        assert(index==2);out->index=index;
        if(variant==7)return COD1_DOBJ_UNAVAILABLE;
        if(variant==8)out->index=128;
        if(variant==9)out->hasMatrix=1;
        if(variant==10)out->frame=0;
        return COD1_DOBJ_OK;
    }
    assert(q->expectedIndex==index&&index==2&&samples<lookups);
    ++samples;out->index=index;out->hasMatrix=1;
    for(int k=0;k<4;k++)memcpy(out->matrix[k],firstWords+6+4*k,12);
    switch(variant){
    case 5:{
        const GscActorLookHost*h=G_Cod1ActorLookHost();
        GscActorLookReply old=*activeOut;
        assert(!h->invoke(NULL,activeTag,activeOut,failureBuffer,failureCap,tagCurrent,tagCtx));
        assert(!memcmp(activeOut,&old,sizeof(old)));reentry++;break;
    }
    case 11:out->frame++;break;
    case 12:out->topology++;break;
    case 13:out->revision++;break;
    case 14:out->hasMatrix=0;break;
    case 15:out->matrix[3][0]=NAN;break;
    case 16:e->r.currentOrigin[2]+=1;break;
    case 17:((GscActorLookRequest*)activeTag)->tag[1]='?';break;
    case 18:++cod1GenericMapPeer;break;
    case 19:++r->tree.revision;break;
    case 20:out->index=1;break;
    case 21:return COD1_DOBJ_STALE;
    case 22:++cod1EntityGeneration[145];break;
    case 23:++level.framenum;break;
    case 24:++r->playback.cursor;break;
    case 25:cod1ActorLookOperation.cancelled=1;break;
    case 26:frameOk=0;break;
    }
    return COD1_DOBJ_OK;
}
static void tagCallback(int(*cur)(void*),void*p){
    assert(cur&&p&&cur(p)==1);
    if(tagCurrent){assert(p!=tagCtx&&!tagCurrent(tagCtx));++expiredTags;}
    tagCurrent=cur;tagCtx=p;
}
static int validateTag(const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){
    const GscActorLookHost*h=G_Cod1ActorLookHost();GscEntityRef copy=*r;
    assert(!memcmp(&prop,r,sizeof(prop))&&id==ready.instance&&now==level.time);
    tagCallback(cur,p);
    assert(!h->validate(NULL,&copy,id,now,e,n,cur,p));rejected++;
    assert(!h->validate(NULL,r,id,now,e,n,cur,(void*)((uintptr_t)p-1)));rejected++;
    if(variant==30)scriptModelThreads[145].broken=1;
    if(variant==31)g_entities[145].classname="script_origin";
    int ok=h->validate(NULL,r,id,now,e,n,cur,p);
    if(ok!=(variant<30))printf("tag validation case=%d ok=%d error=%s\n",variant,ok,e);
    assert(ok==(variant<30));
    if(!ok)return 0;
    validTags++;assert(!MapSessionLookReceiverMethod(r,id,now,cur,p));
    assert(!h->validate(NULL,r,id,now,e,n,cur,p));rejected++;
    if(variant==27)++scriptModelThreads[145].tree.revision;
    if(variant==28)++scriptModelThreads[145].tree.key.lease;
    if(variant==29)++scriptModelThreads[145].tree.topology;
    return ok;
}
static int invokeTag(const GscActorLookRequest*q,GscActorLookReply*out,char*e,size_t n,int(*cur)(void*),void*p){
    const GscActorLookHost*h=G_Cod1ActorLookHost();
    GscActorLookRequest copy=*q;GscActorLookReply before=*out;
    C1ScriptTagCache saved=scriptTagCache;
    assert(!memcmp(&prop,&q->entity,sizeof(prop))&&q->runtime_identity==ready.instance&&q->catalog_identity==ready.space);
    int angle=q->method==GSC_ACTOR_LOOK_TAG_ANGLES;
    assert(angle==((tagCalls==0)==(variant==1)));
    assert(++tagCalls==validTags);
    tagCallback(cur,p);
    assert(!h->invoke(NULL,&copy,out,e,n,cur,p));rejected++;
    assert(!h->invoke(NULL,q,out,e,n,cur,(void*)((uintptr_t)p-1)));rejected++;
    assert(!h->invoke(NULL,q,(GscActorLookReply*)&scriptTagCache,e,n,cur,p));rejected++;
    assert(!memcmp(&before,out,sizeof(before)));
    activeTag=q;activeOut=out;failureBuffer=e;failureCap=n;
    int ok=h->invoke(NULL,q,out,e,n,cur,p);
    activeTag=NULL;activeOut=NULL;
    if(ok!=(variant<=5))printf("tag invoke case=%d ok=%d error=%s\n",variant,ok,e);
    assert(ok==(variant<=5)&&!cod1ActorLookOperation.busy);
    if(ok){
        assert(out->kind==GSC_ACTOR_LOOK_RESULT_VECTOR&&!out->boolean);
        assert(!memcmp(out->vector_bits,firstWords+(angle?38:34),12));
        assert(!h->invoke(NULL,q,out,e,n,cur,p));rejected++;
        assert(!memcmp(scriptTagCache.world,firstWords+22,64));
        sent++;
        if(tagCalls==1&&variant==3)g_entities[145].r.currentOrigin[0]+=100;
        if(tagCalls==1&&variant==4)assert(ScriptTreeRefresh(&prop,scriptModelThreads+145));
    }else{
        assert(!memcmp(&before,out,sizeof(before))&&!memcmp(&saved,&scriptTagCache,sizeof(saved)));
        if(variant==6)assert(strstr(e,"not found"));
    }
    if(variant==18)--cod1GenericMapPeer;
    return ok;
}

static int check(void*u,const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){
    if(variant>=32&&installed){
        const GscActorLookHost*h=G_Cod1ActorLookHost();
        const int toActor=variant==32;
        assert(r->slot==(toActor?144:145)&&installed==1&&lookCount==1&&reuse);
        methodTest(r,id,now,cur,p,toActor?GSC_ACTOR_LOOK_TAG_ORIGIN:GSC_ACTOR_LOOK_NODES);
        ScriptModelThreadOwner current=scriptModelThreads[r->slot];
        C1ActorLookClock clk=cod1ActorLookClocks[0];
        c1XAnimTree_t header=cod1ActorXAnim[0].tree;
        assert(!h->validate(NULL,r,id,now,e,n,cur,p));
        assert(!memcmp(&current,scriptModelThreads+r->slot,sizeof(current))&&!lookups&&!samples&&!sent);
        assert(!memcmp(&clk,cod1ActorLookClocks,sizeof(clk))&&!memcmp(&header,&cod1ActorXAnim[0].tree,sizeof(header)));
        ++incompatible;
        return 0;
    }
    methodTest(r,id,now,cur,p,r->slot==144?GSC_ACTOR_LOOK_NODES:
        ((tagCalls==0)==(variant==1)?GSC_ACTOR_LOOK_TAG_ANGLES:GSC_ACTOR_LOOK_TAG_ORIGIN));
    if(reuse&&r->slot==144){
        const GscActorLookHost*h=G_Cod1ActorLookHost();char err[256]={0};
        assert(!h->validate(NULL,&former,id,now,err,sizeof(err),cur,p));
        assert(!ScriptModelThreadCurrent(r,r->generation));
        assert(!memcmp(&previous,scriptModelThreads+144,sizeof(previous)));
        ++staleRequests;
    }
    if(r->slot==145)return validateTag(r,id,now,e,n,cur,p);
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
    assert(!MapSessionLookReceiverMethod(r,id,now,cur,p));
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
    if(q->entity.slot==145)return invokeTag(q,out,e,n,cur,p);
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

void finish(void){
    if(reuse)assert(!memcmp(&previous,scriptModelThreads+144,sizeof(previous)));
    if(oldCurrent){assert(!oldCurrent(oldCtx));++expired;}
    if(tagCurrent){assert(!tagCurrent(tagCtx));++expiredTags;}
    assert(installed==1&&expired==2&&expiredTags==(variant<6?4:variant<30?2:variant<32?1:0));
    assert(lookups==(variant>=27?0:variant==2||variant==4?2:1));
    assert(samples==(variant>=27||(variant>=6&&variant<=10)?0:variant==2||variant==4?2:1));
    assert(reentry==(variant==5)&&sent==(variant<6?2:0));
    assert(!cod1ActorByEntity[145]&&!cod1SentientByEntity[145]&&cod1ActorXAnim->tree.live);
    printf("tag wide=%d case=%d accepted=%d calls=%d lookups=%d samples=%d sent=%d expired=%d rejected=%d reentry=%d\n",
        wide,variant,validTags,tagCalls,lookups,samples,sent,expiredTags,rejected,reentry);
    memset(scriptModelThreads+145,0,sizeof(*scriptModelThreads));
    memset(g_entities+145,0,sizeof(*g_entities));frameOk=0;
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorLookReset();ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count&&!scriptTagCache.model.key.lease);
    gscTestSession=NULL;
}
void reuseResult(void){
    printf("reused=%u stale=%u inverted=%u methods=%u deniedMethod=%u\n",rebirths,staleRequests,incompatible,methods,methods*4);
    assert(rebirths==136&&staleRequests==136&&incompatible==8&&methods==576);
}
