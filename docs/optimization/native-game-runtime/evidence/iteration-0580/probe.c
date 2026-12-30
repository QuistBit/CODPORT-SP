/* Production entity host and callbacks, controlled early map and selection. */
#define G_Cod1LinkReadStamp ProbeLinkReadStamp
#define G_Cod1ScriptModelResolve ProbeResolve
#define G_Cod1MapPrefixView ProbePrefixView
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
static void configRead(void);
static unsigned debugReads,links,refreshes,resolutions,denials,fail;
static char names[13][64];
#undef G_Cod1ScriptModelResolve
int G_Cod1ScriptModelResolve(const char*,const char**);
int ProbeResolve(const char*path,const char**out){++resolutions;return G_Cod1ScriptModelResolve(path,out);}
static int provideTag(const cod1ScriptTagRequest_t*,cod1ScriptTagResult_t*);
static void linkService(gentity_t*);
static int recordEnabled;
static int provideSample(const cod1PlayRequest_t*,cod1PlayResult_t*);
static void observeRecord(const char*);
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


static GscEntityRef prop={77,145,3};
static ScriptModelThreadOwner *target=scriptModelThreads+145;
static gentity_t *world=g_entities+145;
static int frameOk,mapOk;
static char *tags[]={"","tag_a","tag_b","tag_c"};
static int currentPart(void *map){return map==&prop && mapOk;}
int partMethod(void*u,const GscEntityRef*r,uint32_t m,const GscStringCastValue*a,int n,char*e,size_t size){
    assert(!u);
    return G_Cod1CampaignEntityMethod(r,m,a,n,e,size,currentPart,&prop);
}
int ProbeFrameEntered(void){return frameOk&&!level.spawning&&!level.restarted&&level.time==17050;}
static void denyNested(void){
    char error[128]={0};
    assert(!partMethod(NULL,&prop,GSC_ENTITY_METHOD_DETACH_ALL,NULL,0,error,sizeof(error)));
    assert(!ScriptTreeSetModel(&prop,names[1]));denials+=2;
}
static void configRead(void){
    if(fail==1){mapOk=0;fail=0;}
    else if(fail==2){level.framenum++;fail=0;}
    else if(fail==3){frameOk=0;fail=0;}
    else if(fail==4){cod1EntityGeneration[prop.slot]++;fail=0;}
    else if(fail==5){target->tree.revision++;fail=0;}
    else if(fail==6){world->s.density=0;fail=0;}
    else if(fail==7){fail=0;denyNested();}
}
static int provideModel(const cod1ScriptModelRequest_t*q,cod1ScriptModelResult_t*out){
    assert(q->key.slot==145&&q->key.epoch==77&&q->key.generation==3&&q->key.lease&&q->gameTime==17050);
    assert(target->loading&&q->modelIndex==world->s.modelindex&&!strcmp(q->path,names[q->modelIndex]));
    assert(q->topology==target->tree.topology&&q->expected==target->tree.revision);
    if(target->parts.count){
        const cod1ScriptComposition_t*c=(const cod1ScriptComposition_t*)q;
        assert(q->version==COD1_SCRIPT_COMPOSITION_API&&q->bytes==sizeof(*c));
        assert(!memcmp(&c->parts,&target->parts,sizeof(c->parts)));
    }else assert(q->version==COD1_TREE_API&&q->bytes==sizeof(*q));
    denyNested();refreshes++;
    memset(out,0,sizeof(*out));
    out->version=COD1_TREE_API;out->bytes=sizeof(*out);out->frame=47;
    out->revision=q->expected+1;out->topology=q->modelIndex?81+q->expected:0;
    if(fail==8){fail=0;return COD1_DOBJ_STALE;}
    if(fail==9){fail=0;out->revision--;}
    if(fail==10){fail=0;out->topology=999;}
    if(fail==11){fail=0;target->parts.part[0].index++;}
    if(fail==12){fail=0;frameOk=0;}
    return COD1_DOBJ_OK;
}
static void setProp(unsigned n,int selected){
    level.num_entities=146;level.framenum=83;cod1EntityGeneration[prop.slot]=3;
    frameOk=mapOk=1;links=refreshes=resolutions=0;
    memset(world,0,sizeof(*world));memset(target,0,sizeof(*target));world->s.number=145;world->inuse=qtrue;
    world->classname="script_model";world->s.eType=ET_GENERAL;world->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
    ScriptModelThreadBorn(&prop);
    assert(ScriptModelThreadCurrent(&prop,3));
    if(n){world->s.modelindex=n;world->model=names[n];}
    if(selected||n){
        assert(ScriptTreeBeginLease(&prop,target));
        target->tree.revision=8;target->tree.topology=n?40:0;
        assert(G_Cod1ScriptTreeCurrent(&prop,&target->tree));
    }
}
static cod1ScriptParts_t decode(const unsigned char *p){
    cod1ScriptParts_t list={0};
    for(int i=0;i<7;i++,p+=2){
        if(!p[0]){assert(!p[1]);continue;}
        assert(i==(int)list.count++&&p[0]<=12&&p[1]&&p[1]<=4);
        list.part[i].index=p[0];strcpy(list.part[i].path,names[p[0]]);
        strcpy(list.part[i].tag,tags[p[1]-1]);
    }
    return list;
}
static void compare(void){
    FILE*f=fopen("../iteration-0578/parts.bin","rb");assert(f);
    unsigned char v[40];
    unsigned rows=0,total=0,totalRes=0,totalLinks=0;
    while(fread(v,1,40,f)==40){
        char err[512]={0};GscStringCastValue args[3]={0};
        setProp(v[0],v[1]);
        target->parts=decode(v+12);
        cod1ScriptParts_t after=decode(v+26);
        GscTreeModel prior=target->tree;
        args[0].type=args[1].type=1;args[2].type=99;
        strcpy(args[0].string,names[v[3]]);strcpy(args[1].string,tags[v[4]]);
        if(v[6])_strupr(args[0].string);if(v[7])_strupr(args[1].string);
        int rc=v[2]?partMethod(NULL,&prop,v[2],args,v[5],err,sizeof(err)):
            ActorScriptSetModel(NULL,&prop,args[0].string,err,sizeof(err));
        if(rc!=v[9])printf("row=%u rc=%d expected=%d error=%s\n",rows,rc,v[9],err);
        assert(rc==v[9]&&(rc||err[0])&&!target->loading&&!target->editing&&!target->broken);
        assert(v[8]==world->s.modelindex&&refreshes==v[10]&&resolutions==v[11]&&links==(!v[2]));
        assert(!memcmp(&target->parts,&after,sizeof(after)));
        assert(!prior.key.lease||!memcmp(&target->tree.key,&prior.key,sizeof(prior.key)));
        assert(target->tree.revision==prior.revision+v[10]&&!!target->tree.topology==!!v[8]);
        total+=refreshes;totalRes+=resolutions;totalLinks+=links;rows++;
    }
    assert(feof(f)&&fclose(f)==0);
    printf("original=%u refresh=%u resolved=%u linked=%u nested=%u\n",rows,total,totalRes,totalLinks,denials);
    assert(rows==2256&&total==1940&&totalRes==544&&totalLinks==128&&denials==3880);
}
static void drifts(void){
    for(int i=1;i<=12;i++){
        GscStringCastValue args[2]={0};char error[512]={0};
        args[0].type=1;strcpy(args[0].string,names[3]);
        setProp(0,1);fail=i;
        int rc=partMethod(NULL,&prop,GSC_ENTITY_METHOD_ATTACH,args,1,error,sizeof(error));
        assert(rc==(i==7)&&!fail&&!target->loading&&!target->editing);
        if(i<7)assert(!refreshes&&!target->parts.count);
        else if(i==7)assert(refreshes==1&&target->parts.count==1&&!target->broken);
        else assert(refreshes==1&&target->broken);
    }
    printf("callback refused=11 reentrant=1\n");
}
#include "controls.inc"
#include "record.inc"
void exercise(const GscPlacedInitRun*t){
    static unsigned calls;
    assert(t->entry.task_serial&&t->entry.status==GSC_ENTITY_ENTRY_RETURNED);
    assert(installed==1&&lookCount==1);
    if(!calls++){
        for(unsigned i=1;i<=12;i++)sprintf(names[i],"xmodel/test_%02u",i);
        compare();drifts();brushControls();recordControls();
    }
    setProp(0,variant==0);
}
static int check(void*u,const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){
    assert(r->slot==144);methodTest(r,id,now,cur,p,GSC_ACTOR_LOOK_NODES);
    if(reuse&&r->slot==144){
        const GscActorLookHost*h=G_Cod1ActorLookHost();char err[256]={0};
        assert(!h->validate(NULL,&former,id,now,err,sizeof(err),cur,p));
        assert(!ScriptModelThreadCurrent(r,r->generation));
        assert(!memcmp(&previous,scriptModelThreads+144,sizeof(previous)));
        ++staleRequests;
    }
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
    static const unsigned expected[]={6,4,3,8,0,2},count[]={0,2,0,7,0,0},linked[]={1,2,1,1,0,0};
    assert(installed==1&&expired==2&&refreshes==expected[variant]&&target->parts.count==count[variant]);
    assert(!target->loading&&!target->editing&&!target->broken&&links==linked[variant]);
    assert(!cod1ActorByEntity[145]&&!cod1SentientByEntity[145]&&cod1ActorXAnim->tree.live);
    printf("parts wide=%d case=%d refresh=%u count=%u links=%u\n",wide,variant,refreshes,target->parts.count,links);
    memset(scriptModelThreads+145,0,sizeof(*scriptModelThreads));
    memset(g_entities+145,0,sizeof(*g_entities));frameOk=0;
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorLookReset();ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count&&!scriptTagCache.model.key.lease);
    gscTestSession=NULL;
}
