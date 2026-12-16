/* A real Game component. Engine replies and small GSC programs are supplied.
 * Read state at trap boundaries. No success certificate is produced here. */
#define G_Cod1DirectFogVisibility TestFog
#include "g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include "sample.h"

static int warnings,warn_cancel,current_mode;
static GscEntityRef placed;
static GscSession*session;
static uint64_t sid,pin;
static int available,pc,retired,type,activeHooks,reentered;
static GscNodeScriptRef script_ref;
static const GscActorBootstrapServices*live;
void setup_player(void);
void dllEntry(int (QDECL *)(int,...));
static int nested_owner(void*context){abort();return 0;}
static int current(uint64_t n){
    if(current_mode==1)clip_current();
    if(current_mode==2)++level.clients[0].ps.persistant[PERS_SPAWN_COUNT];
    if(current_mode==3)++cod1EntityGeneration[0];
    if(current_mode==4)++g_entities[0].health;
    if(current_mode==5)++level.time;
    if(current_mode==6){
        GscEntityRef r={cod1EntityEpoch,0,1};GscStringCastValue out={0};
        assert(!G_Cod1PlayerHealthFieldRead(&r,"health",&out,NULL,0,nested_owner,NULL));
    }
    return available&&n&&n==cod1EntityEpoch&&cod1EntityReady;}
int validate(const GscEntityRef*r){return r&&G_Cod1EntitySameAllocation(r);}
qboolean TestFog(cod1DirectFogVisibility_t*out){abort();}
static GscEntityFieldHost modelFields;
static int modelMode,modelCalls;
static GscEntityRef modelRef;
static void makeModel(int idx){
    gentity_t*e=g_entities+156;
    if(level.num_entities<=156)level.num_entities=157;
    memset(e,0,sizeof(*e));
    e->inuse=1;e->s.number=156;cod1EntityGeneration[156]=7;
    e->s.eType=ET_GENERAL;e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
    e->classname="script_model";e->model="xmodel/stale_path";e->s.modelindex=idx;
    assert(G_Cod1EntityCapture(e,&modelRef));
}
static void reply(int key,char*text,int size){
    gentity_t*e=g_entities+156;
    assert(key==CS_MODELS+e->s.modelindex&&size==MAX_STRING_CHARS);
    assert(key>=CS_MODELS&&key<CS_MODELS+MAX_MODELS);
    ++modelCalls;
    if(e->s.modelindex)sprintf(text,"xmodel/Case%03d",e->s.modelindex);
    else *text=0;
    switch(modelMode){
    case 1:++cod1EntityGeneration[156];break;
    case 2:++e->s.modelindex;break;
    case 3:++level.time;break;
    case 4:clip_current();break;
    case 5:++modelRef.generation;break;
    case 6:e->classname="script_origin";break;
    case 7:e->s.density=0;break;
    case 8:memset(text,'A',size);break;
    case 9:memset(text,'A',size-1);text[size-1]=0;break;
    case 10:e->r.contents=1;break;
    case 11:{
        GscStringCastValue out={0};out.integer=99;
        assert(!modelFields.read(NULL,&modelRef,"model",&out,NULL,0)&&out.integer==99);
        break;}
    case 12:e->inuse=0;break;
    case 13:level.restarted=1;break;
    case 14:cod1SentientByEntity[156]=1;break;
    case 15:cod1ActorByEntity[156]=1;break;
    case 16:cod1EntityReady=0;break;
    case 17:e->r.svFlags|=SVF_CASTAI;break;
    case 18:++e->s.frame;break;
    }
}
void bind_actors(GscSessionActorBootstrapHost*);
uint32_t G_Cod1TriggerMultipleContents(int);
static void tokenpair(const char *k,const char *v){
    int i=level.numSpawnVars++;
    assert(i<MAX_SPAWN_VARS);
    const char*input[2]={k,v};
    for(int j=0;j<2;j++){
        size_t n=strlen(input[j])+1;assert(n+level.numSpawnVarChars<=MAX_SPAWN_VARS_CHARS);
        level.spawnVars[i][j]=level.spawnVarChars+level.numSpawnVarChars;
        memcpy(level.spawnVars[i][j],input[j],n);level.numSpawnVarChars+=(int)n;
    }
}
static void resetvars(void){level.numSpawnVars=level.numSpawnVarChars=0;}
typedef struct {char key[64],text[128];} TextPair;
typedef struct {unsigned slot;int prev;unsigned tag,bits;int last;} CountCase;
static char classNames[149][64],keyText[COD1_BSP_DECLARATION_TEXT_MAX];
static TextPair chat[2][6];
static CountCase cases[432];
static GscBspEntityBatch batch;
static GscEntityRef chatRefs[2];
static int exactNames,bindCount,linkCount;
extern void dialogue_trigger(gentity_t*,const GscEntityRef*);
static const char*property(int i,const char*key){
    for(int j=0;j<6;j++)if(!strcmp(chat[i][j].key,key))return chat[i][j].text;
    abort();
}
static void dialogue_setup(void){
    FILE*f=fopen("private.bin","rb");assert(f);unsigned n;
    assert(fread(&n,4,1,f)&&n==149&&sizeof(TextPair)==192&&sizeof(CountCase)==20);
    assert(fread(classNames,64,n,f)==n&&fread(chat,sizeof(chat),1,f)&&fread(cases,sizeof(cases),1,f));
    assert(fgetc(f)==EOF);fclose(f);
    f=fopen("keys.bin","rb");assert(f);size_t length=fread(keyText,1,sizeof(keyText),f);assert(feof(f));fclose(f);
    level.spawning=qtrue;cod1EntityReady=0;
    assert(G_Cod1EntitySelectBspFieldDeclarationText(keyText,length,NULL,0));
    assert(G_Cod1BspFieldsBegin());
    {
        GscEntityRef ref;assert(G_Cod1EntityCapture(g_entities+142,&ref));
        cod1BspEntityRecord_t rec;resetvars();
        for(int k=0;k<6;k++){
            char key[64],value[128];
            assert(G_Cod1SpawnerRawField(&ref,k,key,sizeof(key),value,sizeof(value),NULL,0));
            tokenpair(key,value);
        }
        assert(G_Cod1BspFieldsStage(&ref,1,&rec)&&rec.spawner&&rec.count==3);
        assert(G_Cod1BspFieldsCommit(&ref,&rec));
        assert(G_Cod1EntityCapture(g_entities+143,&ref));
        assert(G_Cod1BspFieldsStage(&ref,1,&rec)&&!rec.epoch&&!rec.spawner&&!rec.count);
        assert(G_Cod1BspFieldsCommit(&ref,&rec));
    }
    exactNames=bindCount=linkCount=0;level.num_entities=156;
    for(int i=0;i<2;i++){
        gentity_t*e=g_entities+154+i;
        e->inuse=1;e->s.number=154+i;cod1EntityGeneration[e->s.number]=4;
        e->classname=(char*)property(i,"classname");e->targetname=(char*)property(i,"targetname");
        e->model=(char*)property(i,"model");e->spawnflags=atoi(property(i,"spawnflags"));
        assert(G_Cod1EntityCapture(e,chatRefs+i));resetvars();
        for(int j=0;j<6;j++)tokenpair(chat[i][j].key,chat[i][j].text);
        cod1BspEntityRecord_t rec;
        assert(G_Cod1BspFieldsStage(chatRefs+i,0,&rec)&&rec.count==1);
        assert(!strcmp(rec.fields[0].name,"script_animname"));
        dialogue_trigger(e,chatRefs+i);
        assert(G_Cod1BspFieldsCommit(chatRefs+i,&rec));
    }
    assert(bindCount==2&&linkCount==2);resetvars();level.spawning=qfalse;cod1EntityReady=1;
    assert(G_Cod1BspFieldsTake(&batch)&&batch.count==5);
}
int start_exact(GscSession*s,uint64_t id,char*e,size_t size){
    return gsc_session_start_with_bsp_fields(s,id,5000,&batch,e,size);
}
void check_name(const char*line){
    assert(exactNames>=0&&exactNames<2);
    assert(!strcmp(line,property(exactNames,"script_animname")));exactNames++;
}
/* Extracted field group has the real spawner, entity and item conversion
 * paths. Isolate item claims and the external map lease at their boundary. */
static int gscOrdinaryBspSelected,grantMap,collision,itemRead,itemWrite,denyItem;
static int32_t itemValue;
static int GscMapItemCurrent(void*u){return grantMap;}
static int test_item_owns(const GscEntityRef*r){
    return r&&G_Cod1EntitySameAllocation(r)&&(r->slot==157||(collision&&r->slot==142));
}
static int test_item_get(const GscEntityRef*r,int32_t*out,char*e,size_t size){
    assert(r->slot==157&&test_item_owns(r));++itemRead;if(denyItem)return 0;*out=itemValue;return 1;
}
static int test_item_set(const GscEntityRef*r,int32_t value,char*e,size_t size){
    assert(r->slot==157&&test_item_owns(r));++itemWrite;if(denyItem)return 0;itemValue=value;return 1;
}
#define G_Cod1ItemLifecycleOwns test_item_owns
#define G_Cod1ItemLifecycleGetCount test_item_get
#define G_Cod1ItemLifecycleSetCount test_item_set
#include "field_group.inc"
#undef G_Cod1ItemLifecycleOwns
#undef G_Cod1ItemLifecycleGetCount
#undef G_Cod1ItemLifecycleSetCount
extern void switch_mixed(GscSession*,GscSessionActorBootstrapHost*,const GscEntityFieldHost*,const GscEntityFieldHost*);
extern GscEntityFieldHost open_mixed(void);
extern void disturb_mixed(int);
extern void close_mixed(int);
void link_count(GscSession*s,GscSessionActorBootstrapHost*a){
    gscOrdinaryBspSelected=grantMap=1;itemRead=itemWrite=collision=denyItem=0;itemValue=29;
    switch_mixed(s,a,GscMapItemFieldHost(),GscMapCountFieldHost());
}
static void check_count(int vm){
    GscEntityFieldHost h=open_mixed();void*u=h.user;
    GscEntityRef s={cod1EntityEpoch,142,3},item={cod1EntityEpoch,157,1};
    GscStringCastValue out,x,before;
    uint64_t intake=G_Cod1SpawnerIntakeIdentity(&s);assert(intake);
    for(int i=0;i<432;i++){
        CountCase*c=cases+i;gentity_t*body=g_entities+s.slot;
        body->count=c->prev;
        assert(h.classify(u,&s,"cOuNt",NULL,0)==1);
        assert(h.read(u,&s,"Count",&out,NULL,0)&&out.type==5&&out.integer==c->prev);
        int prevTime=body->nextthink;memset(&x,0,sizeof(x));x.type=c->tag;
        if(x.type==5)memcpy(&x.integer,&c->bits,4);else{assert(x.type==4);memcpy(&x.number,&c->bits,4);}
        assert(h.write(u,&s,"CoUnT",&x,NULL,0)&&body->count==c->last);
        assert(G_Cod1SpawnerIntakeIdentity(&s)==intake&&prevTime==body->nextthink);
        assert(h.read(u,&s,"COUNT",&out,NULL,0)&&out.type==5&&out.integer==c->last);
    }
    assert(!itemRead&&!itemWrite&&itemValue==29);
    int last=g_entities[s.slot].count;
    assert(h.classify(u,&item,"Count",NULL,0)==1);
    assert(h.read(u,&item,"COUNT",&out,NULL,0)&&out.type==5&&out.integer==29);
    memset(&x,0,sizeof(x));x.type=4;x.number=-13.75f;
    assert(!h.write(u,&item,"coUnt",&x,NULL,0)&&itemValue==29&&!itemWrite);
    x.number=-13.f;
    assert(h.write(u,&item,"coUnt",&x,NULL,0)&&itemValue==-13);
    x.type=5;x.integer=27;
    assert(h.write(u,&item,"count",&x,NULL,0)&&itemValue==27);
    memset(&before,0x77,sizeof(before));out=before;denyItem=1;
    assert(!h.write(u,&item,"count",&x,NULL,0)&&itemValue==27);
    assert(!h.read(u,&item,"count",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
    assert(itemRead==2&&itemWrite==3);denyItem=0;
    for(int i=1;i<=16;i++){
        GscEntityRef ref=s,ignored;out=before;
        switch(i){
        case 7:collision=1;break;
        case 8:gscOrdinaryBspSelected=0;break;
        case 9:grantMap=0;break;
        case 10:++ref.epoch;break;
        case 11:++ref.generation;break;
        case 12:ref=chatRefs[0];break;
        case 13:ref=item;++ref.generation;break;
        case 14:ref=item;grantMap=0;break;
        case 15:ref=item;gscOrdinaryBspSelected=0;break;
        case 16:ref=item;++ref.epoch;break;
        default:disturb_mixed(i);break;
        }
        assert(h.classify(u,&ref,"count",NULL,0)==-1);
        assert(!h.read(u,&ref,"Count",&out,NULL,0)&&!memcmp(&before,&out,sizeof(out)));
        assert(!h.write(u,&ref,"count",&x,NULL,0));
        assert(!h.read_reference(u,&ref,"count",&ignored,NULL,0));
        assert(itemRead==2&&itemWrite==3&&itemValue==27&&g_entities[s.slot].count==last);
        disturb_mixed(0);gscOrdinaryBspSelected=grantMap=1;collision=0;
    }
    assert(GscMapItemFieldHost()->classify(NULL,&s,"count",NULL,0)==-1);
    assert(GscMapItemFieldHost()->classify(NULL,&item,"count",NULL,0)==1);
    assert(GscMapCountClassify(NULL,&item,"classname",NULL,0)==0);
    assert(GscMapCountClassify(NULL,&s,NULL,NULL,0)==-1);
    close_mixed(vm);
    printf("owners %d cases=432 denied=16 item_reads=%d item_writes=%d separate=4\n",vm,itemRead,itemWrite);
}
static void check_native(int vm){
    GscSessionActorBootstrapHost a;bind_actors(&a);
    GscEntityFieldHost h=a.fields;GscStringCastValue out,x,before;
    GscEntityRef r={cod1EntityEpoch,157,1},s={cod1EntityEpoch,142,3};gentity_t*e=g_entities+157;
    assert(exactNames==2&&g_entities[142].count==11);
    uint64_t intake=G_Cod1SpawnerIntakeIdentity(&s);assert(intake);
    level.num_entities=158;e->inuse=1;e->s.number=157;cod1EntityGeneration[157]=1;
    memset(&before,0x71,sizeof(before));
    for(int i=0;i<=149;i++){
        e->classname=i<149?classNames[i]:NULL;out=before;
        assert(h.classify(NULL,&r,"classname",NULL,0)==1);
        assert(h.read(NULL,&r,"ClassName",&out,NULL,0));
        assert(i<149?out.type==1&&!strcmp(out.string,classNames[i]):out.type==0);
        char*old=e->classname;
        assert(!h.write(NULL,&r,"classname",&out,NULL,0)&&old==e->classname);
    }
    assert(h.classify(NULL,&s,"count",NULL,0)==1);
    for(int i=0;i<432;i++){
        CountCase*c=cases+i;gentity_t*body=g_entities+s.slot;
        body->count=c->prev;
        assert(h.read(NULL,&s,"count",&out,NULL,0)&&out.type==5&&out.integer==c->prev);
        int prevTime=body->nextthink;memset(&x,0,sizeof(x));x.type=c->tag;
        if(x.type==5)memcpy(&x.integer,&c->bits,4);else{assert(x.type==4);memcpy(&x.number,&c->bits,4);}
        assert(h.write(NULL,&s,"CoUnT",&x,NULL,0)&&body->count==c->last);
        assert(G_Cod1SpawnerIntakeIdentity(&s)==intake&&prevTime==body->nextthink);
        assert(h.read(NULL,&s,"COUNT",&out,NULL,0)&&out.type==5&&out.integer==c->last);
    }
    int last=g_entities[s.slot].count;
    for(int i=0;i<8;i++){
        GscEntityRef ref=s;out=before;memset(&x,0,sizeof(x));x.type=5;x.integer=24;
        switch(i){
        case 0:x.type=1;break;
        case 1:x.type=4;x.number=NAN;break;
        case 2:x.type=4;x.number=2147483648.f;break;
        case 3:ref.epoch++;break;
        case 4:ref.generation++;break;
        case 5:level.spawning=qtrue;break;
        case 6:level.restarted=1;break;
        case 7:ref=chatRefs[0];break;
        }
        assert(!h.write(NULL,&ref,"count",&x,NULL,0)&&g_entities[s.slot].count==last);
        if(i>=3)assert(!h.read(NULL,&ref,"count",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
        level.spawning=qfalse;level.restarted=0;
    }
    out=before;++r.generation;
    assert(!h.read(NULL,&r,"classname",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
    assert(!h.read(NULL,&s,"count",(GscStringCastValue*)g_entities,NULL,0));
    printf("native %d classes=150 readonly=150 counts=432 guards=10 triggers=2 exact=%d\n",vm,exactNames);
}
static unsigned actorTableIndex,actorConfig,actorQueries,actorFault,actorZero;
static cod1ActorLease_t fieldLease;
static char actorName[MAX_QPATH];
static GscEntityFieldHost actorFields;
static cod1ActorAssignedModel_t originalAssigned;
static cod1ActorRegisteredModel_t originalBank[MAX_MODELS];
static void actorCase(unsigned index){
    cod1ActorRecord_t*a=cod1Actors+fieldLease.actorIndex;
    cod1ActorModelRegistration_t*reg=&a->assignedModel.registration;
    cod1ActorRegisteredModel_t*saved=cod1ActorRegisteredModels+index;
    memset(reg,0,sizeof(*reg));actorTableIndex=index;
    actorFault=actorQueries=actorConfig=0;actorName[0]=0;
    if(!index){
        if(actorZero)strcpy(actorName,"base-slot");
        return;
    }
    assert(index<MAX_MODELS);
    sprintf(actorName,"xmodel/Case%03u",index);
    reg->modelIndex=index;reg->lease=fieldLease;
    strcpy(reg->nativeName,actorName);assert(Cod1PrecacheName(reg->nativeName,1));
    reg->resource.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;reg->resource.bytes=sizeof(reg->resource);
    reg->resource.operation=COD1_MODEL_RESOURCE_QUERY;reg->resource.slot=index==21?25:21;
    reg->resource.scene=999;reg->resource.serverId=183;
    strcpy(reg->resource.name,actorName);
    memset(saved,0,sizeof(*saved));saved->epoch=fieldLease.entity.epoch;
    saved->resource=reg->resource;strcpy(saved->name,actorName);
}
static void actorInit(const cod1ActorLease_t*l){
    fieldLease=*l;
    cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
    assert(a->nativeDataInitialized&&a->spatial.linked&&g_entities[l->entity.slot].r.linked);
    originalAssigned=a->assignedModel;
    memcpy(originalBank,cod1ActorRegisteredModels,sizeof(originalBank));
    actorZero=0;actorCase(193);
}
static int actorResource(const cod1ModelResourceReference_t*in,cod1ModelResourceReference_t*out){
    cod1ModelResourceReference_t expected=cod1ActorRegisteredModels[actorTableIndex].resource;
    assert(r243ActorModelReadActive&&r243ActorModelReadActive->locked&&actorTableIndex&&in&&out&&in!=out);
    assert(in->operation==COD1_MODEL_RESOURCE_VALIDATE&&in->slot!=actorTableIndex);
    expected.operation=COD1_MODEL_RESOURCE_VALIDATE;assert(!memcmp(in,&expected,sizeof(expected)));
    assert(actorQueries+1>=actorConfig&&actorQueries<=2*actorConfig);
    ++actorQueries;*out=*in;
    if(actorFault==1&&actorQueries==1)return 0;
    if(actorFault==2&&actorQueries==2)return 0;
    if(actorFault==3)++out->scene;
    if(actorFault==4&&actorQueries==2)++out->slot;
    if(actorFault==5&&actorQueries==2)++cod1ActorRegisteredModels[actorTableIndex].epoch;
    return 1;
}
static void actorText(int key,char*text,int size){
    cod1ActorRecord_t*a=cod1Actors+fieldLease.actorIndex;
    assert(r243ActorModelReadActive&&key==CS_MODELS+actorTableIndex&&size==MAX_STRING_CHARS);
    assert(a->modelBusy&&cod1ActorModelRegistryBusyEpoch==placed.epoch);
    assert(r243ActorModelReadActive->locked==!!actorTableIndex);
    ++actorConfig;strcpy(text,actorName);
    switch(actorFault){
    case 6:memset(text,'x',size);break;
    case 7:strcpy(text,"xmodel/unrelated");break;
    case 8:++cod1ActorRegisteredModels[actorTableIndex].resource.scene;break;
    case 9:++a->assignedModel.registration.modelIndex;break;
    case 10:++g_entities[placed.slot].s.modelindex;break;
    case 11:++cod1Sentients[fieldLease.sentientIndex].defaults.team;break;
    case 12:++level.time;break;
    case 13:clip_current();break;
    case 14:available=0;break;
    case 15:{
        GscStringCastValue out={0};out.integer=62;
        assert(!actorFields.read(NULL,&placed,"model",&out,NULL,0)&&out.integer==62);
        break;}
    case 16:a->dobj.busy=1;break;
    case 17:level.restarted=1;break;
    case 18:++a->dobj.summary.topologySerial;break;
    case 19:memset(text,'X',size-1);text[size-1]=0;break;
    }
}
static int QDECL engine(int op,...){
    va_list ap;va_start(ap,op);int rc=0;
    switch(op){
    case G_SET_BRUSH_MODEL:{
        gentity_t*e=va_arg(ap,gentity_t*);const char*model=va_arg(ap,const char*);
        assert(bindCount<2&&e==g_entities+154+bindCount&&!strcmp(model,e->model));
        ++bindCount;e->s.modelindex=atoi(model+1);e->r.contents=-1;e->r.bmodel=qtrue;e->r.linked=qtrue;e->s.solid=SOLID_BMODEL;break;}
    case G_LINKENTITY:{
        gentity_t*e=va_arg(ap,gentity_t*);
        assert(linkCount<2&&e==g_entities+154+linkCount&&e->r.bmodel&&e->r.contents==G_Cod1TriggerMultipleContents(10));
        e->r.linked=qtrue;++linkCount;break;}
    case G_COD1_MODEL_RESOURCE_REFERENCE:{
        const cod1ModelResourceReference_t*in=va_arg(ap,const cod1ModelResourceReference_t*);
        cod1ModelResourceReference_t*out=va_arg(ap,cod1ModelResourceReference_t*);
        rc=actorResource(in,out);break;}
    case G_GET_CONFIGSTRING:{
        int key=va_arg(ap,int);char*text=va_arg(ap,char*);int size=va_arg(ap,int);
        if(r243ActorModelReadActive)actorText(key,text,size);else reply(key,text,size);
        break;}
    case G_CVAR_VARIABLE_INTEGER_VALUE:assert(!strcmp(va_arg(ap,const char*),"savegame_loading"));break;
    case G_MILLISECONDS:rc=125;break;
    case G_COD1_SPATIAL_CAPSULE_TRACE:{
        cod1SpatialTraceQuery_t*q=va_arg(ap,cod1SpatialTraceQuery_t*);
        trace_t*r=va_arg(ap,trace_t*);
        assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
        assert(q->contentsMask==COD1_SPATIAL_FLOOR_MASK);
        memset(r,0,sizeof(*r));r->fraction=.5f;r->entityNum=ENTITYNUM_WORLD;
        VectorCopy(q->start,r->endpos);rc=COD1_SPATIAL_OK;break;}
    case G_COD1_SPATIAL_ACTOR_LINK:{
        const cod1SpatialActorLink_t*k=va_arg(ap,const cod1SpatialActorLink_t*);
        assert(k->key.slot==143&&ActorInheritedCertificate(&placed,k->key.lease));
        g_entities[143].r.linked=qtrue;rc=COD1_SPATIAL_OK;break;}
    case G_COD1_SPATIAL_ACTOR_UNLINK:{
        const cod1SpatialActorUnlink_t*r=va_arg(ap,const cod1SpatialActorUnlink_t*);
        assert(r->key.slot==143);g_entities[143].r.linked=qfalse;rc=COD1_SPATIAL_OK;break;}
    case G_PRINT:{
        const char*text=va_arg(ap,const char*);
        if(strstr(text,"CoD1 R86 TOUCH admitted:"))break;
        assert(strstr(text,"Cannot set health on dead entities"));++warnings;
        if(warn_cancel)clip_current();
        break;}
    case G_ERROR:fprintf(stderr,"fatal %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected op %d\n",op);abort();
    }
    va_end(ap);return rc;
}
static void retire(uint64_t token){assert(pin==token&&!retired);++retired;}
int get_pin(GscSession*s,uint64_t id){
    session=s;sid=id;pin=20000+cod1EntityEpoch;
    script_ref=gsc_session_node_script_lookup(s,id,"step");
    assert(script_ref.cache&&script_ref.entry);
    if(!gsc_session_node_graph_begin(s,id,pin,retire))return 0;
    return gsc_session_node_graph_end(s,id,pin,1);
}
void released(void){assert(retired==(type!=NO_PIN));}
void put_time(int now){level.time=now;level.previousTime=now-50;level.framenum=now/50;}
static cod1ActorPlacedEntryResult_t row_result;
extern void start_row(const cod1ActorPlacedEntryResult_t*);
extern void enter_row(unsigned);
extern void post_row(const GscEntityScriptRun*);
extern void drop_row(void);
static int construct(void*u,const GscActorBootstrapServices*services,char*e,size_t cap){
    cod1AitypeResourceSelection_t selection={0};
    cod1ActorPlacedAitypeEntryRequest_t req={0};
    selection.count=resources;
    for(int i=0;i<resources;i++)sprintf(selection.names[i],"probe%02d",i);
    if(!G_Cod1ActorSelectAitypeResourcesViaServices(services,&selection,e,cap))return 0;
    req.entity=placed;
    if(!G_Cod1ActorConstructPlacedAitype(services,&req,&row_result,e,cap))return 0;
    assert(ActorLeaseValid(&row_result.lease)&&ActorConstructedOriginalCurrent(&placed));
    ++pc;return 1;
}
static int boot(void*u,const GscActorBootstrapServices*services,char*e,size_t cap){
    unsigned count=0;GscEntityScriptRun entry={0};
    assert(pc==1);
    start_row(&row_result);
    live=services;activeHooks=1;
    int ok=start_hooks(services,&count,e,cap);
    live=NULL;activeHooks=0;

    if(!ok){assert(!count);drop_row();return 0;}
    assert(count==nentities+resources-1);
    assert(emitted==count);
    enter_row(count);
    cod1ActorLease_t lease=row_result.lease;
    if(!G_Cod1ActorEnterConstructedAitype(services,&lease,&entry,e,cap)){drop_row();return 0;}
    post_row(&entry);
    assert(G_Cod1ActorPostinitPosition(&lease));
    ++boot_ok;drop_row();modelCalls=modelMode=0;if(!malformed){makeModel(156);actorInit(&lease);}return 1;
}
void bind_actors(GscSessionActorBootstrapHost*a){
    memset(a,0,sizeof(*a));a->module_count=resources;
    for(int i=0;i<resources;i++)sprintf(a->module_roots[i],"aitype/probe%02d",i);
    a->placed_count=1;a->placed[0]=placed;
    a->map_certificate.receipt=cod1EntityEpoch;a->map_certificate.current=current;
    a->access=*G_Cod1ActorConstructorAccessHost();choose_fields(a);
    a->methods=*G_Cod1ActorConstructorMethodHost();a->spawner_team=*G_Cod1SpawnerTeamMethodHost();
    a->attachments=*G_Cod1ActorAttachmentQueryHost();a->run=boot;a->construct=construct;
}
uint64_t setup(const Sample*t){
    dllEntry(engine);available=1;pc=retired=type=activeHooks=reentered=0;pin=0;
    memset(&row_result,0,sizeof(row_result));
    ActorPoolReset();NativeStaticMapReset();
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    ++cod1EntityEpoch;cod1EntityActive=cod1EntityReady=1;
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=firstslot+nentities;
    assert(level.num_entities<=ENTITYNUM_MAX_NORMAL&&firstslot<=143&&level.num_entities>143);
    g_gametype.integer=GT_SINGLE_PLAYER;level.framenum=100;level.time=5000;level.previousTime=4950;
    g_cod1AIDisableSpawn.integer=0;g_cod1SpawnAI.integer=1;g_cod1AIDebugThreat.integer=-1;
    g_cod1SpawnAI.handle=9;
    G_Cod1RngOwnerBegin(0);assert(G_Cod1RngOwnerReady());
    for(int i=firstslot;i<level.num_entities;i++){
        g_entities[i].inuse=1;g_entities[i].s.number=i;cod1EntityGeneration[i]=3;
    }
    assert(capture_map(NULL,0));
    cod1BspFieldDeclarationHost_t declarations={0};
    declarations.receipt=cod1EntityEpoch;declarations.current=current;
    if(!malformed)dialogue_setup();else assert(G_Cod1EntitySelectBspFieldDeclarations(&declarations,NULL,0));
    level.spawning=qtrue;resetvars();tokenpair("export","82");assert(G_Cod1PlacedActorIntake(g_entities+143,NULL,0));resetvars();
    level.spawning=qfalse;assert(G_Cod1EntityCapture(g_entities+143,&placed));
    setup_player();g_entities[0].inuse=1;cod1EntityGeneration[0]=1;g_clients[0].ps.stats[STAT_MAX_HEALTH]=789;g_entities[0].classname="player";g_clients[0].ps.viewheight=60;
    if(!malformed){
        GscEntityRef connected={cod1EntityEpoch,0,1};
        const cod1SentientRecord_t*s=ScriptSentientOwner(&connected);
        GscStringCastValue out={0};
        assert(s&&s->defaults.team==2);
        assert(G_Cod1ActorReadRuntimeField(&connected,"threatbias",&out,NULL,0)&&out.type==5);
        assert(s->defaults.threatbias==(uint32_t)out.integer);
        printf("birth bias=%d scariness_one=%u team=%u\n",out.integer,(unsigned)(s->defaults.scariness==1.0f),s->defaults.team);
    }
    return cod1EntityEpoch;
}
void script_event(const char*label){
    if(strcmp(label,"gate"))return;
    if(malformed==ROTATE)++g_clients[0].ps.persistant[PERS_SPAWN_COUNT];
    if(malformed==DISCONNECT)g_clients[0].pers.connected=CON_DISCONNECTED;
    if(malformed==BAD_EPOCH)++cod1EntityGeneration[0];
    if(malformed==AS_BOT)g_entities[0].r.svFlags|=SVF_BOT;
    if(malformed==MUTATE_MAP)clip_current();
}
void snapshot_fields(void){
    GscEntityRef ref={cod1EntityEpoch,0,1};
    int known=G_Cod1PlayerHealthFieldKnown(&ref);
    assert(g_clients[0].ps.stats[STAT_MAX_HEALTH]==789);
    printf("snapshot %d %d %d %d\n",malformed,g_entities[0].health,known,
        known?cod1PlayerHealthFields[0].maximum:-9999);
}
static GscEntityFieldHost fields;
static char why[256];
static int put(const GscEntityRef*r,const char*key,int n){
    GscStringCastValue value={0};value.type=5;value.integer=n;
    return fields.write(fields.user,r,key,&value,why,sizeof(why));
}
static int read_i(const GscEntityRef*r,const char*key){
    GscStringCastValue out={0};
    assert(fields.read(fields.user,r,key,&out,why,sizeof(why))&&out.type==5);return out.integer;
}
void test_fields(int backend){
    int initial[][2]={{33,160},{1,-1},{0,0},{-5,0},{0,30},{-1,-30}};
    int values[]={0,-19,1,207,2147483647,(-2147483647-1)};
    GscEntityRef ref={cod1EntityEpoch,0,1};
    GscSessionActorBootstrapHost a;bind_actors(&a);fields=a.fields;
    for(int actor=0;actor<2;actor++){
        GscEntityRef *r=actor?&placed:&ref;
        assert(fields.classify(fields.user,r,"health",why,sizeof(why))==1);
        assert(fields.classify(fields.user,r,"maxhealth",why,sizeof(why))==1);
        for(int i=0;i<6;i++)for(int k=0;k<2;k++)for(int j=0;j<6;j++){
            const char *name=k?"MaxHealth":"HeAlTh";
            int h=initial[i][0],m=initial[i][1],v=values[j];
            g_entities[r->slot].health=h;
            assert(put(r,"maxhealth",m));
            int first=read_i(r,"HEALTH"),second=read_i(r,"maxhealth");
            warnings=0;
            int mirror=actor?cod1Actors[row_result.lease.actorIndex].nativeData.entity.health:0;
            int ok=put(r,name,v);
            if(actor){
                cod1ActorNativeEntityDefaults_t *data=&cod1Actors[row_result.lease.actorIndex].nativeData.entity;
                assert(data->health==(!k&&ok&&!warnings?v:mirror));
            }
            int after=read_i(r,"health"),last=read_i(r,"MAXHEALTH");
            printf("field %d %u %d %d %d %d %d %d %d %d\n",backend,r->slot,k?36:15,first,second,v,ok,warnings,after,last);
            assert(first==h&&second==m&&ok==(k||v>0)&&warnings==(!k&&v>0&&h<=0&&m));
            assert(g_clients[0].ps.stats[STAT_MAX_HEALTH]==789);
        }
    }
    g_entities[0].health=40;
    for(int m=1;m<=6;m++){
        bind_actors(&a);assert(put(&ref,"maxhealth",72));current_mode=m;
        assert(!put(&ref,"health",93));current_mode=0;
        assert(cod1PlayerHealthFields[0].maximum==72&&g_entities[0].health==40+(m==4));
        g_entities[0].health=40;cod1EntityGeneration[0]=1;
        g_clients[0].ps.persistant[PERS_SPAWN_COUNT]=1;put_time(5000);
    }
    bind_actors(&a);
    g_entities[0].health=0;warn_cancel=1;warnings=0;
    assert(!put(&ref,"health",43)&&warnings==1&&g_entities[0].health==0&&cod1PlayerHealthFields[0].maximum==72);
    warn_cancel=0;bind_actors(&a);
    GscStringCastValue scratch={0};scratch.integer=92;
    GscEntityRef wrong=ref;
    for(int j=0;j<5;j++){
        wrong=ref;
        if(j==0)++wrong.epoch;
        if(j==1)++wrong.generation;
        if(j==2)wrong.slot=1;
        if(j==3)wrong.slot=MAX_CLIENTS-1;
        if(j==4)wrong.slot=128;
        assert(!fields.read(fields.user,&wrong,"health",&scratch,why,sizeof(why))&&scratch.integer==92);
        assert(!put(&wrong,"maxhealth",90)&&cod1PlayerHealthFields[0].maximum==72);
    }
    assert(!fields.read(NULL,&ref,"accuracy",&scratch,why,sizeof(why)));
    assert(!fields.read(NULL,&ref,"health",(GscStringCastValue*)g_entities,why,sizeof(why)));
    assert(!fields.write(NULL,&ref,"maxhealth",(GscStringCastValue*)g_clients,why,sizeof(why)));
    scratch.type=4;scratch.number=NAN;assert(!fields.write(NULL,&ref,"health",&scratch,why,sizeof(why)));
    scratch.number=2147483648.0f;assert(!fields.write(NULL,&ref,"maxhealth",&scratch,why,sizeof(why)));
    printf("guards %d 17\n",backend);
}
static unsigned rad_bits(float value){unsigned b;memcpy(&b,&value,4);return b;}
static void check_bias(int vm){
    GscSessionActorBootstrapHost a;bind_actors(&a);
    GscEntityFieldHost h=a.fields;
    GscEntityRef ref[2]={{cod1EntityEpoch,0,1},placed};
    cod1SentientRecord_t *owner[2]={ScriptSentientOwner(ref),ScriptSentientOwner(ref+1)};
    assert(owner[0]&&owner[1]&&owner[0]!=owner[1]);
    assert(owner[0]->defaults.threatbias==(uint32_t)-150&&owner[1]->defaults.threatbias==37);
    static cod1ActorRecord_t actor_copy;
    static cod1SentientRecord_t saved[2],expect;
    memcpy(&actor_copy,cod1Actors+row_result.lease.actorIndex,sizeof(actor_copy));
    for(int q=0;q<2;q++)memcpy(&saved[q],owner[q],sizeof(*owner[q]));
    FILE*f=fopen("bias.bin","rb");assert(f);
    unsigned row[5];GscStringCastValue out,x,before;
    memset(&before,0x71,sizeof(before));
    int calls=0,denied=0,aliases=0;
    for(int i=0;i<240;i++){
        assert(fread(row,4,5,f)==5&&row[1]==1);
        for(int q=0;q<2;q++){
            GscEntityRef*r=ref+q;
            cod1SentientRecord_t*s=owner[q];
            assert(h.classify(NULL,r,"ThreatBias",NULL,0)==1);
            s->defaults.threatbias=0x3f3f3f3fu;
            memcpy(&expect,s,sizeof(expect));memset(&x,0,sizeof(x));x.type=row[2];
            if(x.type==5)memcpy(&x.integer,row+3,4);else{assert(x.type==4);memcpy(&x.number,row+3,4);}
            out=before;assert(h.read(NULL,r,"threatbias",&out,NULL,0)&&out.type==5&&out.integer==0x3f3f3f3f);
            assert(!memcmp(&expect,s,sizeof(expect)));
            assert(h.write(NULL,r,"ThReAtBiAs",&x,NULL,0));
            expect.defaults.threatbias=row[4];assert(!memcmp(&expect,s,sizeof(expect)));
            assert(!memcmp(&actor_copy,cod1Actors+row_result.lease.actorIndex,sizeof(actor_copy)));
            assert(!memcmp(&saved[!q],owner[!q],sizeof(*s)));
            assert(h.read(NULL,r,"THREATBIAS",&out,NULL,0)&&out.type==5&&(uint32_t)out.integer==row[4]);
            assert(!memcmp(&expect,s,sizeof(expect)));
            memcpy(s,&saved[q],sizeof(*s));++calls;
        }
    }
    assert(fgetc(f)==EOF);fclose(f);
    for(int q=0;q<2;q++){
        cod1SentientRecord_t*s=owner[q];GscEntityRef*r=ref+q;
        for(int i=0;i<17;i++){
            GscEntityRef target=*r;out=before;
            unsigned index=cod1SentientByEntity[r->slot];
            x.type=5;x.integer=900;
            switch(i){
            case 0:x.type=1;break;
            case 1:x.type=4;x.number=NAN;break;
            case 2:x.type=4;x.number=INFINITY;break;
            case 3:x.type=4;x.number=-INFINITY;break;
            case 4:x.type=4;x.number=2147483648.0f;break;
            case 5:x.type=4;x.number=-2147483904.0f;break;
            case 6:++target.epoch;break;
            case 7:++target.generation;break;
            case 8:level.spawning=qtrue;break;
            case 9:level.restarted=1;break;
            case 10:cod1EntityReady=0;break;
            case 11:target=chatRefs[0];break;
            case 12:target=(GscEntityRef){cod1EntityEpoch,142,3};break;
            case 13:cod1SentientByEntity[r->slot]=0;break;
            case 14:s->serial++;break;
            case 15:s->owner.generation++;break;
            case 16:cod1SentientByEntity[r->slot]=COD1_SENTIENT_CAPACITY+1;break;
            }
            memcpy(&expect,s,sizeof(expect));
            assert(!h.write(NULL,&target,"threatbias",&x,NULL,0));
            if(i>=6)assert(!h.read(NULL,&target,"threatbias",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
            assert(!memcmp(&expect,s,sizeof(expect)));
            memcpy(s,&saved[q],sizeof(*s));cod1SentientByEntity[r->slot]=index;
            cod1EntityReady=1;level.spawning=qfalse;level.restarted=0;++denied;
        }
        assert(!h.write(NULL,r,"threatbias",(GscStringCastValue*)s,NULL,0));
        assert(!h.write(NULL,r,"threatbias",&x,(char*)s,128));
        assert(!h.read(NULL,r,"threatbias",(GscStringCastValue*)s,NULL,0));
        assert(!h.read(NULL,r,"threatbias",&out,(char*)s,128));
        assert(!h.read(NULL,r,"threatbias",(GscStringCastValue*)r,NULL,0));
        assert(!h.write(NULL,r,"threatbias",(GscStringCastValue*)r,NULL,0));
        assert(ScriptSentientOwner(r)==s&&!memcmp(s,&saved[q],sizeof(*s)));aliases+=6;
    }
    printf("bias %d cases=%d values=240 denied=%d aliases=%d script=2\n",vm,calls,denied,aliases);
}
static void check_radius(int vm){
    GscSessionActorBootstrapHost a;bind_actors(&a);
    GscEntityFieldHost h=a.fields;GscEntityRef ref=placed;
    cod1ActorLease_t lease=row_result.lease;assert(ActorLeaseValid(&lease));
    cod1SentientRecord_t*s=ScriptSentientOwner(&ref);
    assert(s==cod1Sentients+lease.sentientIndex&&s->defaults.goalradius==16.25f&&
        s->defaults.goalradiusSquared==16.25f*16.25f);
    static cod1ActorRecord_t actor_copy;
    static cod1SentientRecord_t saved,expect;
    memcpy(&actor_copy,cod1Actors+lease.actorIndex,sizeof(actor_copy));memcpy(&saved,s,sizeof(saved));
    assert(h.classify(NULL,&ref,"GoAlRaDiuS",NULL,0)==1);
    FILE*f=fopen("radius.bin","rb");assert(f);
    unsigned row[6];GscStringCastValue out,x,before;
    memset(&before,0x71,sizeof(before));int overflow=0;
    for(int i=0;i<379;i++){
        assert(fread(row,4,6,f)==6);
        s->defaults.goalradius=7.5f;s->defaults.goalradiusSquared=56.25f;
        memcpy(&expect,s,sizeof(expect));memset(&x,0,sizeof(x));x.type=row[1];
        if(x.type==5)memcpy(&x.integer,row+2,4);else{assert(x.type==4);memcpy(&x.number,row+2,4);}
        out=before;assert(h.read(NULL,&ref,"goalradius",&out,NULL,0)&&out.type==4&&out.number==7.5f);
        assert(!memcmp(&expect,s,sizeof(expect)));
        assert(h.write(NULL,&ref,"GoalRadius",&x,NULL,0));
        memcpy(&expect.defaults.goalradius,row+3,4);memcpy(&expect.defaults.goalradiusSquared,row+4,4);
        assert(!memcmp(&expect,s,sizeof(expect)));
        assert(!memcmp(&actor_copy,cod1Actors+lease.actorIndex,sizeof(actor_copy)));
        assert(h.read(NULL,&ref,"GOALRADIUS",&out,NULL,0)&&out.type==4&&rad_bits(out.number)==row[3]);
        assert(rad_bits(s->defaults.goalradiusSquared)==row[4]&&ActorLeaseValid(&lease));
        if(row[4]==0x7f800000)++overflow;
    }
    assert(fgetc(f)==EOF&&overflow==12);fclose(f);memcpy(s,&saved,sizeof(saved));
    for(int i=0;i<16;i++){
        GscEntityRef r=ref;out=before;
        unsigned index=cod1SentientByEntity[r.slot];
        x.type=5;x.integer=900;
        switch(i){
        case 0:x.type=1;break;
        case 1:x.type=4;x.number=NAN;break;
        case 2:x.type=4;x.number=INFINITY;break;
        case 3:x.type=4;x.number=-INFINITY;break;
        case 4:++r.epoch;break;
        case 5:++r.generation;break;
        case 6:level.spawning=qtrue;break;
        case 7:level.restarted=1;break;
        case 8:cod1EntityReady=0;break;
        case 9:r=chatRefs[0];break;
        case 10:r.slot=142;break;
        case 11:cod1SentientByEntity[ref.slot]=0;break;
        case 12:s->serial++;break;
        case 13:s->owner.generation++;break;
        case 14:s->actorIndex=COD1_ACTOR_NO_INDEX;break;
        case 15:cod1SentientByEntity[ref.slot]=COD1_SENTIENT_CAPACITY+1;break;
        }
        memcpy(&expect,s,sizeof(expect));
        assert(!h.write(NULL,&r,"goalradius",&x,NULL,0));
        if(i>=4)assert(!h.read(NULL,&r,"goalradius",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
        assert(!memcmp(&expect,s,sizeof(expect)));
        memcpy(s,&saved,sizeof(saved));cod1SentientByEntity[ref.slot]=index;
        cod1EntityReady=1;level.spawning=qfalse;level.restarted=0;
    }
    assert(!h.write(NULL,&ref,"goalradius",(GscStringCastValue*)s,NULL,0));
    assert(!h.write(NULL,&ref,"goalradius",&x,(char*)s,128));
    assert(!h.read(NULL,&ref,"goalradius",(GscStringCastValue*)s,NULL,0));
    assert(!h.read(NULL,&ref,"goalradius",&out,(char*)s,128));
    assert(!h.read(NULL,&ref,"goalradius",(GscStringCastValue*)&ref,NULL,0));
    assert(!h.write(NULL,&ref,"goalradius",(GscStringCastValue*)&ref,NULL,0));
    assert(ActorLeaseValid(&lease)&&!memcmp(&saved,s,sizeof(saved))&&!memcmp(&actor_copy,cod1Actors+lease.actorIndex,sizeof(actor_copy)));
    printf("radius %d cases=379 authored=199 overflow=%d denied=16 aliases=6 script=3\n",vm,overflow);
}
typedef struct {unsigned char spawner,map;unsigned short index;char exportName[4],note[24];} TextRow;
static void check_text_pair(GscEntityFieldHost h,const GscEntityRef*ref,const TextRow*row){
    GscStringCastValue out,before,again;memset(&before,0x71,sizeof(before));
    for(int field=0;field<2;field++){
        const char*key=field?"ScRiPt_NoTeWoRtHy":"ExPoRt";const char*expect=field?row->note:row->exportName;
        out=before;assert(h.classify(NULL,ref,key,NULL,0)==1);
        assert(h.read(NULL,ref,key,&out,NULL,0));
        if(*expect)assert(out.type==1&&!strcmp(out.string,expect));
        else assert(out.type==0);
        if(field){assert(G_Cod1EntityReadNoteworthy(ref,&again,NULL,0));assert(!memcmp(&out,&again,sizeof(out)));}
    }
}
static void check_actor_text(int vm){
    GscSessionActorBootstrapHost a;bind_actors(&a);
    GscEntityFieldHost h=a.fields;
    GscEntityRef from={cod1EntityEpoch,158,1},to={cod1EntityEpoch,159,1},sp={cod1EntityEpoch,142,3};
    GscStringCastValue out,prior;memset(&prior,0x7d,sizeof(prior));
    TextRow auth={1,0,0,"71","CaseTag"},body={0,0,0,"82",""};
    check_text_pair(h,&placed,&body);check_text_pair(h,&sp,&auth);
    cod1EntityNativeStaticSnapshot_t source;
    assert(G_Cod1EntityCaptureNativeStaticSource(&sp,&source,NULL,0));
    int limit=level.num_entities;level.num_entities=160;
    for(int j=158;j<160;j++){
        gentity_t*e=g_entities+j;
        assert(!e->inuse);e->inuse=1;e->s.number=j;cod1EntityGeneration[j]=1;
    }
    assert(G_Cod1EntityNativeStaticInitialAuthorityAvailable(&to));
    assert(NativeStaticProject(&source,&to,NULL,0));check_text_pair(h,&to,&auth);
    assert(!NativeStaticProject(&source,&to,NULL,0));NativeStaticDetachAndRetire(&to);
    out=prior;assert(!h.read(NULL,&to,"script_noteworthy",&out,NULL,0)&&!memcmp(&out,&prior,sizeof(out)));
    assert(sizeof(TextRow)==32);FILE*f=fopen("text.bin","rb");assert(f);
    int notes=0,exports=0,projections=0,spawners=0;
    for(int j=0;j<2117;j++){
        TextRow row;assert(fread(&row,sizeof(row),1,f)==1&&row.spawner<=1&&row.map<33);
        cod1EntityNativeStaticExtras_t extras={0};extras.modelByteAuthoritative=1;
        if(row.exportName[0]){++exports;assert(NativeStaticTextCapture(row.exportName,&extras.exportName));}
        if(row.note[0]){++notes;assert(NativeStaticTextCapture(row.note,&extras.scriptNoteworthy));}
        spawners+=row.spawner;
        from.generation=++cod1EntityGeneration[from.slot];to.generation=++cod1EntityGeneration[to.slot];
        assert(G_Cod1EntityPublishNativeStaticExtras(&from,&extras,NULL,0));
        memset(&extras,0,sizeof(extras));
        check_text_pair(h,&from,&row);
        assert(G_Cod1EntityCaptureNativeStaticSource(&from,&source,NULL,0));
        assert(NativeStaticProject(&source,&to,NULL,0));++projections;
        memset(&source,0,sizeof(source));
        NativeStaticDetachAndRetire(&from);check_text_pair(h,&to,&row);
        GscEntityRef stale=to;--stale.generation;
        out=prior;assert(!h.read(NULL,&stale,"export",&out,NULL,0)&&!memcmp(&prior,&out,sizeof(out)));
        NativeStaticDetachAndRetire(&to);
    }
    assert(fgetc(f)==EOF&&notes==453&&exports==1850&&spawners==1918&&projections==2117);fclose(f);
    cod1EntityNativeStaticRecord_t*owner=NativeStaticFind(&placed);assert(owner);
    cod1EntityNativeStaticRecord_t saved=*owner;
    for(int j=0;j<2;j++){
        const char*key=j?"script_noteworthy":"export";
        for(int i=0;i<11;i++){
            GscEntityRef r=placed;out=prior;
            cod1NativeStaticText_t*field=j?&owner->stored.scriptNoteworthy:&owner->stored.exportName;
            switch(i){
            case 0:r.epoch++;break;
            case 1:r.generation++;break;
            case 2:level.spawning=qtrue;break;
            case 3:level.restarted=1;break;
            case 4:cod1EntityReady=0;break;
            case 5:owner->extrasPresent=0;break;
            case 6:owner->owner.generation++;break;
            case 7:field->present=2;break;
            case 8:field->present=1;memset(field->text,7,sizeof(field->text));break;
            case 9:r=from;break;
            case 10:r=chatRefs[0];break;
            }
            assert(!h.read(NULL,&r,key,&out,NULL,0)&&!memcmp(&out,&prior,sizeof(out)));
            level.spawning=qfalse;level.restarted=0;cod1EntityReady=1;*owner=saved;
        }
        assert(!h.read(NULL,&placed,key,(GscStringCastValue*)owner,NULL,0));
        assert(!h.read(NULL,&placed,key,&out,(char*)owner,16));
        assert(!h.read(NULL,&placed,key,(GscStringCastValue*)g_entities,NULL,0));
        assert(!h.read(NULL,&placed,key,(GscStringCastValue*)&placed,NULL,0));
        assert(!memcmp(&saved,owner,sizeof(saved)));
    }
    for(int j=158;j<160;j++){memset(g_entities+j,0,sizeof(gentity_t));cod1EntityGeneration[j]=0;}
    level.num_entities=limit;
    printf("text %d rows=2117 export=%d note=%d typed=%d projections=%d stale=2117 guards=30 intake=3\n",vm,exports,notes,spawners,projections);
}
static void check_pose(int vm){
    GscSessionActorBootstrapHost a;bind_actors(&a);
    GscEntityFieldHost h=a.fields;
    const GscEntityFieldHost *earlier=G_Cod1ActorPoseFieldHost();
    cod1ActorRecord_t *actor=cod1Actors+row_result.lease.actorIndex;
    static cod1ActorRecord_t saved,expect;
    cod1ActorScriptStrings_t *str=&actor->scriptStrings;
    char wide[128];memset(wide,'x',127);wide[127]=0;
    const char*words[]={"","stand","prone","crouch","Prone","PRONE","",wide};
    GscStringCastValue before,out,x;
    memset(&before,0x71,sizeof(before));
    assert(str->posePresent&&!strcmp(str->pose,"crouch"));
    assert(sizeof(str->pose)>=128&&sizeof(x.string)>=128);
    memcpy(&saved,actor,sizeof(saved));
    assert(h.classify(NULL,&placed,"AnIm_PoSe",NULL,0)==1);
    FILE *f=fopen("pose.bin","rb");assert(f);
    int ok=0,unset=0,empty=0,guards=0;
    for(int k=0;k<945;k++){
        int32_t row[7];assert(fread(row,4,7,f)==7);
        uint32_t *c=actor->nativeData.actor.zeroCells;
        memcpy(c+3,row,12);
        memset(str->pose,0,sizeof(str->pose));str->posePresent=!!row[3];
        strcpy(str->pose,words[row[3]]);
        memcpy(&expect,actor,sizeof(expect));
        out=before;assert(h.read(NULL,&placed,"anim_pose",&out,NULL,0));
        assert(out.type==!!row[3]&&!strcmp(out.string,words[row[3]]));
        if(!row[3]){
            out=before;assert(!earlier->read(NULL,&placed,"anim_pose",&out,NULL,0));
            assert(!memcmp(&out,&before,sizeof(out)));unset++;
        }
        assert(!memcmp(&expect,actor,sizeof(expect)));
        memset(&x,0,sizeof(x));x.type=1;strcpy(x.string,words[row[4]]);
        *why=0;
        int result=h.write(NULL,&placed,"aNim_Pose",&x,why,sizeof(why));
        assert(result==row[5]);
        if(result){
            memset(expect.scriptStrings.pose,0,sizeof(expect.scriptStrings.pose));
            strcpy(expect.scriptStrings.pose,words[row[4]]);
            expect.scriptStrings.posePresent=1;ok++;
        }else assert(strstr(why,"prone state"));
        memset(&x,0xa9,sizeof(x));
        out=before;assert(h.read(NULL,&placed,"ANIM_POSE",&out,NULL,0));
        assert(out.type==!!row[6]&&!strcmp(out.string,words[row[6]]));
        if(row[6]==6)empty++;
        assert(!memcmp(&expect,actor,sizeof(expect)));
    }
    assert(fgetc(f)==EOF&&feof(f));fclose(f);
    assert(ok==720&&unset==315&&empty==117);
    memcpy(actor,&saved,sizeof(saved));
    for(int i=0;i<15;i++){
        GscEntityRef ref=placed;
        memset(&x,0,sizeof(x));x.type=1;strcpy(x.string,"stand");out=before;
        switch(i){
        case 0:x.type=5;break;case 1:x.type=0;break;case 2:x.type=2;break;
        case 3:memset(x.string,'x',sizeof(x.string));break;
        case 4:ref.epoch++;break;case 5:ref.generation++;break;
        case 6:level.spawning=qtrue;break;case 7:level.restarted=1;break;
        case 8:cod1EntityReady=0;break;
        case 9:ref=(GscEntityRef){cod1EntityEpoch,0,1};break;
        case 10:ref=chatRefs[0];break;
        case 11:ref=(GscEntityRef){cod1EntityEpoch,142,3};break;
        case 12:actor->modelBusy=1;break;case 13:actor->modelMethodBusy=1;break;
        case 14:actor->owner.generation++;break;
        }
        memcpy(&expect,actor,sizeof(expect));
        assert(!h.write(NULL,&ref,"anim_pose",&x,NULL,0));
        if(i>=4)assert(!h.read(NULL,&ref,"anim_pose",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
        assert(!memcmp(&expect,actor,sizeof(expect)));
        level.spawning=qfalse;level.restarted=0;cod1EntityReady=1;
        memcpy(actor,&saved,sizeof(saved));guards++;
    }
    assert(!h.read(NULL,&placed,"anim_pose",(GscStringCastValue*)actor,NULL,0));
    assert(!h.write(NULL,&placed,"anim_pose",(GscStringCastValue*)actor,NULL,0));
    assert(!h.read(NULL,&placed,"anim_pose",&out,(char*)actor,8));
    assert(!h.write(NULL,&placed,"anim_pose",&x,(char*)actor,8));
    assert(!memcmp(&saved,actor,sizeof(saved)));
    printf("pose %d rows=945 accepted=%d unset=%d empty=%d invalid=%d protected=4\n",vm,ok,unset,empty,guards);
}
void pose_retirement(int vm){
    GscSessionActorBootstrapHost a;bind_actors(&a);
    GscEntityFieldHost h=a.fields;
    cod1ActorRecord_t *actor=cod1Actors+row_result.lease.actorIndex;
    GscStringCastValue out,before,x={0};
    x.type=1;strcpy(x.string,"stand");
    assert(actor->scriptStrings.posePresent&&!strcmp(actor->scriptStrings.pose,"crouch"));
    ActorRetireEntity(&placed);
    assert(!cod1ActorByEntity[placed.slot]&&!actor->scriptStrings.posePresent);
    for(int k=0;k<sizeof(actor->scriptStrings.pose);k++)assert(!actor->scriptStrings.pose[k]);
    memset(&before,0x71,sizeof(before));out=before;
    assert(!h.read(NULL,&placed,"anim_pose",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
    assert(!h.write(NULL,&placed,"anim_pose",&x,NULL,0));
    assert(!h.read(NULL,&placed,"model",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
    printf("pose retirement %d cleared=1 retired=1\n",vm);
}
static void check_actor_models(int vm){
    GscSessionActorBootstrapHost set;
    GscStringCastValue out,sentinel;
    cod1ActorRecord_t*a=cod1Actors+fieldLease.actorIndex;
    static cod1ActorRecord_t saved;
    static cod1SentientRecord_t sentient;
    static gentity_t entity;
    int initialIndex=g_entities[placed.slot].s.modelindex;
    unsigned config=0,queries=0,denied=0,drift=0;
    assert(actorTableIndex==193&&actorConfig==2&&actorQueries==4);
    bind_actors(&set);actorFields=set.fields;
    assert(actorFields.classify(NULL,&placed,"MoDeL",NULL,0)==1);
    memset(&sentinel,0x43,sizeof(sentinel));
    for(unsigned group=0;group<3;group++){
        actorZero=group==1;
        for(unsigned n=0;n<256;n++){
            actorCase(n);out=sentinel;
            g_entities[placed.slot].s.modelindex=17+(n==17);
            memcpy(&saved,a,sizeof(saved));entity=g_entities[placed.slot];
            assert(actorFields.read(NULL,&placed,n&1?"MODEL":"model",&out,NULL,0));
            assert(out.type==1&&!strcmp(out.string,actorName)&&actorConfig==1&&actorQueries==(n?2:0));
            assert(!memcmp(a,&saved,sizeof(saved))&&!memcmp(g_entities+placed.slot,&entity,sizeof(entity)));
            assert(!r243ActorModelReadActive&&!cod1ActorModelRegistryBusyEpoch);
            config+=actorConfig;queries+=actorQueries;
        }
    }
    assert(config==768&&queries==1530);
    for(unsigned f=1;f<=32;f++){
        bind_actors(&set);actorFields=set.fields;actorZero=1;actorCase(f==19?0:193);
        GscEntityRef ref=placed;char err[256]={0};
        actorFault=f;out=sentinel;
        memcpy(&saved,a,sizeof(saved));entity=g_entities[placed.slot];sentient=cod1Sentients[fieldLease.sentientIndex];
        int now=level.time;
        switch(f){
        case 20:++ref.generation;break;
        case 21:++ref.epoch;break;
        case 22:++a->assignedModel.registration.lease.serial;break;
        case 23:++cod1ActorRegisteredModels[193].epoch;break;
        case 24:++cod1ActorRegisteredModels[193].resource.serverId;break;
        case 25:a->assignedModel.registration.reserved=1;break;
        case 26:a->modelBusy=1;break;
        case 27:clip_current();break;
        case 28:level.restarted=1;break;
        case 29:available=0;break;
        case 30:current_mode=5;break;
        case 31:a->assignedModel.registration.modelIndex=MAX_MODELS;break;
        case 32:current_mode=1;break;
        }
        int ok=actorFields.read(NULL,&ref,"model",&out,err,sizeof(err));
        if(ok)printf("model failure unexpectedly accepted fault=%u\n",f);
        assert(!ok&&!memcmp(&out,&sentinel,sizeof(out)));
        assert(!r243ActorModelReadActive&&!cod1ActorModelRegistryBusyEpoch&&!a->modelMethodBusy&&a->modelBusy==(f==26));
        if(f>=20)assert(!actorConfig&&!actorQueries);else ++drift;
        ++denied;
        current_mode=0;level.time=now;level.restarted=0;available=1;
        memcpy(a,&saved,sizeof(saved));g_entities[placed.slot]=entity;cod1Sentients[fieldLease.sentientIndex]=sentient;
    }
    bind_actors(&set);actorFields=set.fields;actorCase(193);
    assert(!actorFields.read(NULL,&placed,"model",(GscStringCastValue*)a,NULL,0));
    assert(!actorFields.read(NULL,&placed,"model",&out,(char*)a,4));
    assert(!actorFields.read(NULL,&placed,"model",(GscStringCastValue*)(cod1ActorRegisteredModels+193),NULL,0));
    assert(!actorFields.read(NULL,&placed,"model",(GscStringCastValue*)&placed,NULL,0));
    assert(!actorConfig&&!actorQueries);
    assert(G_Cod1ActorReadModelField(&placed,&out,NULL,0)&&out.type==1&&!strcmp(out.string,actorName));
    assert(actorConfig==1&&actorQueries==2);
    g_entities[placed.slot].s.modelindex=initialIndex;
    a->assignedModel=originalAssigned;
    memcpy(cod1ActorRegisteredModels,originalBank,sizeof(originalBank));
    printf("actor model %d reads=%u validate=%u drift=%u denied=%u buffers=4 legacy=1 script=2\n",
        vm,config,queries,drift,denied);
}
void test_models(int vm){
    GscSessionActorBootstrapHost a;
    GscStringCastValue out,sentinel;
    int drift=0,bad=0,reads_before;
    assert(modelCalls==2);check_actor_models(vm);check_native(vm);check_count(vm);check_radius(vm);check_actor_text(vm);check_bias(vm);check_pose(vm);
    bind_actors(&a);modelFields=a.fields;
    for(int i=0;i<256;i++){
        char expected[96]={0};
        makeModel(i);if(i)sprintf(expected,"xmodel/Case%03d",i);
        assert(modelFields.classify(NULL,&modelRef,"model",NULL,0)==1);
        assert(modelFields.read(NULL,&modelRef,i&1?"MODEL":"model",&out,NULL,0));
        assert(out.type==1&&!strcmp(out.string,expected));
        assert(modelCalls==3+i);
    }
    memset(&sentinel,0x37,sizeof(sentinel));
    for(int i=1;i<=18;i++){
        bind_actors(&a);makeModel(42);out=sentinel;
        modelMode=i;reads_before=modelCalls;
        int ok=modelFields.read(NULL,&modelRef,"model",&out,why,sizeof(why));
        if(ok||modelCalls!=reads_before+1)fprintf(stderr,"unexpected mode=%d ok=%d reads=%d\n",i,ok,modelCalls-reads_before);
        assert(!ok&&!memcmp(&out,&sentinel,sizeof(out))&&modelCalls==reads_before+1);++drift;
        modelMode=0;cod1SentientByEntity[156]=cod1ActorByEntity[156]=0;
        level.restarted=0;cod1EntityReady=1;put_time(5000);
    }
    bind_actors(&a);reads_before=modelCalls;
    for(int i=0;i<17;i++){
        makeModel(42);out=sentinel;
        gentity_t*e=g_entities+156;
        switch(i){
        case 0:e->s.modelindex=-1;break;
        case 1:e->s.modelindex=MAX_MODELS;break;
        case 2:e->s.density=0;break;
        case 3:e->r.bmodel=qtrue;break;
        case 4:e->r.contents=1;break;
        case 5:e->client=g_clients;break;
        case 6:e->s.eType=ET_MOVER;break;
        case 7:e->classname="script_origin";break;
        case 8:++modelRef.generation;break;
        case 9:++modelRef.epoch;break;
        case 10:e->inuse=0;break;
        case 11:e->s.number=155;break;
        case 12:e->r.svFlags|=SVF_CASTAI;break;
        case 13:level.restarted=1;break;
        case 14:cod1EntityReady=0;break;
        case 15:cod1SentientByEntity[156]=1;break;
        case 16:cod1ActorByEntity[156]=1;break;
        }
        assert(!modelFields.read(NULL,&modelRef,"model",&out,why,sizeof(why)));
        assert(!memcmp(&out,&sentinel,sizeof(out))&&modelCalls==reads_before);++bad;
        level.restarted=0;cod1EntityReady=1;cod1SentientByEntity[156]=cod1ActorByEntity[156]=0;
    }
    makeModel(9);
    assert(!modelFields.read(NULL,&modelRef,"model",(GscStringCastValue*)&modelRef,NULL,0));
    assert(!modelFields.read(NULL,&modelRef,"model",(GscStringCastValue*)g_entities,NULL,0));
    assert(!modelFields.read(NULL,&modelRef,"model",&out,(char*)&out,1));
    assert(!modelFields.read(NULL,&modelRef,"model",&out,(char*)&modelRef,1));
    assert(!modelFields.read(NULL,&modelRef,"model",NULL,NULL,0));
    assert(!modelFields.write(NULL,&modelRef,"model",&sentinel,why,sizeof(why)));
    assert(modelCalls==reads_before);
    GscEntityRef old=modelRef;
    modelRef.generation=++cod1EntityGeneration[156];
    assert(!modelFields.read(NULL,&old,"model",&out,NULL,0));
    assert(modelFields.read(NULL,&modelRef,"model",&out,NULL,0)&&!strcmp(out.string,"xmodel/Case009"));
    assert(modelCalls==reads_before+1);
    printf("model %d slots 256 script 2 drift %d unsupported %d alias 5 readonly 1 recycled 1\n",vm,drift,bad);
}
typedef struct {char key[64],text[128];unsigned type,bits;} DeclarationRow;
typedef struct {unsigned map,ordinal,pairs,flags;} InputRecord;
static DeclarationRow declaredRows[MAX_SPAWN_VARS];
static unsigned publishedCount,publicationMaps;
static void check_published(unsigned expected){
    GscBspEntityBatch group;
    resetvars();level.spawning=qfalse;cod1EntityReady=1;
    assert(G_Cod1BspFieldsTake(&group)&&group.count==expected&&group.current(&group));
    assert(!G_Cod1BspFieldsTake(&group));
    if(expected){
        unsigned slot=group.fields[0].owner.slot;
        ++cod1EntityGeneration[slot];assert(!group.current(&group));
        --cod1EntityGeneration[slot];assert(group.current(&group));
    }
    publishedCount+=expected;++publicationMaps;
}
/* Real declaration parsing, spawner intake and terminal field commit.
 * Supply fresh test map epochs and slots. No AI or map receipt here. */
void source_samples(void){
    FILE*f=fopen("spawners.bin","rb");assert(f&&sizeof(DeclarationRow)==200&&sizeof(InputRecord)==16);
    FILE*k=fopen("keys.bin","rb");assert(k);size_t length=fread(keyText,1,sizeof(keyText),k);assert(feof(k));fclose(k);
    InputRecord in;int map=-1;
    unsigned rows=0,pairs=0,tags[6]={0},guards=0,local=0,count=0,pf=0,pfCount=0;
    static char classText[MAX_GENTITIES][128];
    available=1;
    while(fread(&in,sizeof(in),1,f)){
        assert(in.pairs&&in.pairs<=MAX_SPAWN_VARS&&in.map<33);
        if(map!=(int)in.map){
            assert(map<(int)in.map);
            if(map>=0)check_published(local);
            map=(int)in.map;count=local=0;
            ActorPoolReset();NativeStaticMapReset();
            memset(&level,0,sizeof(level));memset(g_entities,0,sizeof(g_entities));
            memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
            ++cod1EntityEpoch;cod1EntityActive=1;cod1EntityReady=0;
            level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=MAX_CLIENTS;level.spawning=qtrue;
            level.framenum=100;level.time=5000;level.previousTime=4950;
            g_gametype.integer=GT_SINGLE_PLAYER;
            G_Cod1SpawnerMapBegin();
            assert(G_Cod1EntitySelectBspFieldDeclarationText(keyText,length,NULL,0));
            assert(G_Cod1BspFieldsBegin());
        }
        unsigned slot=MAX_CLIENTS+count++;
        assert(slot<ENTITYNUM_MAX_NORMAL);level.num_entities=(int)slot+1;
        gentity_t*sp=g_entities+slot;
        sp->inuse=1;sp->s.number=(int)slot;cod1EntityGeneration[slot]=9;
        sp->spawnflags=(int)in.flags;
        GscEntityRef ref;assert(G_Cod1EntityCapture(sp,&ref));
        resetvars();assert(fread(declaredRows,sizeof(*declaredRows),in.pairs,f)==in.pairs);
        for(unsigned j=0;j<in.pairs;j++){
            const DeclarationRow*a=declaredRows+j;assert(!a->key[63]&&!a->text[127]);
            tokenpair(a->key,a->text);
            if(PlacedTextEqual(a->key,"classname")){strcpy(classText[slot],a->text);sp->classname=classText[slot];}
            if(PlacedTextEqual(a->key,"count"))sp->count=atoi(a->text);
        }
        assert(sp->classname&&(sp->spawnflags&1));
        cod1BspEntityRecord_t rec;
        assert(G_Cod1BspFieldsStage(&ref,1,&rec)&&rec.spawner&&rec.epoch==ref.epoch);
        unsigned pos=0;
        for(unsigned j=0;j<in.pairs;j++){
            const DeclarationRow*a=declaredRows+j;++pairs;
            if(!a->type)continue;
            assert(pos<rec.count);
            const GscBspEntityField*v=&rec.fields[pos++];
            assert(ActorRefEqual(&v->owner,&ref)&&PlacedTextEqual(v->name,a->key)&&v->value.type==a->type);
            unsigned bits=0;
            if(a->type==1)assert(!strcmp(v->value.string,a->text));
            else{
                if(a->type==4)memcpy(&bits,&v->value.number,4);
                else{assert(a->type==5);memcpy(&bits,&v->value.integer,4);}
                assert(bits==a->bits);
            }
            ++tags[a->type];
        }
        assert(pos==rec.count);
        assert(!G_Cod1BspFieldsCommit(&ref,&rec));++guards;
        assert(G_Cod1SpawnerIntake(sp)&&G_Cod1SpawnerIntakeIdentity(&ref));
        ++cod1EntityGeneration[slot];assert(!G_Cod1BspFieldsCommit(&ref,&rec));++guards;--cod1EntityGeneration[slot];
        sp->r.linked=qtrue;assert(!G_Cod1BspFieldsCommit(&ref,&rec));++guards;sp->r.linked=qfalse;
        sp->spawnflags^=1;assert(!G_Cod1BspFieldsCommit(&ref,&rec));++guards;sp->spawnflags^=1;
        assert(cod1OrdinaryBsp.count==local);
        assert(G_Cod1BspFieldsCommit(&ref,&rec));
        for(unsigned j=0;j<rec.count;j++)
            assert(!memcmp(cod1OrdinaryBsp.fields+local+j,rec.fields+j,sizeof(*rec.fields)));
        local+=rec.count;++rows;
        if(map==12){pf+=rec.count;++pfCount;}
    }
    assert(feof(f));fclose(f);assert(map>=0);check_published(local);
    assert(rows==1918&&pairs==18459&&publishedCount==2887&&pf==69&&pfCount==92&&guards==4*rows);
    assert(tags[1]==269&&tags[4]==348&&tags[5]==2270);
    printf("sources maps=%u rows=%u pairs=%u fields=%u strings=%u float=%u int=%u pf=%u guards=%u\n",
        publicationMaps,rows,pairs,publishedCount,tags[1],tags[4],tags[5],pf,guards);
    ActorPoolReset();NativeStaticMapReset();
}
/* Deliberately invalidate the completed connection after a successful
 * small Session. Restoring a byte cannot renew the reservation. */
void bias_lifetime(int vm){
    GscSessionActorBootstrapHost a;bind_actors(&a);
    GscEntityFieldHost h=a.fields;GscEntityRef ref={cod1EntityEpoch,0,1};
    GscStringCastValue out={0},before,x={0};
    x.type=5;x.integer=-150;
    assert(ScriptSentientOwner(&ref));
    assert(h.write(NULL,&ref,"threatbias",&x,NULL,0));
    assert(h.read(NULL,&ref,"threatbias",&out,NULL,0)&&out.type==5&&out.integer==-150);
    memset(&before,0x71,sizeof(before));out=before;
    if(vm)++g_clients[0].ps.persistant[PERS_SPAWN_COUNT];
    else g_clients[0].pers.connected=CON_DISCONNECTED;
    assert(!h.read(NULL,&ref,"threatbias",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
    assert(!h.write(NULL,&ref,"threatbias",&x,NULL,0));
    g_clients[0].ps.persistant[PERS_SPAWN_COUNT]=1;g_clients[0].pers.connected=CON_CONNECTED;
    assert(!h.read(NULL,&ref,"threatbias",&out,NULL,0)&&!memcmp(&out,&before,sizeof(out)));
    assert(!h.write(NULL,&ref,"threatbias",&x,NULL,0)&&!ScriptSentientOwner(&ref));
    printf("connection %d retired=1 revival=0\n",vm);
}
