#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor_grenade.h"
#include "g_cod1_actor_face_tags.h"
#include "g_cod1_native_grenade.h"
#include "bg_cod1_weapondef.h"
#include "gsc_host/g_cod1_actor_grenade_arc.h"
#include <assert.h>

#define CHECK(condition) do { if(!(condition)){ \
 fprintf(stderr,"held:%d: %s\n",__LINE__,#condition);return 1; } } while(0)

gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_gametype,g_gravity;
static qboolean g_cod1MapEntities;
static uint64_t cod1EntityEpoch,cod1ActorEngineSceneBusyEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady,cod1EntityActive;
static cod1ActorWeaponFieldHost_t cod1ActorWeaponFields;
static uint64_t cod1ActorWeaponFieldsEpoch,cod1ActorModelRegistryBusyEpoch;

static int ActorTopologyStageValid(const cod1ActorLease_t*,int);
static int ActorModelTopologyStageValid(const cod1ActorLease_t*,int);
static int ActorApplyModel(const cod1ActorModelRegistration_t*,const cod1ActorModelComposition_t*,
    const cod1ActorRegisteredAttachments_t*,int,cod1ActorAssignedModel_t*,char*,size_t,int);
static int ActorAcquireModelRegistration(const cod1ActorLease_t*,const cod1ModelPrecache_t*,
    cod1ActorModelRegistration_t*,char*,size_t,int);
static int ActorApplyRegistration(const cod1ActorModelRegistration_t*,int,int);
static void EntityError(char*,size_t,const char*);

#include "native_held_bodies.inc"
#include "g_cod1_grenade_hints.inc"

static const GscEntityRef receiver={7,MAX_CLIENTS+3,11},original={7,1,1},shot={7,MAX_CLIENTS+9,21},other={7,MAX_CLIENTS+5,18};
static const char world_name[]="xmodel/grenade_hand_model",projectile_name[]="xmodel/grenade_flight_model";
static const char hand_tag[]="tag_weapon_right", foreign_model[]="xmodel/unrelated";
static const vec3_t saved_launch={71,19,88}, saved_velocity={-13,17,29}, hand_origin={13,31,77};
static cwDef_t weapon;
static unsigned revis,queries,registrations,applies,tags,links,creates;
static int control,live;
static int order[16],cursor;
enum {NORMAL,REVISE_ON_REGISTER,RETIRE_DURING_SECOND_MODEL,FAIL_TAG,RETIRE_ON_LINK};
enum {LOOKUP=1,REMOVE=2,ACQUIRE=3,APPEND=4,READTAG=5,LINK=6};

void QDECL G_Error(const char*fmt,...){(void)fmt;assert(0);}
int Q_stricmp(const char*a,const char*b){return _stricmp(a,b);}
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,(size_t)n);}
void Q_strncpyz(char*dest,const char*src,int cap){assert(cap>0);strncpy(dest,src,cap-1);dest[cap-1]=0;}
int G_Cod1EntityStorageProtected(const void *p,size_t size) {
    return NativeGrenadeOverlap(p,size,cod1Actors,sizeof(cod1Actors)) ||
        NativeGrenadeOverlap(p,size,nativeGrenadeForecasts,sizeof(nativeGrenadeForecasts));
}
static void EntityError(char*error,size_t size,const char*message){(void)error;(void)size;(void)message;}
unsigned CW_RegistryRevision(void){return revis;}
int CW_Find(const char*name){(void)name;return -1;}
const cwDef_t *CW_Get(int index){return index==3 ? &weapon : NULL;}
const char *CW_String(const cwDef_t*def,const char*field){
    assert(def==&weapon);
    if(!strcmp(field,"worldModel")) return world_name;
    if(!strcmp(field,"projectileModel")) return projectile_name;
    if(!strcmp(field,"weaponType")) return "grenade";
    return "";
}
double CW_Number(const cwDef_t*def,const char*field){(void)def;(void)field;return 0;}

static int ActorApplyRegistration(const cod1ActorModelRegistration_t*registration,int spawning,int busy){
    (void)spawning;(void)busy;
    assert(ActorLeaseValid(&registration->lease));
    queries++;
    order[cursor++]=LOOKUP;
    return registration->modelIndex!=0;
}

static int ActorAcquireModelRegistration(const cod1ActorLease_t*lease,const cod1ModelPrecache_t*request,
    cod1ActorModelRegistration_t*out,char*error,size_t size,int methodOwned) {
    (void)error;(void)size;
    assert(ActorLeaseValid(lease) && methodOwned==1 && cod1Actors[lease->actorIndex].modelMethodBusy);
    assert(request->bytes==sizeof(*request) && request->version==COD1_PRECACHE_VERSION);
    assert(!strcmp(request->name,world_name) && strcmp(request->name,projectile_name));
    memset(out,0,sizeof(*out));
    out->lease=*lease;out->modelIndex=43;strcpy(out->nativeName,request->name);
    registrations++;order[cursor++]=ACQUIRE;
    if(control==REVISE_ON_REGISTER)revis++;
    return 1;
}

static int ActorApplyModel(const cod1ActorModelRegistration_t*base,const cod1ActorModelComposition_t*composition,
    const cod1ActorRegisteredAttachments_t*attachments,int relink,cod1ActorAssignedModel_t*out,
    char*error,size_t size,int methodOwned) {
    cod1ActorRecord_t*record=cod1Actors+base->lease.actorIndex;

    (void)error;(void)size;
    assert(methodOwned==1 && record->modelMethodBusy==1 && relink==0);
    assert(ActorTopologyStageValid(&base->lease,0) && composition->descriptorCount==attachments->count+1);
    order[cursor++]=attachments->count<record->registeredAttachments.count ? REMOVE : APPEND;
    record->modelComposition=*composition;
    record->registeredAttachments=*attachments;
    record->dobj.summary.topologySerial++;
    *out=record->assignedModel;
    applies++;
    if(control==RETIRE_DURING_SECOND_MODEL && applies==2)
        cod1EntityGeneration[shot.slot]++;
    return 1;
}

int G_Cod1ActorFaceTagMatrix(const GscEntityRef*ref,const char*tag,int now,float out[16],
    int (*current)(void*),void*context) {
    assert(!strcmp(tag,hand_tag) && ActorRefEqual(ref,&receiver) && now==level.time);
    assert(!cod1Actors[0].modelMethodBusy && current(context)==1);
    tags++;order[cursor++]=READTAG;
    if(control==FAIL_TAG)
        return 0;
    memset(out,0,16*sizeof(float));
    VectorCopy(hand_origin,out+12);
    return 1;
}

void trap_LinkEntity(gentity_t *entity) {
    assert(entity==g_entities+shot.slot);
    assert(NativeGrenadeRefEqual(&NativeGrenadeForecastOwner(&shot)->launcher,&receiver));
    assert(VectorCompare(entity->r.currentOrigin,saved_launch)&&VectorCompare(entity->s.pos.trDelta,saved_velocity));
    entity->r.linked=qtrue;
    links++;order[cursor++]=LINK;
    if(control==RETIRE_ON_LINK) {
        cod1EntityGeneration[shot.slot]++;
        VectorSet(entity->r.currentOrigin,100,200,300);
    }
}

int trap_Cod1SpatialBoxSight(const cod1SpatialTraceQuery_t*q,int*blocked){
    (void)q;(void)blocked;assert(0);return COD1_SPATIAL_INVALID;
}
int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t*q,trace_t*result){
    (void)q;(void)result;assert(0);return COD1_SPATIAL_INVALID;
}
int G_Cod1NativeGrenadeCreate(const cod1NativeGrenadeRequest_t*request,GscEntityRef*out,
    int (*current)(void*),void*context){
    (void)request;(void)out;(void)current;(void)context;creates++;return 0;
}

static int current(void *context){return context==&live && live;}

static void install(const GscEntityRef*ref,int type){
    gentity_t*e=g_entities+ref->slot;
    e->inuse=qtrue;e->s.number=(int)ref->slot;e->s.eType=type;
    e->r.linked=qtrue;
    cod1EntityGeneration[ref->slot]=ref->generation;
}
static void sentient(unsigned row,const GscEntityRef*ref,unsigned kind,unsigned pool,unsigned team){
    cod1SentientRecord_t*s=cod1Sentients+row;
    s->owner=*ref;s->serial=101+row;s->activation=0;
    s->kind=kind;s->actorIndex=pool;s->defaults.team=team;
    cod1SentientByEntity[ref->slot]=row+1;
}
static void attachment(const char *name,int index,const char *tag){
    cod1ActorRecord_t*a=&cod1Actors[0];
    cod1ActorModelRegistration_t*r=&a->registeredAttachments.models[a->registeredAttachments.count++];
    cod1DObjModel_t*m=&a->modelComposition.descriptors[a->modelComposition.descriptorCount++];
    memset(r,0,sizeof(*r));memset(m,0,sizeof(*m));
    r->lease=a->assignedModel.registration.lease;r->modelIndex=index;strcpy(r->nativeName,name);
    strcpy(m->model,name);strcpy(m->tag,tag);
}
static void reset(int scenario) {
    cod1ActorRecord_t*a=&cod1Actors[0];
    C1GrenadeForecastOwner *record;
    cod1ActorLease_t lease;
    gentity_t *missile=g_entities+shot.slot;

    memset(&level,0,sizeof(level));
    memset(g_entities,0,sizeof(g_entities));memset(g_clients,0,sizeof(g_clients));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    memset(nativeGrenadeForecasts,0,sizeof(nativeGrenadeForecasts));memset(cod1Actors,0,sizeof(cod1Actors));
    memset(cod1Sentients,0,sizeof(cod1Sentients));memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));
    memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
    cod1EntityActive=cod1EntityReady=1;cod1EntityEpoch=7;
    cod1ActorEngineSceneBusyEpoch=cod1ActorModelRegistryBusyEpoch=0;
    g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;g_gravity.value=800;
    level.num_entities=shot.slot+1;level.maxclients=1;level.time=550;level.previousTime=500;level.framenum=7;
    queries=registrations=applies=tags=links=creates=cursor=0;
    live=1;control=scenario;revis=4;
    memset(&weapon,0,sizeof(weapon));weapon.hash=131;
    install(&original,ET_PLAYER);install(&receiver,ET_GENERAL);
    install(&other,ET_GENERAL);install(&shot,ET_MISSILE);
    g_entities[receiver.slot].r.svFlags=SVF_NOCLIENT;
    g_entities[receiver.slot].health=100;
    missile->r.ownerNum=original.slot;missile->parent=g_entities+original.slot;
    missile->nextthink=780;missile->s.pos.trType=TR_GRAVITY;missile->s.pos.trTime=500;
    VectorSet(missile->r.currentOrigin,10,20,30);VectorCopy(missile->r.currentOrigin,missile->s.pos.trBase);
    VectorSet(missile->s.pos.trDelta,3,7,9);
    NativeGrenadeRegister(&shot);
    NativeGrenadeRecordLauncher(&shot,&original);
    NativeGrenadeRememberWeapon(&shot,&(cod1NativeGrenadeRequest_t){.definition=3,.revision=4,.resourceHash=131});
    record=NativeGrenadeForecastOwner(&shot);
    record->secondary=other;
    record->forecastPublished=qtrue;
    VectorSet(record->forecast.origin,41,23,17);
    record->forecast.returnTime=717;record->forecast.sampleTime=688;
    sentient(0,&receiver,COD1_ACTOR_LEASE_ACTOR,0,2);
    sentient(1,&original,COD1_ACTOR_LEASE_PLAYER,COD1_ACTOR_NO_INDEX,1);
    a->owner=receiver;a->sentientIndex=0;
    a->serial=cod1Sentients[0].serial;a->alive=a->nativeDataInitialized=1;
    a->spatial.linked=1;
    cod1ActorByEntity[receiver.slot]=1;
    cod1Sentients[0].enemyKnown=1;
    a->grenade1164=shot;a->nativeInteraction1170=1;
    a->trainingFields.grenadeAmmo=4;
    a->defaults.allocation.cell0120=1;
    VectorCopy(saved_launch,a->grenadePreparation.launch);
    VectorCopy(saved_velocity,a->grenadePreparation.velocity);
    assert(ActorGrenadeSentient(&receiver,&lease));
    a->assignedModel.registration.lease=lease;
    a->assignedModel.registration.modelIndex=5;
    strcpy(a->assignedModel.registration.nativeName,"xmodel/actor");
    a->modelComposition.descriptorCount=1;
    strcpy(a->modelComposition.descriptors[0].model,"xmodel/actor");
    a->dobj.present=1;a->dobj.summary.topologySerial=10;
}

static int held_state(void) {
    const C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(&shot);
    const gentity_t*e=g_entities+shot.slot;
    const cod1GrenadeTerminal_t terminal={.ref=shot,.launcher=receiver,.now=550};

    return record->held && !record->holding && NativeGrenadeLauncherCurrent(&terminal) &&
        NativeGrenadeRefEqual(&record->secondary,&other) && e->s.pos.trType==TR_STATIONARY &&
        e->s.pos.trTime==500 && e->r.ownerNum==(int)original.slot && e->nextthink==780 &&
        e->r.currentOrigin[0]==10 && e->s.pos.trDelta[0]==3 &&
        record->forecastPublished && record->forecast.origin[0]==41 &&
        record->forecast.returnTime==717 && record->forecast.sampleTime==688 &&
        cod1Actors[0].defaults.allocation.cell0120==3 && !cod1Actors[0].grenadePreparation.busy;
}

int main(void) {
    cod1ActorRecord_t*a=&cod1Actors[0];
    C1GrenadeForecastOwner*record=&nativeGrenadeForecasts[shot.slot];
    gentity_t *e=g_entities+shot.slot;
    GscEntityRef thrown={0};

    reset(NORMAL);
    CHECK(G_Cod1ActorGrenadePickup(&receiver,current,&live)==COD1_ACTOR_GRENADE_READY && held_state());
    CHECK(a->registeredAttachments.count==1 && registrations==1 && applies==1 && !links && !creates);
    CHECK(cursor==2 && order[0]==ACQUIRE && order[1]==APPEND);
    puts("NATIVE_HELD exact_world_model_and_split_trace_attribution=1");

    cursor=0;
    CHECK(G_Cod1ActorGrenadeThrow(&receiver,&thrown,current,&live)==COD1_ACTOR_GRENADE_READY);
    CHECK(cursor==4 && order[0]==LOOKUP && order[1]==REMOVE && order[2]==READTAG && order[3]==LINK);
    CHECK(ActorRefEqual(&thrown,&shot) && ActorRefEqual(&a->grenade1164,&shot) && !creates && links==1);
    CHECK(e->nextthink==780 && e->s.pos.trType==TR_GRAVITY && e->s.pos.trTime==550);
    CHECK(e->r.ownerNum==receiver.slot && e->parent==g_entities+receiver.slot);
    CHECK(!record->secondary.epoch && !record->held && !record->holding && !record->forecastPublished);
    CHECK(record->forecast.returnTime==717 && record->forecast.sampleTime==688 && record->forecast.origin[0]==0 && record->forecast.origin[1]==0 && record->forecast.origin[2]==0);
    CHECK(!a->registeredAttachments.count && a->trainingFields.grenadeAmmo==4 && !a->nativeInteraction1170);
    puts("NATIVE_HELD detach_real_tag_then_same_slot_single_link=1");

    reset(NORMAL);
    attachment(foreign_model,19,hand_tag);
    attachment(world_name,43,hand_tag);
    attachment(foreign_model,20,"tag_other");
    CHECK(G_Cod1ActorGrenadePickup(&receiver,current,&live)==COD1_ACTOR_GRENADE_READY && held_state());
    CHECK(applies==2 && a->registeredAttachments.count==3 && queries==2 && registrations==1);
    CHECK(order[2]==REMOVE && order[3]==ACQUIRE && order[4]==APPEND);
    CHECK(!strcmp(a->registeredAttachments.models[0].nativeName,foreign_model) &&
        !strcmp(a->registeredAttachments.models[1].nativeName,foreign_model) &&
        !strcmp(a->registeredAttachments.models[2].nativeName,world_name));
    puts("NATIVE_HELD exact_pair_only_removed_and_reappended=1");

    reset(NORMAL);
    for(int i=1;i<COD1_DOBJ_MODELS_MAX;i++)attachment(foreign_model,20+i,hand_tag);
    CHECK(G_Cod1ActorGrenadePickup(&receiver,current,&live)==COD1_ACTOR_GRENADE_READY && held_state());
    CHECK(a->registeredAttachments.count==COD1_DOBJ_MODELS_MAX-1 && !applies && !registrations && !links);
    puts("NATIVE_HELD full_dobj_preserves_models_and_still_transfers_body=1");

    reset(REVISE_ON_REGISTER);
    CHECK(G_Cod1ActorGrenadePickup(&receiver,current,&live)==COD1_ACTOR_GRENADE_UNAVAILABLE);
    CHECK(!record->held && !record->holding && ActorRefEqual(&record->launcher,&original) &&
        e->s.pos.trType==TR_GRAVITY && !applies && !a->modelMethodBusy);
    puts("NATIVE_HELD retired_weapon_receipt_prevents_publication=1");

    reset(RETIRE_DURING_SECOND_MODEL);
    attachment(world_name,43,hand_tag);
    attachment(foreign_model,20,"tag_other");
    CHECK(G_Cod1ActorGrenadePickup(&receiver,current,&live)==COD1_ACTOR_GRENADE_UNAVAILABLE);
    CHECK(applies==3 && !a->modelMethodBusy && !a->grenadePreparation.busy);
    CHECK(!strcmp(a->registeredAttachments.models[0].nativeName,world_name) &&
        !strcmp(a->registeredAttachments.models[1].nativeName,foreign_model));
    CHECK(!record->held && !record->holding && e->s.pos.trType==TR_GRAVITY);
    puts("NATIVE_HELD missile_retirement_restores_exact_actor_composition=1");

    reset(NORMAL);
    CHECK(G_Cod1ActorGrenadePickup(&receiver,current,&live)==COD1_ACTOR_GRENADE_READY);
    control=FAIL_TAG;
    CHECK(G_Cod1ActorGrenadeThrow(&receiver,&thrown,current,&live)==COD1_ACTOR_GRENADE_UNAVAILABLE);
    CHECK(held_state() && applies==3 && !links && a->registeredAttachments.count==1);
    puts("NATIVE_HELD missing_tag_preserves_held_projectile_and_attachment=1");

    reset(NORMAL);
    CHECK(G_Cod1ActorGrenadePickup(&receiver,current,&live)==COD1_ACTOR_GRENADE_READY);
    control=RETIRE_ON_LINK;
    thrown=(GscEntityRef){0};
    CHECK(G_Cod1ActorGrenadeThrow(&receiver,&thrown,current,&live)==COD1_ACTOR_GRENADE_UNAVAILABLE);
    CHECK(!thrown.epoch && links==1 && e->r.currentOrigin[0]==100 && !a->grenadePreparation.busy);
    puts("NATIVE_HELD release_does_not_write_success_into_reused_slot=1");

    reset(NORMAL);
    memset(&a->grenade1164,0,sizeof(a->grenade1164));
    CHECK(G_Cod1ActorGrenadePickup(&receiver,current,&live)==COD1_ACTOR_GRENADE_UNDEFINED &&
        !registrations && !applies && !links);
    puts("NATIVE_HELD empty_observation_is_native_noop=1");

    {
        GscActorGrenadeRequest q={.entity=receiver,.runtime_identity=19,.now_ms=550};
        GscActorGrenadeReply reply={0};
        const char *why;

        reset(NORMAL);
        q.method=GSC_ACTOR_GRENADE_PICKUP;
        CHECK(!G_Cod1ActorGrenadeInvoke(&q,&reply,current,&live));
        CHECK(held_state() && reply.kind==GSC_ACTOR_GRENADE_RESULT_VOID);
        a->nativeInteraction1170=0;
        q.method=GSC_ACTOR_GRENADE_THROW;
        CHECK(!G_Cod1ActorGrenadeInvoke(&q,&reply,current,&live));
        CHECK(reply.kind==GSC_ACTOR_GRENADE_RESULT_VOID && links==1 && !creates &&
              !record->held && !a->nativeInteraction1170 && a->trainingFields.grenadeAmmo==4);
        puts("ACTOR_SCRIPT owned_held_throw_needs_no_fresh_preparation=1");

        reset(NORMAL);
        q.method=GSC_ACTOR_GRENADE_THROW;
        memset(&a->grenade1164,0,sizeof(a->grenade1164));
        a->nativeInteraction1170=0; reply.kind=99;
        why=G_Cod1ActorGrenadeInvoke(&q,&reply,current,&live);
        CHECK(why && strstr(why,"prepared throw") && reply.kind==99 && !links && !creates);
        puts("ACTOR_SCRIPT unprepared_fresh_throw_is_error=1");

        reset(NORMAL);
        q.method=GSC_ACTOR_GRENADE_CHECK;
        strcpy(q.mode,"mortar");
        CHECK(!G_Cod1ActorGrenadeInvoke(&q,&reply,current,&live));
        CHECK(reply.kind==GSC_ACTOR_GRENADE_RESULT_UNDEFINED && a->nativeInteraction1170);
        puts("ACTOR_SCRIPT unknown_mode_not_read_when_enemy_absent=1");

        reset(NORMAL);
        q.invalid_operands=1;
        q.entity=original; reply.kind=99;
        why=G_Cod1ActorGrenadeInvoke(&q,&reply,current,&live);
        CHECK(why && strstr(why,"no live native Actor") && reply.kind==99);
        q.entity=receiver;
        why=G_Cod1ActorGrenadeInvoke(&q,&reply,current,&live);
        CHECK(why && strstr(why,"expects a vector") && reply.kind==99);
        puts("ACTOR_SCRIPT entity_type_before_getter_error=1");
    }
    puts("PASS native held/Actor grenade cases=13");
    return 0;
}
