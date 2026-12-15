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
static int readBrush;
void bind_actors(GscSessionActorBootstrapHost*);
void put_time(int);
void bind_brush(gentity_t*);
void alter_brush(int);
GscStringCastValue *path_alias(void);
static GscEntityRef brush;
static char inlineName[64];
static int brushCalls,brushMode,replyMode,brushLinks,brushBinds;
static void makeBrush(int idx,int flags){
    gentity_t*e=g_entities+155;
    if(level.num_entities<=155)level.num_entities=156;
    memset(e,0,sizeof(*e));++cod1EntityGeneration[155];
    e->inuse=1;e->s.number=155;e->classname="script_brushmodel";
    sprintf(inlineName,"*%d",idx);e->model=inlineName;e->spawnflags=flags;
    brushMode=replyMode=0;
    assert(G_Cod1EntityCapture(e,&brush));bind_brush(e);
}
static void brushDamage(int m){
    gentity_t*e=g_entities+155;
    if(m>=1&&m<=11){alter_brush(m);return;}
    switch(m){
    case 12:e->s.modelindex++;break;
    case 13:e->spawnflags++;break;
    case 14:e->r.bmodel=qfalse;break;
    case 15:e->r.linked=qfalse;break;
    case 16:e->s.solid=0;break;
    case 17:e->s.eType=ET_GENERAL;break;
    case 18:e->r.svFlags|=SVF_BOT;break;
    case 19:e->r.svFlags|=SVF_CASTAI;break;
    case 20:e->client=g_clients;break;
    case 21:++cod1EntityGeneration[155];break;
    case 22:inlineName[1]='x';break;
    case 23:cod1SentientByEntity[155]=1;break;
    case 24:cod1ActorByEntity[155]=1;break;
    case 25:level.restarted=1;break;
    case 26:cod1EntityReady=0;break;
    case 27:++level.time;break;
    case 28:clip_current();break;
    case 29:++brush.generation;break;
    case 30:{GscStringCastValue out={0};assert(!modelFields.read(NULL,&brush,"spawnflags",&out,NULL,0));break;}
    default:abort();
    }
}
static void brushReply(int key,char*text,int size){
    assert(key==CS_MODELS&&size==MAX_STRING_CHARS);
    brushCalls++;
    if(brushMode==31)memset(text,'A',size);
    else if(brushMode==32){memset(text,'A',128);text[128]=0;}
    else{
        if(replyMode)strcpy(text,"BoundSlotZero");else text[0]=0;
        if(brushMode)brushDamage(brushMode);
    }
}
static void check_brush(int vm){
    GscSessionActorBootstrapHost a;
    GscStringCastValue out,sentinel;
    assert(brushCalls==2);
    bind_actors(&a);modelFields=a.fields;
    FILE*f=fopen("private.bin","rb");assert(f);
    unsigned pair[2];int pairs=0,ones=0,high=0;
    while(fread(pair,sizeof(pair),1,f)){
        makeBrush(pair[0],pair[1]);
        gentity_t *e=g_entities+155;
        int reads=brushCalls;
        assert(modelFields.classify(NULL,&brush,"spawnflags",NULL,0)==1);
        assert(modelFields.classify(NULL,&brush,"model",NULL,0)==1);
        assert(modelFields.read(NULL,&brush,"MoDel",&out,NULL,0)&&out.type==1&&!out.string[0]);
        replyMode=1;e->s.eFlags|=EF_NODRAW;
        assert(modelFields.read(NULL,&brush,"model",&out,NULL,0)&&out.type==1&&!strcmp(out.string,"BoundSlotZero"));
        assert(modelFields.read(NULL,&brush,"SPAWNFLAGS",&out,NULL,0)&&out.type==5&&out.integer==(int)pair[1]);
        assert(brushCalls==reads+2&&e->s.modelindex==(int)pair[0]&&e->r.contents==CONTENTS_SOLID&&(e->s.eFlags&EF_NODRAW));
        if(pair[0]>=256)high++;
        ones+=pair[1];pairs++;
    }
    assert(feof(f)&&pairs==1066&&ones==144&&high>0);fclose(f);
    int flags[6]={0,1,2,3,INT_MIN,INT_MAX};
    for(int i=0;i<6;i++){
        makeBrush(509,flags[i]);
        assert(modelFields.read(NULL,&brush,"spawnflags",&out,NULL,0)&&out.type==5&&out.integer==flags[i]);
    }
    memset(&sentinel,0x71,sizeof(sentinel));
    for(int when=0;when<=1;when++)for(int m=1;m<=(when?32:26);m++){
        bind_actors(&a);makeBrush(5,1);out=sentinel;
        int n=brushCalls;
        if(!when)brushDamage(m);else brushMode=m;
        assert(!modelFields.read(NULL,&brush,"model",&out,NULL,0)&&!memcmp(&out,&sentinel,sizeof(out)));
        assert(brushCalls==n+when);
        if(!when)assert(!modelFields.read(NULL,&brush,"spawnflags",&out,NULL,0)&&!memcmp(&out,&sentinel,sizeof(out)));
        cod1ActorByEntity[155]=cod1SentientByEntity[155]=0;level.restarted=0;cod1EntityReady=1;put_time(5000);
    }
    makeBrush(393,1);GscEntityRef old=brush;makeBrush(393,1);
    assert(!modelFields.read(NULL,&old,"model",&out,NULL,0));
    assert(!modelFields.read(NULL,&brush,"model",path_alias(),NULL,0));
    assert(!modelFields.write(NULL,&brush,"model",&sentinel,NULL,0));
    assert(!modelFields.write(NULL,&brush,"spawnflags",&sentinel,NULL,0));
    assert(modelFields.read(NULL,&brush,"model",&out,NULL,0)&&out.type==1&&!out.string[0]);
    assert(brushLinks==brushBinds);
    printf("brush %d pairs=%d flagged=%d high=%d drift=32 pre=26 signed=6 script=3\n",vm,pairs,ones,high);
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
static int QDECL engine(int op,...){
    va_list ap;va_start(ap,op);int rc=0;
    switch(op){
    case G_SET_BRUSH_MODEL:{
        gentity_t*e=va_arg(ap,gentity_t*);const char*model=va_arg(ap,const char*);
        assert(e==g_entities+155&&!strcmp(model,inlineName)&&e->s.eType==ET_MOVER);
        ++brushBinds;e->s.modelindex=atoi(model+1);e->r.contents=-1;e->r.bmodel=qtrue;e->r.linked=qtrue;e->s.solid=SOLID_BMODEL;break;}
    case G_LINKENTITY:{
        gentity_t*e=va_arg(ap,gentity_t*);
        assert(e==g_entities+155&&e->r.bmodel&&e->r.contents==CONTENTS_SOLID);e->r.linked=qtrue;++brushLinks;break;}
    case G_GET_CONFIGSTRING:{
        int key=va_arg(ap,int);char*text=va_arg(ap,char*);int size=va_arg(ap,int);
        if(readBrush&&key==CS_MODELS)brushReply(key,text,size);else reply(key,text,size);break;}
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
    ++boot_ok;drop_row();modelCalls=modelMode=0;if(!malformed){makeModel(156);makeBrush(5,1);readBrush=1;brushCalls=0;}return 1;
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
    assert(G_Cod1EntitySelectBspFieldDeclarations(&declarations,NULL,0));
    level.spawning=qtrue;assert(G_Cod1PlacedActorIntake(g_entities+143,NULL,0));
    level.spawning=qfalse;assert(G_Cod1EntityCapture(g_entities+143,&placed));
    setup_player();g_entities[0].inuse=1;cod1EntityGeneration[0]=1;g_clients[0].ps.stats[STAT_MAX_HEALTH]=789;g_entities[0].classname="player";g_clients[0].ps.viewheight=60;
    return cod1EntityEpoch;
}
void script_event(const char*label){
    if(!strcmp(label,"inline"))readBrush=0;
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
void test_models(int vm){
    GscSessionActorBootstrapHost a;
    GscStringCastValue out,sentinel;
    int drift=0,bad=0,reads_before;
    assert(modelCalls==2);
    readBrush=1;check_brush(vm);readBrush=0;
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
