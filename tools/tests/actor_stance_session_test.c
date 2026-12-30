/* Genuine Session/VM Task+Frame minting; GAME records/lease/body are production.
 * Source/entity/map/resource leaves are bounded fixtures. No VM/Session stance
 * authority replacements, opaque-struct writes or fabricated call identities. */
#include "../../src/game/g_local.h"
#include "../../src/game/g_cod1_entity_host.h"
#include "../../src/game/g_cod1_actor.h"
#include "../../src/game/g_cod1_spawner.h"
#include "../../src/game/cod1_gsc/gsc_session.h"
#include "../../src/game/cod1_gsc/stance-profile.h"
#include "../../src/game/cod1_gsc/gsc_postcohort_private.h"
#include "../../src/qcommon/cod1_exact_bytes_r242.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL stance Session line=%d: %s\n",__LINE__,#x);exit(1);}}while(0)
gentity_t g_entities[MAX_GENTITIES];gclient_t g_clients[MAX_CLIENTS];level_locals_t level;vmCvar_t g_gametype,g_debugMove;
static uint64_t cod1EntityEpoch;static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];static int cod1EntityReady,cod1EntityActive,cod1EntityCollectionReentered;
static int mapLive=1;static void EntityError(char*,size_t,const char*);
#include "actor_float_layout.inc"
#include "actor_float_core.inc"
void QDECL G_Printf(const char*format,...){(void)format;}
qboolean G_Cod1MapEntities(void){return mapLive?qtrue:qfalse;}
int G_Cod1SpawnerCapture(const struct gentity_s*e,GscEntityRef*out){(void)e;(void)out;return 0;}
uint64_t G_Cod1SpawnerIntakeIdentity(const GscEntityRef*e){(void)e;return 0;}
int G_Cod1SpawnerCollectAll(GscEntityRef*out,size_t cap,size_t*used,char*e,size_t n){(void)out;(void)cap;(void)e;(void)n;if(!used)return 0;*used=0;return 1;}
static int TrainingJumperAllocation(const GscEntityRef*e){(void)e;return 0;}
int G_Cod1TrainingJumperPathFlags(const GscEntityRef*e,const GscNodeRef*n,const float p[6][3],uint16_t out[6],uint64_t*r){(void)e;(void)n;(void)p;(void)out;(void)r;return 0;}
/* No cohort is selected by this public Session path. Hard failure if an
 * unrelated native cohort service unexpectedly enters the measured proof. */
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t id,uint64_t r,const void*g,char*e,size_t n){(void)s;(void)id;(void)r;(void)g;(void)e;(void)n;CHECK(0);return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t id,uint64_t r,const void*g){(void)s;(void)id;(void)r;(void)g;CHECK(0);return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t id,uint64_t r,const void*g,int keep){(void)s;(void)id;(void)r;(void)g;(void)keep;CHECK(0);return 0;}
#include "stance_session_game.inc"
#include "stance_session_build.inc"
static const char*script;static unsigned markers,queries,validations,certificates,cases;static int marker;
static GscEntityRef owner;static uint64_t lastProgram,lastRuntime,lastCatalog,lastTask,lastCall;
static GscSession*activeSession;static uint64_t activeID;
static uint64_t expectedProgram;static int lastNow;
static unsigned faultMode,faultFired,nestedRefusals,gameReturned;static int gameAccepted,gameAllowed;static unsigned gameMask;
static void World(unsigned mask){cod1ActorRecord_t*a;cod1SentientRecord_t*s;
    memset(g_entities,0,sizeof(g_entities));memset(g_clients,0,sizeof(g_clients));memset(&level,0,sizeof(level));
    memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    cod1EntityEpoch=77;cod1EntityReady=cod1EntityActive=mapLive=1;level.time=1000;level.num_entities=MAX_CLIENTS+1;g_gametype.integer=GT_SINGLE_PLAYER;
    memset(&owner,0,sizeof(owner));owner.epoch=77;owner.slot=MAX_CLIENTS;owner.generation=1;g_entities[MAX_CLIENTS].inuse=qtrue;g_entities[MAX_CLIENTS].s.number=MAX_CLIENTS;g_entities[MAX_CLIENTS].targetname="stance_actor";cod1EntityGeneration[MAX_CLIENTS]=1;
    a=cod1Actors;s=cod1Sentients;a->activation=0;a->serial=1;a->owner=owner;a->alive=a->dataInitialized=a->nativeDataInitialized=1;a->sentientIndex=0;a->nativeData.actor.cell0234=mask;
    s->activation=0;s->serial=1;s->owner=owner;s->kind=COD1_ACTOR_LEASE_ACTOR;s->actorIndex=0;cod1ActorByEntity[MAX_CLIENTS]=cod1SentientByEntity[MAX_CLIENTS]=1;
    r243StanceGameActive=NULL;r243StanceGameNonce=0;markers=queries=validations=certificates=0;marker=-1;activeSession=NULL;activeID=0;lastProgram=lastRuntime=lastCatalog=lastTask=lastCall=0;faultMode=faultFired=nestedRefusals=gameReturned=0;gameAccepted=-1;gameAllowed=2;gameMask=mask;expectedProgram=0;lastNow=-1;
}
static int EntityValid(void*u,const GscEntityRef*e){(void)u;return G_Cod1EntitySameAllocation(e);}
static int Lookup(void*u,const char*name,const char*field,GscEntityRef*out,int*found,char*e,size_t n){(void)u;(void)e;(void)n;*found=!strcmp(name,"stance_actor")&&!strcmp(field,"targetname");if(*found)*out=owner;return 1;}
static int SetOrigin(void*u,const GscEntityRef*e,const float p[3],char*error,size_t n){(void)u;(void)error;(void)n;if(!EntityValid(NULL,e))return 0;memcpy(g_entities[e->slot].r.currentOrigin,p,12);marker=(int)p[0];++markers;return 1;}
static int MapCurrent(uint64_t receipt){++certificates;
    if(!faultFired&&((faultMode==1&&r243StanceGameActive)||(faultMode==2&&gameReturned)||(faultMode==3&&r243StanceGameActive))){
        faultFired=1;
        if(faultMode==3){char why[384]={0};CHECK(activeSession&&activeID&&!gsc_session_advance(activeSession,activeID,level.time,why,sizeof(why)));++nestedRefusals;}
        else mapLive=0;
    }
    return receipt==77&&mapLive&&cod1EntityEpoch==77&&cod1EntityReady;}
static int Read(void*u,const char*path,GscSessionSource*out,char*e,size_t n){(void)u;if(strcmp(path,"stance_session.gsc")){if(e&&n)snprintf(e,n,"unexpected test module %s",path);return 0;}out->data=script;out->size=strlen(script);out->token=NULL;return 1;}
static void Release(void*u,const GscSessionSource*s){(void)u;(void)s;}
static int Fog(void*u,uint64_t id,int now,const GscFogEvent*e){(void)u;(void)id;(void)now;(void)e;return 0;}
static int Validate(void*u,const GscEntityRef*e){const R243StanceHost*h=R243GameStanceHost();(void)u;++validations;return h->validate(h->user,e);}
static int Query(void*u,const R243StanceRequest*q,R243StanceReply*out,char*error,size_t n,int(*current)(void*),void*ctx){const R243StanceHost*h=R243GameStanceHost();(void)u;++queries;
    CHECK(q->program==expectedProgram&&q->program&&q->runtime&&q->catalog&&q->call&&q->now>=0&&q->now==level.time-1000);
    lastNow=q->now;lastProgram=q->program;lastRuntime=q->runtime;lastCatalog=q->catalog;lastTask=q->task;lastCall=q->call;
    gameAccepted=h->query(h->user,q,out,error,n,current,ctx);gameAllowed=out->allowed;gameMask=cod1Actors[0].nativeData.actor.cell0234;gameReturned=1;return gameAccepted;}
static unsigned char*Load(const char*name,size_t*n){FILE*f=fopen(name,"rb");long bytes;unsigned char*p;CHECK(f&&!fseek(f,0,SEEK_END)&&(bytes=ftell(f))>0&&!fseek(f,0,SEEK_SET));p=malloc((size_t)bytes);CHECK(p&&fread(p,1,(size_t)bytes,f)==(size_t)bytes&&!fclose(f));*n=(size_t)bytes;return p;}
#include "stance_session_create.inc"
static int Run(const char*source,unsigned mask,int wantedMarker,unsigned wantedQueries,unsigned finalMask,int stack,unsigned fault,const char*scenario){
    static const char*names[]={"generic_human.atr","animation_rig_gear_trainingjump.atr","animation_rig_wire_trainingjump.atr"};
    GscSessionHost host={1,NULL,Read,Release,Fog};GscEntityHost entities={0};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
    GscSessionAnimationNamespaceSelection ns={0};R243StanceHost stance={NULL,Validate,Query,1};GscSession*s=NULL;GscSessionSnapshot view;uint64_t id=0;unsigned i;unsigned char*raw[3]={0};char error[512]={0};const char*stage="world";int ok=0,sessionOK=0;
    World(mask);faultMode=fault;script=source;entities.lookup=Lookup;entities.setorigin=SetOrigin;entities.validate=EntityValid;controls.setorigin=SetOrigin;
#define STEP(name,expression) do{stage=name;if(!(expression))goto done;}while(0)
    for(i=0;i<3;++i){raw[i]=Load(names[i],&ns.catalogs[i].atr_size);ns.catalogs[i].atr_bytes=raw[i];}ns.map_certificate.receipt=77;ns.map_certificate.current=MapCurrent;
    stage="create_mode40";s=FixtureCreate(&host,&entities,&access,&controls,error,sizeof(error));if(!s)goto done;activeSession=s;
    STEP("select_namespace",gsc_session_select_r211_animation_namespace(s,&ns,error,sizeof(error)));
    for(i=0;i<3;++i){free(raw[i]);raw[i]=NULL;}
    STEP("select_stance",gsc_session_select_r243_stance(s,&stance,error,sizeof(error)));
    STEP("prepare_program",gsc_session_prepare_program(s,"stance_session.gsc",1,&id,error,sizeof(error)));activeID=id;expectedProgram=gsc_session_prepared_program_identity(s,id);CHECK(expectedProgram);
    STEP("prepare_runtime",gsc_session_prepare_runtime(s,id,error,sizeof(error)));
    if(stack)STEP("select_stack",gsc_session_select_stack_vm(s,id,error,sizeof(error)));
    stage="start";sessionOK=gsc_session_start(s,id,level.time,error,sizeof(error));
    if(sessionOK){
        if(fault>=4){GscSessionSnapshot waiting;CHECK(gsc_session_snapshot(s,&waiting)&&waiting.state==GSC_SESSION_RUNNING&&queries==0&&markers==0);faultFired=1;
            if(fault==4){++cod1EntityGeneration[MAX_CLIENTS];++cod1Actors[0].serial;}
            if(fault==5)mapLive=0;
            if(fault==7)cod1Actors[0].alive=0;
        }
        level.time=fault==6?999:1050;stage="advance";sessionOK=gsc_session_advance(s,id,level.time,error,sizeof(error));
    }
    CHECK(gsc_session_snapshot(s,&view)&&view.session_id==id&&!r243StanceGameActive);
    if(fault){
        CHECK(!sessionOK&&faultFired&&markers==0&&marker==-1&&view.state==GSC_SESSION_FAILED&&view.error[0]&&view.active_threads==0);
        CHECK(cod1Actors[0].nativeData.actor.cell0234==finalMask);
        if(fault<=3){CHECK(queries==1&&gameAccepted==(fault==2?1:0)&&gameAllowed==(fault==2?1:2)&&gameMask==finalMask);}
        else CHECK(queries==0&&gameAccepted==-1);
        CHECK(nestedRefusals==(fault==3?1u:0u));
    }else{
        CHECK(sessionOK&&view.state==GSC_SESSION_COMPLETED&&!view.error[0]&&view.active_threads==0&&view.has_runtime&&view.has_program);
        CHECK(marker==wantedMarker&&markers==1&&queries==wantedQueries&&cod1Actors[0].nativeData.actor.cell0234==finalMask&&validations&&certificates);
        stage="snapshot";
    }
    ok=1;
done:
    printf("STANCE_SESSION_CASE {\"case\":%u,\"ok\":%s,\"stack\":%s,\"scenario\":\"%s\",\"stage\":\"%s\",\"fault\":%u,\"session_ok\":%s,\"session_id\":%" PRIu64 ",\"public_program\":%" PRIu64 ",\"query_now\":%d,\"queries\":%u,\"markers\":%u,\"marker\":%d,\"final_mask\":%u,\"game_accepted\":%d,\"game_allowed\":%d,\"game_mask\":%u,\"fault_fired\":%u,\"nested_refusals\":%u,\"validations\":%u,\"certificates\":%u,\"program\":%" PRIu64 ",\"runtime\":%" PRIu64 ",\"catalog\":%" PRIu64 ",\"task\":%" PRIu64 ",\"call\":%" PRIu64 "}\n",cases,ok?"true":"false",stack?"true":"false",scenario,stage,fault,sessionOK?"true":"false",id,expectedProgram,lastNow,queries,markers,marker,cod1Actors[0].nativeData.actor.cell0234,gameAccepted,gameAllowed,gameMask,faultFired,nestedRefusals,validations,certificates,lastProgram,lastRuntime,lastCatalog,lastTask,lastCall);
    if(!ok)fprintf(stderr,"Session bootstrap stage=%s: %s\n",stage,error);
    for(i=0;i<3;++i)free(raw[i]);if(s){char cleanup[384]={0};CHECK(gsc_session_destroy(s,cleanup,sizeof(cleanup)));}activeSession=NULL;activeID=0;CHECK(!r243StanceGameActive);
    ++cases;return ok;
#undef STEP
}
int main(int argc,char**argv){int stack;(void)argv;if(argc!=1)return 2;for(stack=0;stack<2;++stack){
    CHECK(Run("main(){a=getent(\"stance_actor\",\"targetname\");if(a isstanceallowed(\"stand\")){a setorigin((1,0,0));}else{a setorigin((2,0,0));}}",1,1,1,1,stack,0,"read_true"));
    CHECK(Run("main(){a=getent(\"stance_actor\",\"targetname\");if(a isstanceallowed(\"stand\")){a setorigin((1,0,0));}else{a setorigin((2,0,0));}}",2,2,1,2,stack,0,"read_false"));
    CHECK(Run("main(){a=getent(\"stance_actor\",\"targetname\");a allowedstances(\"stand\",\"prone\");if(a isstanceallowed(\"prone\")){a setorigin((5,0,0));}}",1,5,2,5,stack,0,"setter"));}
    for(stack=0;stack<2;++stack){unsigned fault;static const char*names[]={"wait_read","resource_active","resource_after_commit","session_reentry","slot_reuse","resource_between","backward_time","actor_retired"};
        const char*wait="main(){a=getent(\"stance_actor\",\"targetname\");wait 0.05;if(a isstanceallowed(\"stand\")){a setorigin((1,0,0));}}";
        const char*setter="main(){a=getent(\"stance_actor\",\"targetname\");a allowedstances(\"stand\",\"prone\");a setorigin((5,0,0));}";
        CHECK(Run(wait,1,1,1,1,stack,0,names[0]));
        for(fault=1;fault<=7;++fault)CHECK(Run(fault<=3?setter:wait,1,-1,0,fault==2?5:1,stack,fault,names[fault]));
    }
    printf("STANCE_SESSION_RESULT {\"schema\":1,\"configuration\":\"%s\",\"build_id\":\"%s\",\"cases\":%u,\"normal_session\":true,\"stack_vm\":true,\"legacy_vm\":true,\"game_provider\":true}\n",STANCE_SESSION_CONFIGURATION,STANCE_SESSION_BUILD_ID,cases);puts("PASS actor stance Session");return 0;}
