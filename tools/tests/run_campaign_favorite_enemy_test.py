"""Check native reference assignment through the VM, Session and GAME owner tables."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_health_model_test import source, function
from run_campaign_vehicle_event_test import ROOT, stage
from run_campaign_vm_local_read_test import CHECK as VM_FIXTURE

# Use the actual VM and Session translation units. GAME uses small owner
# tables and the production Actor/Sentient lookups, field handlers and tail.
GAME = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.h"
#define Q_stricmp _stricmp
enum { COD1_ACTOR_LEASE_PLAYER=1, COD1_ACTOR_LEASE_ACTOR=2, COD1_ACTOR_NO_INDEX=999,
       COD1_ACTOR_CAPACITY=2, COD1_SENTIENT_CAPACITY=3, MAX_GENTITIES=8, MAX_CLIENTS=1 };
typedef struct {
    GscEntityRef entity;
    uint64_t serial;
    unsigned actorIndex,sentientIndex,kind;
} cod1ActorLease_t;
typedef struct {
    GscEntityRef owner,enemy;
    uint64_t serial;
    unsigned actorIndex,kind;
    int activation,enemyKnown,nativeAttackers3c,nativeEnemyDeadline38;
    struct {unsigned team;} defaults;
} cod1SentientRecord_t;
typedef struct {GscEntityRef owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {GscEntityRef source;int since,friendly;} Cod1ActorSuppressionPlane;
typedef struct {int invalid;} TestController;
typedef int Cod1ObservationHistory;
static Cod1ObservationHistory cod1History[COD1_ACTOR_CAPACITY][COD1_SENTIENT_CAPACITY];
typedef struct {
    GscEntityRef owner,favoriteEnemy10f8,grenade1164;
    uint64_t serial;
    unsigned sentientIndex;
    int activation,alive,nativeDataInitialized,initialized,modelBusy,modelMethodBusy;
    struct {int busy,linked;} motion,spatial,dobj;
    struct {int command_count;} critical;
    Cod1ObservationTarget avoidance77c,avoidance778,observationTargets[COD1_SENTIENT_CAPACITY],damageAttacker;
    Cod1ActorSuppressionPlane suppressionPlanes[1];
    struct {struct {uint64_t serial;GscEntityRef entity;} contact;} mapPath;
    struct {struct {int word[1];} row[COD1_SENTIENT_CAPACITY];} observations;
    struct {int active;GscEntityRef enemy;} combat;
    TestController scriptedController;
} cod1ActorRecord_t;
static void ActorMapReleaseYield(cod1ActorRecord_t *a,int t){assert(0);}
static void ActorHistoryRecord(unsigned a,unsigned b,uint64_t serial){assert(0);}
static int ActorThreatTimer(TestController *c){assert(0);return 0;}
typedef int gentity_t,gclient_t;
static gentity_t g_entities[MAX_GENTITIES];
static gclient_t g_clients[MAX_CLIENTS];
static struct {int spawning,restarted,time;} level;
static int cod1EntityReady=1,connected=1;
static uint64_t cod1ActorEngineSceneBusyEpoch;
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static unsigned cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static int G_Cod1EntityStorageProtected(const void *p,size_t n){(void)p;(void)n;return 0;}
static int G_Cod1EntitySameAllocation(const GscEntityRef *q){
    return q && q->epoch==51 && q->generation==1 && q->slot<MAX_GENTITIES;
}
static int EntityValidate(void *u,const GscEntityRef *q){(void)u;return G_Cod1EntitySameAllocation(q);}
static void EntityError(char *p,size_t n,const char *s){if(p && n)snprintf(p,n,"%s",s);}
static int ActorMapAvailable(void){return cod1EntityReady;}
static int ActorDeathLifetime(const cod1ActorRecord_t *a){return !a->alive;}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef *q,uint64_t serial){
    return connected && !q->slot && serial==11;
}
@LOOKUPS@
#define ActorScriptInt32Cell(...) NULL
#define ActorScriptShort16Cell(...) NULL
#define ActorScriptByteCell(...) NULL
@FIELDS@
@FAVORITE@
static const GscEntityRef self={51,5,1},player={51,0,1},other={51,7,1},none={0};
static void init(unsigned i,GscEntityRef q){
    cod1SentientRecord_t *s=cod1Sentients+i;
    s->owner=q;s->serial=i?12+i:11;cod1SentientByEntity[q.slot]=i+1;s->enemyKnown=1;
    s->actorIndex=i?i-1:COD1_ACTOR_NO_INDEX;
    s->kind=i?COD1_ACTOR_LEASE_ACTOR:COD1_ACTOR_LEASE_PLAYER;
    if(i){
        cod1ActorRecord_t *a=cod1Actors+i-1;
        a->owner=q;a->serial=s->serial;a->sentientIndex=i;
        cod1ActorByEntity[q.slot]=i;a->alive=a->nativeDataInitialized=1;
    }
}
static int scalar(void *u,const GscEntityRef *r,const char *n,GscStringCastValue *v,char *e,size_t c){
    assert(!"reference routed to scalar reader");return 0;
}
static int assign(void *u,const GscEntityRef *r,const char *n,const GscStringCastValue *v,char *e,size_t c){
    assert(!"reference routed to scalar writer");return 0;
}
GscEntityFieldHost nativeProvider(void){
    GscEntityFieldHost fields={NULL,ActorScriptClassify,scalar,assign,
        ActorRuntimeReadReference,ActorRuntimeWriteReference};
    memset(cod1Actors,0,sizeof(cod1Actors));
    memset(cod1Sentients,0,sizeof(cod1Sentients));
    init(0,player);init(1,self);init(2,other);
    cod1Sentients[1].enemy=other;
    return fields;
}
void releasePlayer(void){
    ActorThreatRelease(cod1Sentients,cod1Sentients+1,1,0,1);
}
void checkGame(void){
    cod1ActorLease_t lease;
    cod1ActorRecord_t stage;
    GscEntityRef stale=other,out={0};
    char error[128]={0};
    const char *name="favoriteenemy";
    cod1ActorRecord_t *a=cod1Actors;
    cod1SentientRecord_t old[COD1_SENTIENT_CAPACITY];
    nativeProvider();memcpy(old,cod1Sentients,sizeof(old));
    assert(ActorGoalLease(&self,&lease));
    assert(ActorFavoriteTail(&lease,a,0));
#define WRITE(q,t) ActorRuntimeWriteReference(NULL,(q),name,(t),error,sizeof(error))
#define READ(outp) ActorRuntimeReadReference(NULL,&self,name,(outp),error,sizeof(error))
    assert(!WRITE(&player,&other) && !WRITE(&self,&none));
    connected=0;assert(!WRITE(&self,&player));connected=1;
    assert(!ActorRuntimeWriteReference(NULL,&self,"enemy",&player,error,sizeof(error)));
    assert(!ActorRuntimeWriteReference(NULL,&self,"grenade",&player,error,sizeof(error)));
    assert(!WRITE(&self,&cod1Sentients[0].owner) && !READ(&a->owner));
    assert(!ActorRuntimeWriteReference(NULL,&self,name,&player,(char*)a,sizeof(*a)));
    assert(!ActorRuntimeWriteReference(NULL,&self,name,&player,(char*)&player,sizeof(player)));
    stale.epoch++;assert(!WRITE(&self,&stale));stale=other;
    stale.generation++;assert(!WRITE(&self,&stale));stale=other;
    stale.slot=6;assert(!WRITE(&self,&stale));
    assert(WRITE(&self,&player));
    assert(READ(&out) && ActorRefEqual(&out,&player));
    stage=*a;
    assert(ActorFavoriteTail(&lease,&stage,1) && !ActorFavoriteTail(&lease,&stage,0));
    stage.favoriteEnemy10f8=other;assert(!ActorFavoriteTail(&lease,&stage,1));
    stage.favoriteEnemy10f8=none;assert(!ActorFavoriteTail(&lease,&stage,1));
    stage=*a;
    connected=0;
    assert(!READ(&out) && !WRITE(&self,&other) && !ActorFavoriteTail(&lease,&stage,1));
    connected=1;
#define REJECT(x,bad) do { unsigned char save[sizeof(x)]; memcpy(save,&(x),sizeof(x)); \
        (x)=(bad); assert(!WRITE(&self,&other)); memcpy(&(x),save,sizeof(x)); \
        assert(!memcmp(a,&stage,sizeof(stage))); } while(0)
    REJECT(cod1EntityReady,0);REJECT(level.spawning,1);REJECT(level.restarted,1);
    REJECT(cod1ActorEngineSceneBusyEpoch,51);
    REJECT(a->activation,-1);REJECT(a->nativeDataInitialized,0);REJECT(a->initialized,1);
    REJECT(a->modelBusy,1);REJECT(a->modelMethodBusy,1);REJECT(a->motion.busy,1);
    REJECT(a->spatial.busy,1);REJECT(a->dobj.busy,1);REJECT(a->alive,0);
    a->alive=0;a->spatial.linked=1;
    assert(!WRITE(&self,&other));
    a->critical.command_count=1;
    assert(!WRITE(&self,&stale));
    a->motion.busy=1;assert(!WRITE(&self,&other));a->motion.busy=0;
    assert(WRITE(&self,&other)&&READ(&out)&&ActorRefEqual(&out,&other));
    a->critical.command_count=0;assert(!WRITE(&self,&player));
    *a=stage;
    REJECT(a->serial,0);REJECT(cod1Sentients[1].serial,333);
    REJECT(cod1ActorByEntity[5],0);REJECT(cod1SentientByEntity[5],0);
    REJECT(cod1SentientByEntity[0],0);REJECT(cod1Sentients[0].serial,31);
    REJECT(cod1ActorByEntity[7],0);REJECT(cod1SentientByEntity[7],0);
    REJECT(cod1Sentients[2].serial,99);REJECT(cod1Sentients[2].owner.generation,2);
    REJECT(cod1Sentients[2].kind,42);REJECT(cod1Actors[1].activation,-1);
    assert(WRITE(&self,&other) && READ(&out) && ActorRefEqual(&out,&other));
    assert(!memcmp(old,cod1Sentients,sizeof(old)));
    stage.favoriteEnemy10f8=other;
    assert(!memcmp(a,&stage,sizeof(stage)));
    assert(WRITE(&self,&player));
    old[0].owner.generation++;
    ActorThreatRelease(old,cod1Sentients+1,1,0,1);
    assert(READ(&out) && ActorRefEqual(&out,&player));
    old[1].serial++;
    ActorThreatRelease(cod1Sentients,old+1,1,0,1);
    assert(READ(&out) && ActorRefEqual(&out,&player));
    releasePlayer();
    assert(READ(&out) && ActorRefEqual(&out,&none) && ActorRefEqual(&cod1Sentients[1].enemy,&other));
    puts("PASS favoriteenemy GAME owner, independent enemy, slot zero, retirement, reuse, busy and map tail");
}
"""
SESSION = r"""
#include <assert.h>
#include "gsc_session.c"

static GscSession trial;
static GscEntityFieldHost provider;
extern GscEntityFieldHost nativeProvider(void);
extern void cancelTask(void),invalidatePeer(void),reenterField(void);
int writes,fault;
static int cert(uint64_t receipt){
    if(fault==13)return 0;
    return receipt==51;
}
static int observed(void *user,const GscEntityRef *q,const char *name,const GscEntityRef *t,
    char *error,size_t size){
    ++writes;
    if(fault){
        switch(fault){
        case 1:return 0;
        case 2:((GscEntityRef *)q)->generation++;break;
        case 3:((GscEntityRef *)t)->generation++;break;
        case 4:((char*)name)[0]='!';break;
        case 5:trial.view.logical_ms++;break;
        case 6:trial.view.session_id++;break;
        case 7:trial.actor_bootstrap.fields.user=&trial;break;
        case 8:trial.actor_bootstrap.map_certificate.receipt++;break;
        case 9:trial.actor_bootstrap.map_certificate.current=NULL;break;
        case 10:trial.actor_bootstrap.fields.write_reference=NULL;break;
        case 11:trial.abort_requested=1;break;
        case 12:trial.busy=0;break;
        case 14:trial.grenade_item_fields.user=&trial;break;
        case 15:cancelTask();break;
        case 16:invalidatePeer();break;
        case 17:reenterField();break;
        case 18:return 2;
        case 19:trial.view.state=GSC_SESSION_EMPTY;break;
        default:assert(0);
        }
        return 1;
    }
    return provider.write_reference(user,q,name,t,error,size);
}
GscEntityFieldHost sessionProvider(GscRuntime *r,int mode,int noReader,int noWriter){
    GscSession *s=&trial;
    /* Only the slots touched by the test and providers are reused. */
    provider=nativeProvider();
    writes=fault=0;
    s->runtime=r;s->busy=1;s->abort_requested=0;s->view.error[0]=0;
    s->view.state=GSC_SESSION_RUNNING;s->view.logical_ms=27350;s->view.session_id=23;
    s->actor_bootstrap_enabled=s->actor_program_enabled=s->map_actor_program_enabled=1;
    s->actor_bootstrap.fields=provider;
    s->actor_bootstrap.fields.write_reference=noWriter?NULL:observed;
    if(noReader)s->actor_bootstrap.fields.read_reference=NULL;
    s->actor_bootstrap.map_certificate.current=cert;
    s->actor_bootstrap.map_certificate.receipt=51;
    s->grenade_item_fields=provider;
    s->root_map=s->animation_namespace_map=s->actor_bootstrap.map_certificate;
    s->root_map_enabled=s->composed_map_items_enabled=s->grenade_items_enabled=mode==1;
    s->animation_namespace_enabled=s->declaration_items_enabled=s->declaration_namespace_enabled=mode==2;
    /* This branch tests catalog presence. No animation query occurs. */
    s->map_animation_names.count=1;
    s->animation_namespace_catalogs[0]=(GscAnimationCatalog *)(void *)s;
    @SELECT@
    if(mode==1 || mode==2){
        GscEntityRef q={51,5,1},t={51,0,1};char error[80]={0};
        if(fields.write_reference)assert(!fields.write_reference(s,&q,"CoUnT",&t,error,sizeof(error))&&!writes);
    }
    return fields;
}
"""

VM = r"""
extern GscEntityFieldHost sessionProvider(GscRuntime *,int,int,int);
extern int fault,writes;
extern void checkGame(void),releasePlayer(void);
static Value receiver,target;
static const char name[]="FavoriteEnemy";
void cancelTask(void){live=0;}
void invalidatePeer(void){stale_peer=1;}
void reenterField(void){assert(!state_field_write(&runtime,&receiver,name,&target,51));}
static void prepare(int native,int mode,int noReader,int noWriter){
    GscRuntime *r=&runtime;
    GscEntityFieldHost h;
    Task *t;
    r->error[0]=0;stale_peer=0;
    t=bind_task(native);
    receiver=t->initial_self;
    target=receiver;target.entity.slot=0;
    r->entity_fields_enabled=r->started=r->advancing=0;
    r->scalar_switch_enabled=r->names_enabled=1;
    h=sessionProvider(r,mode,noReader,noWriter);
    assert(gsc_runtime_select_entity_fields(r,&h));
    r->started=r->advancing=1;
    memset(&h,0,sizeof(h));
}
static int writeTarget(const char *field){
    int ok=state_field_write(&runtime,&receiver,field,&target,51);
    assert(!runtime.entity_field_busy && !runtime.entity_certificate_busy);
    assert(!runtime.state_field_scan_end_plus1 && !fields[0].used);
    return ok;
}
static void readTarget(const char *field,int slot){
    Value v={0};
    int ok=state_field_read(&runtime,&receiver,field,52,&v);
    if(!ok)fprintf(stderr,"read %s: %s\n",field,runtime.error);
    assert(ok && !runtime.error[0] && !runtime.entity_field_busy);
    if(slot<0)assert(v.kind==V_UNDEFINED);
    else assert(v.kind==V_ENTITY && v.entity.epoch==51 && v.entity.generation==1 &&
                v.entity.slot==(unsigned)slot);
}
static unsigned checks;
static void reject(const char *field,int expected){
    int ok=writeTarget(field);
    if(ok || !runtime.error[0] || writes!=expected)
        fprintf(stderr,"%s fault=%d kind=%d ok=%d writes=%d expected=%d: %s\n",
                field,fault,target.kind,ok,writes,expected,runtime.error);
    assert(!ok && runtime.error[0] && writes==expected);
    ++checks;
}
/* The task runs on slot 5. Slot 7 is a distinct actor, so retirement
 * of that receiver must not be mistaken for cancellation of self. */
static int point,action,hits,oldOwner;
static GscEntityRef *pendingRead;
static GscEntityFieldHost savedHost;
static int observing(void *u,const GscEntityRef *q,const char *n,GscEntityRef *out,
    char *e,size_t size){
    pendingRead=out;
    return savedHost.read_reference(u,q,n,out,e,size);
}
static int switching(void *u,const GscEntityRef *q){
    int slot=(int)q->slot;
    if(!hits && ((point<2 && !slot && writes==point) ||
        (point==2 && slot==7 && writes==1) || (point==3 && !slot && pendingRead))){
        hits++;
        switch(action){
        case 0:receiver.entity.slot=5;break;
        case 1:target.entity.slot=5;break;
        case 2:receiver.entity.generation++;break;
        case 3:target.entity.generation++;break;
        case 4:oldOwner=1;break;
        case 5:runtime.entities.validate=validate;break;
        case 6:runtime.executing_task->serial++;break;
        case 7:target.kind=V_ARRAY;break;
        case 8:receiver.kind=V_LEVEL;break;
        case 9:cancelTask();break;
        case 10:assert(pendingRead);pendingRead->slot=5;break;
        default:assert(0);
        }
    }
    return validate(u,q) && !(slot==7 && oldOwner);
}
static void switchProbe(int native,int mode){
    for(point=0;point<3;point++)for(action=0;action<10;action++){
        prepare(native,mode,0,0);
        hits=oldOwner=0;
        receiver.entity.slot=7;
        runtime.entities.validate=runtime.readonly_entity_validate=switching;
        if(action==9){
            int ok=writeTarget(name);
            if(!ok || runtime.executing_task->status!=TASK_DEAD || runtime.error[0] || writes!=(point!=0))
                fprintf(stderr,"cancellation mode=%d native=%d point=%d ok=%d dead=%d writes=%d error=%s\n",
                        mode,native,point,ok,runtime.executing_task->status==TASK_DEAD,writes,runtime.error);
            assert(ok && runtime.executing_task->status==TASK_DEAD && !runtime.error[0] && writes==(point!=0));
        }else reject(name,point!=0);
        assert(hits==1);
    }
    for(int k=0;k<2;k++){
        Value result={0};
        prepare(native,mode,0,0);
        receiver.entity.slot=7;
        assert(writeTarget(name) && writes==1);
        hits=oldOwner=0;point=3;action=k?10:0;
        savedHost=runtime.entity_fields;
        runtime.entity_fields.read_reference=observing;
        runtime.entities.validate=runtime.readonly_entity_validate=switching;
        assert(!state_field_read(&runtime,&receiver,name,52,&result) && runtime.error[0] &&
               !runtime.entity_field_busy && hits==1 && result.kind==V_UNDEFINED);
        pendingRead=NULL;
    }
}
static void trial(int native,int mode){
    int i;
#define RESET prepare(native,mode,0,0)
    RESET;
    readTarget(name,-1);readTarget("enemy",7);readTarget("grenade",-1);
    assert(writeTarget(name) && writes==1);
    readTarget(name,0);readTarget("enemy",7);
    releasePlayer();readTarget(name,-1);readTarget("enemy",7);
    target.entity.slot=7;
    assert(writeTarget(name) && writes==2);
    readTarget(name,7);readTarget("enemy",7);
    RESET;reject("enemy",0);
    RESET;reject("grenade",0);
    prepare(native,mode,0,1);readTarget(name,-1);reject(name,0);
    prepare(native,mode,1,0);reject(name,0);
    RESET;target.entity.epoch++;reject(name,0);
    RESET;target.entity.generation=0;reject(name,0);
    RESET;target.entity.generation++;reject(name,0);
    RESET;target.entity.slot=6;stale_peer=1;reject(name,0);
    RESET;target.entity.slot=6;reject(name,1);
    RESET;receiver.entity.generation=2;reject(name,0);
    RESET;receiver.entity.slot=0;target.entity.slot=7;reject(name,1);
    RESET;target.kind=V_UNDEFINED;reject(name,0);
    RESET;target.kind=V_NUMBER;reject(name,0);
    RESET;target.kind=V_STRING;reject(name,0);
    RESET;target.kind=V_LEVEL;reject(name,0);
    RESET;runtime.arrays_enabled=1;target.kind=V_ARRAY;reject(name,0);runtime.arrays_enabled=0;
    for(i=1;i<=19;i++){
        if(i==14&&!mode)continue;
        RESET;fault=i;
        if(i==15){
            assert(writeTarget(name) && writes==1 && !runtime.error[0] &&
                   runtime.executing_task->status==TASK_DEAD);
        }else{
            if(i==16)target.entity.slot=6;
            reject(name,i!=13);
        }
        assert(receiver.entity.generation==1 && target.entity.generation==1 && !strcmp(name,"FavoriteEnemy"));
    }
}
int main(void){
    int mode;
    checkGame();
    for(mode=0;mode<3;mode++){
        trial(0,mode);trial(1,mode);
        switchProbe(0,mode);switchProbe(1,mode);
    }
    printf("PASS VM and Session reference assignment through all three providers, refusals=%u\n",checks);
    return 0;
}
"""


def native_source():
    reg = source("gsc_host/g_cod1_actor_registry.inc")
    goal = source("gsc_host/g_cod1_actor_goal.inc")
    fields = source("gsc_host/g_cod1_actor_script_fields.inc")
    grenade = source("gsc_host/g_cod1_actor_grenade.inc")
    refs = source("gsc_host/g_cod1_actor_enemy_reference.inc")
    favorite = source("gsc_host/g_cod1_actor_favorite.inc")
    records = [function(reg, "static int ActorRefEqual("),
               function(reg, "static inline int ActorOverlap("),
               function(reg, "static int ActorArguments("),
               function(reg, "static void ActorThreatRelease("),
               function(reg, "static int ActorLeaseRecordsValid("),
               function(reg, "static int ActorLeaseValid( const cod1ActorLease_t *lease ) {"),
               function(reg, "static int SentientLeaseForEntity(const GscEntityRef*ref,cod1ActorLease_t*lease){"),
               function(goal, "static int ActorClockLease("),
               function(goal, "static int ActorGoalLease(")]
    access = [function(fields, "static int ActorScriptClassify("),
              function(fields, "static int ActorRetainedFieldOwner("),
              function(fields, "static cod1SentientRecord_t *ScriptSentientOwner("),
              function(fields, "static int ScriptSentientProtected("),
              function(grenade, "static int ActorGrenadeSentient("),
              refs, function(grenade, "static int ActorScriptReadReference(")]
    return (GAME.replace("@LOOKUPS@", "\n".join(records))
            .replace("@FIELDS@", "\n".join(access))
            .replace('../cod1_gsc/gsc_entity_native_fields.inc', 'gsc_entity_native_fields.inc')
            .replace("@FAVORITE@", favorite))


def session_source():
    text = source("cod1_gsc/gsc_session.c")
    begin = text.index("GscEntityFieldHost fields={s,session_actor_classify,")
    end = text.index("GscEntityMethodHost methods=", begin)
    return SESSION.replace("@SELECT@", text[begin:end])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        fixture = VM_FIXTURE[:VM_FIXTURE.index("enum { EMPTY_RETURN,")]
        (path / "reference.c").write_text(fixture+VM, encoding="utf-8")
        (path / "session.c").write_text(session_source(), encoding="utf-8")
        (path / "game.c").write_text(native_source(), encoding="utf-8")
        (path / "gsc_entity_native_fields.inc").write_text(
            source("cod1_gsc/gsc_entity_native_fields.inc"), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "reference.c", "session.c", "game.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "reference.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
