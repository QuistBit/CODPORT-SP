"""Verify the exact Actor DropWeapon reader and untrusted provider fallback.

Exercise the actual VM and Session calls, GAME ownership checks, nested
DropFence, full Actor/queue traversal and cancellation. The world, model
records and CAR projection are small controlled inputs. A same-revision
definition change must still invalidate the next registered scope.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_query_program_test as query
from run_actor_eye_query_test import function
from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage


RUNTIME = r"""
    int actor_drop_enabled,entity_inheritance_busy;
    GscActorDropHost actor_drop;
"""
SESSION = r"""
    int actor_drop_enabled,map_actor_drop_enabled,map_actor_animations_enabled,turret_animations_enabled;
    void *map_actor_drop_call;
    GscActorDropHost actor_drop;
    GscSessionActorProgramPlan actor_program;
"""
SERVICES = r"""
enum { MAX_PARAMS=16,V_ENTITY=2,V_STRING=4 };
typedef struct {int kind;GscEntityRef entity;char str[64];} Value;
static int actor_animation_float(GscRuntime*rt,const Value*v,int line,int speed,uint32_t*bits){
    (void)v;(void)line;(void)speed;*bits=0;return rt==&r;
}
uint64_t gsc_runtime_instance_identity(const GscRuntime *rt){return rt->array_token;}
static int session_animation_namespace_private(const GscSession *ss,const void*p,size_t n){
    return ss!=&s||(n&&!p);
}
static int plan_reads;
static int original_plan(void*u,uint64_t epoch,uint64_t receipt){
    plan_reads++;return !u&&epoch==7&&receipt==12;
}
/* A separately observable provider cannot be folded into original_plan by /OPT:ICF. */
static volatile unsigned other_plan_reads;
static int other_plan(void*u,uint64_t epoch,uint64_t receipt){
    other_plan_reads++;return original_plan(u,epoch,receipt);
}
int G_Cod1NativeProgramReader(int(*provider)(void*,uint64_t,uint64_t),void*ctx){
    return provider==original_plan&&!ctx;
}
#include "cod1_exact_bytes_r242.h"
"""
GAME = r"""
enum {MAX_CLIENTS=2,ET_ITEM=2,IT_WEAPON=1,FL_DROPPED_ITEM=8};
static struct {int time,num_entities,restarted;} level;
typedef struct {int giType;} Item;
/* Reproduce the measured Win32 image lengths, including the spans after the
 * last full vector. The actual field layout is private to the GAME host. */
typedef struct {
    int inuse;struct {int eType;} s;Item*item;int cod1DroppedAmmo,flags;unsigned identity;
    unsigned char tail[2000-5*sizeof(int)-sizeof(Item*)];
} gentity_t;
_Static_assert(sizeof(gentity_t)==2000,"drop body width");
static gentity_t g_entities[MAX_GENTITIES];
#ifndef MAX_ITEMS
#define MAX_ITEMS 4
#endif
static Item bg_itemlist[MAX_ITEMS]={{IT_WEAPON}},external_item,car_item;
static int bg_numItems,rebuild_car;
static int gscTestStopRequested,gscTestCompleted;
static uint64_t gscTestMapEpoch=7,cod1EntityEpoch=7;
static struct {int dropSelected;} gscTestTurret;
typedef struct {GscEntityRef entity;unsigned actorIndex;uint64_t serial;} cod1ActorLease_t;
/* Match the live campaign x86 record, including the spawn completion owner. */
typedef struct {unsigned char image[14600];} cod1ActorRecord_t;
typedef struct {unsigned hash;} cwDef_t;
static cwDef_t weapon;
typedef struct {GscEntityRef ref;} Row;
static Row cod1Exchanges[MAX_GENTITIES];
static struct {int active;GscEntityRef item;} cod1DropPickup;
/* This independent D3 control deliberately remains an unpaired reader.
 * The registration integration test covers actual publication lifetimes. */
#ifndef CW_MAX_DEFS
#define CW_MAX_DEFS 63
#endif
typedef struct {int revision,registryRevision,weaponCount;unsigned char bytes[16];} Registry;
typedef struct {int cwIndex;} DropSample;
typedef struct {const Registry *table;uint64_t epoch,key,serial;int selected,typed;} cod1DropPublication_t;
#ifndef COD1_VERIFY_DROP_READ
#define COD1_VERIFY_DROP_READ 0
#endif
static int registry_version=8,registration_active;
static int G_Cod1DropRegistrationReadsActive(void){return registration_active;}
static int CW_RegistryRevision(void){return registry_version;}
static int CW_Count(void){return 48;}
static Registry registry, cod1DropTable;
static cod1ActorRecord_t cod1Actors[1];
static int car_reads,actor_reads,queue_reads,map_reads,armed;
static unsigned world_calls,accepted;
static struct {
    int(*current)(void*);void*user;uint64_t epoch,key,serial;
    Row rows[MAX_GENTITIES];GscEntityRef queue[32];
} cod1Drops;
static struct {
    int(*current)(void*);void*user;int busy,cancelled,time,count,registered,hasItem;
    union {int checking; Item flag_item;};
    uint64_t epoch,key,serial;gentity_t before;GscEntityRef ref;
    const DropSample *source;DropSample request;cod1DropPublication_t owner;
    const cod1DropPublication_t *publication;
} cod1DropCall;
static int DropMap(void){return cod1Drops.epoch==7;}
static int DropQueuePinned(void){return 1;}
static int CAR_Current(const Registry*image){
    car_reads++;if(rebuild_car)car_item.giType=IT_WEAPON;
    return !memcmp(image,&registry,sizeof(registry));}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*q){
    unsigned i=(unsigned)(e-g_entities);queue_reads++;
    *q=(GscEntityRef){7,i,cod1EntityGeneration[i]};return G_Cod1EntitySameAllocation(q);
}
static int LiveItemRefEqual(const GscEntityRef*a,const GscEntityRef*b){return state_ref_equal(a,b);}
static int DropBody(const Row*row){return row->ref.slot==5&&G_Cod1EntitySameAllocation(&row->ref);}
/* This fixture controls the moving-row verdict. The real family lookup
 * and live moving rows are exercised in the Actor pickup fixture. */
typedef struct {unsigned seen[1];} C1DropRoots;
static int DropBodyRead(const Row*row,C1DropRoots*roots){
 assert(roots&&roots->seen[0]==0);return DropBody(row);
}
static int ExchangeBody(const Row*row){return DropBody(row);}
static int DropActorLease(const GscEntityRef*owner,cod1ActorLease_t*lease){
    actor_reads++;memset(lease,0,sizeof(*lease));lease->entity=*owner;lease->serial=4;
    return owner->slot==3&&G_Cod1EntitySameAllocation(owner);
}
static const cwDef_t*CW_Get(int i){return i==1?&weapon:NULL;}
static int ActorGoalBuffers(const void*p,size_t n,void*b,size_t bn,char*e,size_t en){
    (void)b;(void)bn;(void)e;(void)en;return !n||p;
}
static int G_Cod1EntityCollectionReady(uint64_t epoch,int count){
    if(armed)map_reads++;
    return epoch==7&&count==level.num_entities;
}
static int G_Cod1MapDropsReady(uint64_t epoch,int now){return epoch==7&&now==4100;}
static int G_Cod1ActorDropWeaponChecked(const GscEntityRef*,const char*,const char*,float,
    GscEntityRef*,char*,size_t,int(*)(void*),void*);
"""

CASES = r"""
enum {
    NATIVE, UNREGISTERED, EXTERNAL_ITEM, INVALID_RANGE, EXTERNAL_STANDALONE, STANDALONE, BEFORE_LOOKUP, INACTIVE, OLDER_ENGINE, PLACED, OTHER_PLAN, OTHER_FRAME,
    PROFILING, RESERVED, OTHER_NAME, OTHER_OWNER, OTHER_HAND, OTHER_READER,
    OTHER_MAP, OTHER_CALLER, OTHER_MAP_AND_CALLER,
    DAMAGE_RECORD, DAMAGE_BODY, DAMAGE_QUEUE, DAMAGE_REGISTRY, DAMAGE_HASH,
    RESTORE_MAP, RESTORE_CALLER, REENTER, REFUSE_CALLER, REFUSE_MAP, CANCELLED,
    REPLACE_TASK_MAP, REPLACE_ENTITY, REPLACE_TASK_OWNER,
    ALIAS_FLAG, ALIAS_CAR, ALIAS_INNER, ALIAS_INNER_STANDALONE,
    NEXT_REGISTRY, NEXT_BODY, NEXT_QUEUE, NEXT_ACTOR, NEXT_PROGRAM, NEXT_OWNER, LAST
};
static int variant;
static int (*real_callback)(void*);
static int change_task_map(uint64_t receipt){
    task.map_certificate=r.readonly_context.map;registry.bytes[13]++;
    return Cod1ActorBspCohortCurrent(receipt);
}
static int change_entity(void *arg,const GscEntityRef *q){
    s.entities.validate=EntityValidate;registry.bytes[14]++;
    return EntityValidate(arg,q);
}
static int change_actor(const GscEntityRef *owner,uint64_t serial){
    task.certificate.current=ActorInheritedCertificate;cod1Actors[0].image[83]++;
    return ActorInheritedCertificate(owner,serial);
}
static int map_observer(void *ctx){
    int ok=GscMapDropCurrent(ctx);
    if(variant==REFUSE_MAP)return 0;
    if(variant==RESTORE_MAP){
        cod1Drops.current=cod1ActorDrop.current=cod1DropCall.current=GscMapDropCurrent;
        cod1Actors[0].image[sizeof(cod1Actors[0].image)-1]^=1;
    }
    return ok;
}
static void introduce_unregistered_item(void){
    g_entities[6]=g_entities[5];cod1EntityGeneration[6]=1;
}
static int caller_observer(void *ctx){
    int ok=real_callback(ctx);
    assert(ok==1);
    switch(variant){
    case DAMAGE_RECORD:cod1Actors[0].image[0]++;break;
    case DAMAGE_BODY:g_entities[3].identity++;break;
    case DAMAGE_QUEUE:introduce_unregistered_item();break;
    case DAMAGE_REGISTRY:registry.bytes[0]++;break;
    case DAMAGE_HASH:weapon.hash++;break;
    case RESTORE_CALLER:
        cod1ActorDrop.callerCurrent=real_callback;
        registry.bytes[sizeof(registry.bytes)-1]++;break;
    case REENTER:assert(!DropFence(NULL));break;
    case REFUSE_CALLER:return 0;
    case CANCELLED:cod1ActorDrop.cancelled=1;break;
    }
    return ok;
}
/* Borrowing needs a complete scan even on a previously verified Actor.
 * Every case starts in the same live Session and uses the real VM reader. */
static void check_reads(void){
    int before=queue_reads,previous=variant;
    assert(variant==NATIVE);
    DropActorReadBegin();
    assert(!cod1ActorDrop.read.allow && !cod1ActorDrop.read.approved);
    assert(DropActorFence(NULL)&&!cod1ActorDrop.read.approved&&queue_reads==before+1);
    registration_active=1;
    DropActorReadBegin();
    assert(cod1ActorDrop.read.allow && !cod1ActorDrop.read.approved);
    before=queue_reads;
    assert(DropActorFence(NULL)&&cod1ActorDrop.read.approved&&queue_reads==before+1);
    assert(DropActorFence(NULL)&&cod1ActorDrop.read.approved);
    assert(queue_reads==before+1+COD1_VERIFY_DROP_READ);
    assert(DropFence(NULL)&&cod1ActorDrop.read.approved);
    assert(queue_reads==before+1+2*COD1_VERIFY_DROP_READ);
    before=queue_reads;registration_active=0;
    assert(DropActorFence(NULL)&&queue_reads==before+1&&!cod1ActorDrop.read.approved);
    registration_active=1;
    for(int k=0;k<3;++k){
        DropActorReadBegin();assert(DropActorFence(NULL)&&cod1ActorDrop.read.approved);
        before=queue_reads;
        if(!k)++registry_version;
        else if(k==1)--bg_numItems;
        else --level.num_entities;
        assert(DropActorFence(NULL)&&queue_reads==before+1&&!cod1ActorDrop.read.approved);
        if(!k)--registry_version;
        else if(k==1)++bg_numItems;
        else ++level.num_entities;
    }
    DropActorReadBegin();assert(DropActorFence(NULL)&&cod1ActorDrop.read.approved);
    DropActorReadEnd();before=queue_reads;
    assert(DropActorFence(NULL)&&queue_reads==before+1&&!cod1ActorDrop.read.approved);
    DropActorReadBegin();assert(DropActorFence(NULL)&&cod1ActorDrop.read.approved);
    cod1ActorDrop.callerCurrent=caller_observer;
    before=queue_reads;
    assert(DropActorFence(NULL)&&!cod1ActorDrop.read.approved&&queue_reads>before);
    cod1ActorDrop.callerCurrent=real_callback;
    DropActorReadBegin();assert(DropActorFence(NULL)&&cod1ActorDrop.read.approved);
    cod1ActorDrop.callerCurrent=caller_observer;variant=DAMAGE_QUEUE;
    assert(!DropActorFence(NULL)&&!cod1ActorDrop.read.approved);
    assert(!cod1ActorDrop.checking&&!cod1DropCall.checking);
    cod1ActorDrop.callerCurrent=real_callback;variant=previous;
    memset(g_entities+6,0,sizeof(g_entities[6]));
    registration_active=0;
    puts("DropActor canonical queue intervals, revocation and callback mutation verified");
}

/* A changed byte on either side must fail before the queue is read.
 * Vary the bits and use the exact same active lease throughout. */
static void check_images(void){
    unsigned char *p[]={(unsigned char*)&cod1ActorDrop.record,(unsigned char*)cod1Actors,
                        (unsigned char*)&cod1ActorDrop.body,(unsigned char*)&g_entities[3]};
    const size_t n[]={sizeof(cod1ActorDrop.record),sizeof(cod1Actors[0]),
                      sizeof(cod1ActorDrop.body),sizeof(g_entities[3])};
    size_t i,k;unsigned altered=0;
    for(i=0;i<n[0];++i)p[0][i]=p[1][i]=(unsigned char)(i*149+37);
    for(i=sizeof(gentity_t)-sizeof(g_entities[3].tail);i<n[2];++i)
        p[2][i]=p[3][i]=(unsigned char)(i*37+91);
    for(k=0;k<4;k++){
        int previous;
        assert(DropActorScope());previous=queue_reads;
        for(i=0;i<n[k];i++){
            unsigned char mask=(unsigned char)(1u<<(i&7));
            p[k][i]^=mask;
            assert(!DropActorScope());p[k][i]^=mask;altered++;
        }
        assert(previous==queue_reads&&DropActorScope()&&queue_reads==previous+1);
    }
    assert(n[0]==n[1] && n[2]==n[3]);
    assert(altered==2*(sizeof(cod1ActorRecord_t)+sizeof(gentity_t)));
    printf("DropActorScope bytes=%u+%u restored=4 one-byte refusals=%u\n",
           (unsigned)n[0],(unsigned)n[2],altered);
}
static int G_Cod1ActorDropWeaponChecked(const GscEntityRef*owner,const char*name,const char*hand,
    float speed,GscEntityRef*out,char*error,size_t cap,int(*current)(void*),void*ctx){
    int before=resources,programs=plan_reads,ok;DropSample request={57};
    Registry copy;cod1DropPublication_t foreign;
    GscEntityRef local=*owner;
    char aliasName[64],aliasHand[64];
    (void)out;(void)error;(void)cap;(void)speed;
    ++world_calls;
    strcpy(aliasName,name);strcpy(aliasHand,hand);
    memset(&cod1Drops,0,sizeof(cod1Drops));memset(&cod1ActorDrop,0,sizeof(cod1ActorDrop));
    memset(&cod1DropCall,0,sizeof(cod1DropCall));memset(&registry,0,sizeof(registry));
    memset(g_entities,0,sizeof(g_entities));memset(cod1Actors,0,sizeof(cod1Actors));
    g_entities[5].inuse=g_entities[5].cod1DroppedAmmo=1;
    bg_numItems=variant==INVALID_RANGE?MAX_ITEMS+1:MAX_ITEMS;
    g_entities[5].item=bg_itemlist;g_entities[5].s.eType=ET_ITEM;
    rebuild_car=variant==ALIAS_CAR;
    external_item.giType=car_item.giType=0;
    if(variant==EXTERNAL_ITEM||variant==EXTERNAL_STANDALONE||
       variant==ALIAS_INNER||variant==ALIAS_INNER_STANDALONE||
       variant==ALIAS_CAR||variant==ALIAS_FLAG){
        /* An ignored row can become an unregistered weapon between the
         * outer and inner checks only via a noncanonical item pointer. */
        introduce_unregistered_item();
        g_entities[6].item=variant==ALIAS_FLAG?&cod1DropCall.flag_item:
            variant==ALIAS_CAR?&car_item:
            (variant==ALIAS_INNER||variant==ALIAS_INNER_STANDALONE)?
                &cod1ActorDrop.flag_item:&external_item;
    }
    cod1EntityGeneration[5]=12;cod1Drops.rows[5].ref=(GscEntityRef){7,5,12};
    cod1ActorDrop.active=variant!=INACTIVE;cod1ActorDrop.now=cod1DropCall.time=level.time;
    cod1ActorDrop.epoch=cod1Drops.epoch=cod1DropCall.epoch=7;
    cod1ActorDrop.key=cod1Drops.key=cod1DropCall.key=5;
    cod1ActorDrop.current=cod1Drops.current=cod1DropCall.current=
        (variant==OTHER_MAP||variant==OTHER_MAP_AND_CALLER||variant==RESTORE_MAP||variant==REFUSE_MAP)
            ?map_observer:GscMapDropCurrent;
    cod1ActorDrop.user=cod1Drops.user=cod1DropCall.user=&gscMapDrops;
    cod1ActorDrop.callerUser=ctx;real_callback=current;
    cod1ActorDrop.callerCurrent=(variant==OTHER_CALLER||variant==OTHER_MAP_AND_CALLER||
        (variant>=DAMAGE_RECORD&&variant<=CANCELLED&&variant!=RESTORE_MAP&&variant!=REFUSE_MAP))
        ?caller_observer:current;
    cod1ActorDrop.actor=*owner;cod1ActorDrop.borrowed=variant==OTHER_OWNER?&local:owner;
    cod1ActorDrop.lease.entity=*owner;cod1ActorDrop.lease.serial=4;cod1ActorDrop.cwIndex=1;
    cod1ActorDrop.definitionHash=weapon.hash=11;
    cod1ActorDrop.nameSource=variant==OTHER_NAME?aliasName:name;
    cod1ActorDrop.handSource=variant==OTHER_HAND?aliasHand:hand;
    strcpy(cod1ActorDrop.name,name);cod1ActorDrop.nameBytes=strlen(name)+1;
    strcpy(cod1ActorDrop.hand,hand);cod1ActorDrop.handBytes=strlen(hand)+1;
    cod1DropCall.registered=variant!=UNREGISTERED;cod1DropCall.busy=1;cod1DropCall.count=level.num_entities;
    cod1DropCall.source=&request;cod1DropCall.request=request;
    registry.revision=8;cod1DropTable=registry;
    DropOwnRegistry(request.cwIndex+1,0);
    /* Equal bytes in a foreign header or table must not confer ownership. */
    foreign=cod1DropCall.owner;
    cod1DropCall.publication=&foreign;
    assert(!DropRegistryCurrent(0,NULL));
    cod1DropCall.publication=&cod1DropCall.owner;
    copy=cod1DropTable;cod1DropCall.owner.table=&copy;
    assert(!DropRegistryCurrent(0,NULL));
    cod1DropCall.owner.table=&cod1DropTable;
    if(variant==BEFORE_LOOKUP){
        cod1ActorDrop.handSource=NULL;cod1ActorDrop.handBytes=0;cod1ActorDrop.cwIndex=-1;
    }
    if(variant==REPLACE_TASK_MAP)task.map_certificate.current=change_task_map;
    if(variant==REPLACE_ENTITY)s.entities.validate=change_entity;
    if(variant==REPLACE_TASK_OWNER)task.certificate.current=change_actor;
    actor_reads=car_reads=queue_reads=map_reads=0;armed=1;
    int standalone=variant==STANDALONE||variant==BEFORE_LOOKUP||
        variant==EXTERNAL_STANDALONE||variant==ALIAS_INNER_STANDALONE;
    ok=standalone?DropActorFence(NULL):DropFence(NULL);
    if(variant>=NEXT_REGISTRY){
        assert(ok&&registry.revision==8);
        switch(variant){
        case NEXT_REGISTRY:registry.bytes[15]++;break;
        case NEXT_BODY:g_entities[3].identity++;break;
        case NEXT_QUEUE:introduce_unregistered_item();break;
        case NEXT_ACTOR:cod1Actors[0].image[sizeof(cod1Actors[0].image)-1]++;break;
        case NEXT_PROGRAM:live=0;break;
        case NEXT_OWNER:cod1EntityGeneration[3]++;break;
        }
        ok=DropFence(NULL);
        assert(!ok);
    }
    armed=0;
    assert(!cod1ActorDrop.checking&&!cod1DropCall.checking);
    if(variant<DAMAGE_RECORD){
        int direct=COD1_GSC_TEST_WIP&&COD1_GSC_R216_GAMEPLAY_WIP&&
            (variant==NATIVE||variant==UNREGISTERED||variant==STANDALONE||variant==BEFORE_LOOKUP);
        int expected=variant==INACTIVE?0:direct?1:standalone?4:6;
        if(!ok||actor_reads!=expected)
            fprintf(stderr,"drop case %d got=%d actor=%d expected=%d\n",variant,ok,actor_reads,expected);
        assert(ok&&actor_reads==expected&&queue_reads==(variant==BEFORE_LOOKUP?0:expected)&&map_reads==1);
        assert(car_reads==(standalone||variant==UNREGISTERED?0:direct?1:2));
        /* Even a foreign GAME caller can ask the real Session for
         * a fresh synchronous VM read. Its own surrounding guards must
         * remain generic. These are counts within exactly one call. */
        int held=COD1_GSC_TEST_WIP&&!COD1_ACTOR_FRAME_REFERENCE&&
            variant!=OLDER_ENGINE&&variant!=PLACED&&variant!=OTHER_PLAN&&
            variant!=OTHER_FRAME&&variant!=PROFILING&&variant!=RESERVED&&variant!=OTHER_READER;
        assert(plan_reads-programs==(variant==INACTIVE?0:held?1+2*COD1_VERIFY_ACTOR_FRAME:2));
        assert(resources-before==(variant==INACTIVE?0:held?1+4*COD1_VERIFY_ACTOR_FRAME:4));
        if(variant==NATIVE)check_images();
        if(variant==NATIVE&&direct)check_reads();
    }else{
        assert(!ok);
        if(variant==RESTORE_CALLER||variant==DAMAGE_REGISTRY||
           variant==REPLACE_ENTITY||variant==REPLACE_TASK_MAP)assert(car_reads==2);
        if(variant==REPLACE_TASK_MAP)assert(task.map_certificate.current==Cod1ActorBspCohortCurrent);
        if(variant==REPLACE_ENTITY)assert(s.entities.validate==EntityValidate);
        if(variant==REPLACE_TASK_OWNER)assert(task.certificate.current==ActorInheritedCertificate);
        if(variant==REENTER)assert(cod1DropCall.cancelled);
        if(variant==ALIAS_CAR||variant==ALIAS_FLAG){
            assert(actor_reads==2&&car_reads==1&&queue_reads==3);
            assert(cod1ActorDrop.cancelled&&!map_reads&&plan_reads==programs&&resources==before);
        }
        if(variant==ALIAS_INNER||variant==ALIAS_INNER_STANDALONE){
            /* The row becomes an unregistered weapon only while the
             * inner flag is set. Refuse after map and before caller. */
            assert(actor_reads==(standalone?2:3)&&queue_reads==actor_reads+1);
            assert(car_reads==!standalone&&map_reads==1);
            assert(!cod1ActorDrop.cancelled&&plan_reads==programs&&resources==before);
        }
        if(variant==NEXT_REGISTRY)assert(car_reads==(COD1_GSC_TEST_WIP&&COD1_GSC_R216_GAMEPLAY_WIP?2:3));
    }
    return ok;
}
static void exercise_drop(void){
    Value self={0},args[3]={{0}};
    int ok;
    prepare();world_calls=other_plan_reads=plan_reads=0;
    level.time=4100;level.num_entities=8;
    s.view.logical_ms=r.now_ms=3050;s.view.origin_host_ms=1050;s.view.last_host_ms=level.time;
    gscMapDrops=(GscMapDropOwner){&s,11,7};
    s.map_actor_animations_enabled=s.actor_drop_enabled=s.map_actor_drop_enabled=1;
    s.actor_drop=(GscActorDropHost){&s,GscMapDropInvoke};
    s.actor_program.epoch=7;s.actor_program.receipt=12;
    s.actor_program.current=variant==OTHER_PLAN?other_plan:original_plan;
    if(variant==PLACED)s.actor_bootstrap.placed_count=1;
    if(variant==OTHER_FRAME)r.readonly_context.frame_active=active;
    if(variant==OLDER_ENGINE)values=0;
    if(variant==PROFILING)r.r55_breakdown_scope=1;
    if(variant==RESERVED)cod1ScriptReservation[3]=8;
    if(variant==OTHER_READER)s.entities.validate=other_validator;
    r.actor_drop_enabled=1;r.actor_drop=(GscActorDropHost){&s,session_map_drop_invoke};
    r.entity_method_busy=0;r.array_token=17;
    self.entity=task.certificate.owner;self.kind=V_ENTITY;
    args[0].kind=args[1].kind=V_STRING;strcpy(args[0].str,"active_weapon");strcpy(args[1].str,"right");
    ok=actor_drop_invoke(&r,&self,args,3,7);
    if(world_calls!=1||ok!=(variant<DAMAGE_RECORD))
        fprintf(stderr,"drop case %d host invocations=%u ok=%d\n",variant,world_calls,ok);
    assert(world_calls==1&&ok==(variant<DAMAGE_RECORD));
    assert(!r.entity_method_busy&&!s.map_actor_drop_call&&!s.actor_program_busy&&!s.actor_map_busy);
    assert(other_plan_reads==(variant==OTHER_PLAN?(unsigned)plan_reads:0));
    accepted+=ok;
}
int main(void){
    _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);
    _set_error_mode(_OUT_TO_STDERR);
    for(variant=0;variant<LAST;variant++)exercise_drop();
    printf("DropWeapon WIP=%d gameplay=%d: %u accepted, %u refused\n",
        COD1_GSC_TEST_WIP,COD1_GSC_R216_GAMEPLAY_WIP,accepted,(unsigned)LAST-accepted);
    return 0;
}
"""


def body(game):
    def source(name):
        return (game / "cod1_gsc" / name).read_text(encoding="utf-8")

    def host(name):
        return (CAMPAIGN / "src/game/gsc_host" / name).read_text(encoding="utf-8")

    data = query.body(game)
    code = data[:data.index("static int check(int stance){")]
    code = query.edit(code, "struct GscRuntime {", "struct GscRuntime {" + RUNTIME)
    code = query.edit(code, "struct GscSession {", "struct GscSession {" + SESSION)
    code += SERVICES
    code += function(source("gsc_vm_state.inc"), "static int state_entity_live(")
    code += function(source("gsc_vm_state.inc"), "static int actor_frame_task_current(")
    vm = source("gsc_vm_r233_actor_drop.inc")
    code += vm[vm.index("typedef struct {GscRuntime*r;Task*task;uint64_t serial,instance;"):]
    session = source("gsc_session.c")
    code += function(session, "int gsc_session_is_running(")
    code += function(session, "int gsc_session_running_at(")
    code += function(source("gsc_session_animation_namespace.inc"), "static int session_animation_namespace_overlap(")
    boot = source("gsc_session_actor_bootstrap.inc")
    code += function(boot, "static int session_actor_program_native_read(")
    code += function(boot, "static int session_actor_program_current(")
    code += function(source("gsc_session_r237_frame_buckets.inc"), "static int session_r237_frame_resources_current(")
    drop = source("gsc_session_r233_actor_drop.inc")
    code += drop[drop.index("typedef struct {\n    GscSession*s;GscRuntime*r;GscActorDropHost host;"):
                 drop.index("int gsc_session_select_r233_actor_drop(")]
    code += "\n#if COD1_GSC_TEST_WIP\n"
    code += function(session, "int gsc_session_actor_drop_reader(")
    code += "\n#endif\n" + GAME
    g = host("g_cod1_gsc_test.c")
    code += function(g, "static int GscVehicleMapCurrent(")
    code += g[g.index("typedef struct {GscSession*session;uint64_t id,epoch;} GscMapDropOwner;"):
              g.index("static int GscMapDropStop(")]
    code += function(g, "static int GscMapDropInvoke(")
    code += "\n#if COD1_GSC_TEST_WIP\n"
    code += function(g, "int G_Cod1NativeDropReader(")
    code += "\n#endif\n"
    actor = host("g_cod1_actor_drop_factory.inc")
    items = host("g_cod1_dropped_item.inc")
    header = actor[actor.index("static struct {\n int(*callerCurrent)"):actor.index("static int DropActorStorage(")]
    # Only the fixture aliases each real flag to its own Item.
    code += query.edit(header, "int active,cancelled,checking,now;",
                       "int active,cancelled;union {int checking; Item flag_item;};int now;")
    code += function(actor, "static int DropActorQueueCovered(")
    for name in ("DropActorReadEnd", "DropActorReadBegin", "DropActorApprove"):
        code += function(actor, "static void " + name + "(")
    for name in ("DropActorQueueRead", "DropActorScopeRead", "DropActorScope", "DropActorFenceCurrent",
                 "DropActorFence", "DropActorProfileCurrent"):
        code += function(actor, "static int " + name + "(")
    for name in ("DropOwnRegistry", "DropRegistryCurrent", "DropScope", "DropFenceRead", "DropFence"):
        code += function(items, ("static void " if name == "DropOwnRegistry" else "static int ") + name + "(")
    return code + CASES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        fixture = body(path / "src/game")
        (path / "drop_reader.c").write_text(fixture, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        for campaign, gameplay, reference, verify in (
                (0, 0, 0, 0), (1, 0, 0, 0), (1, 1, 1, 0), (1, 1, 0, 0), (1, 1, 0, 1)):
            exe = f"drop_reader_{campaign}_{gameplay}_{reference}_{verify}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            "/I" + str(ROOT / "src/qcommon"), "/arch:SSE2",
                            f"/DCOD1_ACTOR_FRAME_REFERENCE={reference}", f"/DCOD1_VERIFY_ACTOR_FRAME={verify}",
                            f"/DCOD1_GSC_TEST_WIP={campaign}", f"/DCOD1_GSC_R216_GAMEPLAY_WIP={gameplay}",
                            f"/DCOD1_VERIFY_DROP_READ={verify}",
                            "/Fe:" + exe, "drop_reader.c", "/link", "/incremental:no", "/stack:8388608"],
                           check=True, cwd=path)
            subprocess.run([path / exe], check=True, cwd=path)


if __name__ == "__main__":
    main()
