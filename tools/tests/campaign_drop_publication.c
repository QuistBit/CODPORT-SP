/* Entity half of the differential host. Its real static CAR cache is
 * intentionally distinct from the registration translation unit. */
#define COD1_GSC_TEST_WIP 1
#define COD1_GSC_R216_GAMEPLAY_WIP 1
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <setjmp.h>
#include "g_local.h"
/* Count the exact per-definition comparisons, including CAR_Build hits.
 * The registration translation unit keeps its own independent image. */
#include "bg_cod1_weapon_image.h"
static unsigned definitionReads;
static int countedDefinition(const c1CWImage_t *image,const cwDef_t *live){
    ++definitionReads;
    return C1CWI_Equal(image,live);
}
#define C1CWI_Equal countedDefinition
#include "bg_cod1_ammo_registry.h"
#undef C1CWI_Equal
#include "g_cod1_dropped_item.h"
#include "gsc_host/g_cod1_drop_registration.h"
#include "bg_cod1_inventory.h"
#include "bg_cod1_drop_queue.h"
#define CHECK(v) do { if(!(v)) {fprintf(stderr,"entity %d: %s\n",__LINE__,#v);abort();} } while(0)
#include "bridge.h"

gentity_t g_entities[MAX_GENTITIES];
gitem_t bg_itemlist[MAX_ITEMS];
int bg_numItems;
static uint64_t cod1EntityEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static int cod1EntityRetired[MAX_GENTITIES],cod1ActorByEntity[MAX_GENTITIES];
static int cod1EntityActive=1,cod1EntityReady=1,cod1DropsStopping;
static int ActorMapAvailable(void){return cod1EntityReady;}
static int AmmoInventoryPoolSafe(void){return level.clients && level.maxclients==1;}
static int LiveItemPrivate(const void *p,size_t n){
    return CAR_StorageProtected(p,n)||CAR_Overlap(p,n,g_entities,sizeof(g_entities));
}
#include "admission.inc"
#include "state.inc"
static void DropActorReset(void);
static void DropActorReadEnd(void);

static int DropActorStorage(const void *p,size_t n){
    return CAR_Overlap(p,n,cod1ActorByEntity,sizeof(cod1ActorByEntity));
}
static int DropActorScopeRead(int *covered){
    if(covered)*covered=witness.mode!=ALIASED &&
        !(witness.fault==UNCOVERED_BEFORE_LINK && witness.calls==10) &&
        !(witness.fault==UNCOVERED_BEFORE_MODEL && witness.calls==12);
    return 1;
}
static int current(void *unused){(void)unused;return 1;}
static int DropActorProfileCurrent(int *native,int covered,int *closedActor){
    *closedActor=0;
    int n=++witness.calls;
    event(4000u+(unsigned)n);
    CHECK(cod1DropCall.busy && cod1DropCall.checking);
    *native=covered && witness.mode!=UNKNOWN && witness.mode!=WORLD && witness.mode!=ADJACENT_DROP;
    if(n>=5 && witness.fault==TAMPER_AFTER_REGISTRATION+n)change_source(RAW_CHANGED);
    if(n==witness.fail_callback)return 0;
    if((n==11 && witness.fault==UNCOVERED_BEFORE_LINK) ||
       (n==13 && witness.fault==UNCOVERED_BEFORE_MODEL)){
        /* The new queue read lost coverage. Require a fresh CAR before a
         * callback that changes an unrelated byte without a revision bump. */
        CHECK(!*native&&(witness.car_points&(1u<<(n-1))));
        if(witness.mode==ADJACENT_DROP)CHECK(witness.car_visits[n-1]==2);
        change_source(RAW_CHANGED);
    }
    if(witness.fault==QUEUE_CHANGED && n==9){
        CHECK(!*native&&cod1DropCall.queuePinned);
        g_entities[0].r.currentOrigin[0]++;
    }
    if(n==3 && !*native){
        if(witness.fault==OWNER_CHANGED)cod1Drops.user=NULL;
        if(witness.fault==RAW_CHANGED || witness.fault==RAW_REVISION ||
           witness.fault==RAW_MODEL || witness.fault==SESSION_CLOCK)
            change_source(witness.fault);
    }
    *closedActor=witness.mode==ADJACENT_DROP && covered==1;
    return 1;
}
static int entity_car(const cod1AmmoRegistryReceipt_t *table){
    ++witness.entity_car;
    if((unsigned)witness.calls<17)++witness.car_visits[witness.calls];
    if((unsigned)witness.calls<32)witness.car_points|=1u<<witness.calls;
    CHECK(cod1DropCall.publication&&cod1DropCall.publication->table==table);
    if(cod1DropCall.publication->typed)++witness.covered;
    return CAR_Current(table);
}
static void *allocate(size_t count,size_t size){
    CHECK(count==1);
    witness.bytes+=count*size;
    if(++witness.allocations==witness.fail_allocation)return NULL;
    void *result=calloc(count,size);
    CHECK(result);
    return result;
}
static void release(void *p){
    if(p){++witness.frees;free(p);}
}
qboolean G_EntitiesFree(void){return qtrue;}
void Touch_Item_Auto(gentity_t *self,gentity_t *other,trace_t *trace){
    (void)self;(void)other;(void)trace;CHECK(0 && "unexpected item touch");
}
gentity_t *G_Spawn(void){
    gentity_t *e=&g_entities[1];
    ++witness.spawns;event(5000);
    CHECK(level.num_entities==1&&!e->inuse);
    level.num_entities=2;e->inuse=qtrue;e->s.number=1;
    cod1EntityGeneration[1]=7;
    switch(witness.fault){
    case SPAWN_BYTES:case SPAWN_ROOT:case SPAWN_BANK:case SPAWN_REVOKE:
        change_source(witness.fault);break;
    case RESET_SPAWN:reset_now();break;
    case SPAWN_SCENE:++cod1Drops.key;break;
    case SPAWN_EPOCH:++cod1Drops.epoch;break;
    case SPAWN_CANCEL:cod1DropCall.cancelled=1;break;
    case SPAWN_CACHE:carCurrentCache.receipt.metadataFingerprint^=1;break;
    case REENTER_SPAWN:{
        cod1DroppedItemRequest_t q=cod1DropCall.request;
        GscEntityRef ref={0};
        CHECK(!G_Cod1DroppedItemSpawn(&q,&ref,NULL,0)&&cod1DropCall.cancelled);
        break;
    }
    }
    return e;
}
void trap_LinkEntity(gentity_t *e){
    ++witness.links;event(5001);
    CHECK(e==g_entities+1&&e->inuse&&cod1DropCall.hasItem);
    e->r.linked=qtrue;++e->r.linkcount;
    switch(witness.fault){
    case LINK_BYTES:case LINK_TOKEN:case LINK_REVOKE:change_source(witness.fault);break;
    case RESET_LINK:reset_now();break;
    case LINK_SCENE:cod1Drops.current=NULL;break;
    case LINK_SERIAL:++cod1Drops.serial;break;
    case LINK_BODY:++e->count;break;
    case LINK_OWNER:cod1Drops.user=NULL;break;
    case LINK_REFUSED:e->r.linked=qfalse;break;
    case LINK_REALLOCATED:++cod1EntityGeneration[1];break;
    case LINK_TABLE:
        CHECK(cod1DropCall.publication);
        ((cod1AmmoRegistryReceipt_t *)cod1DropCall.publication->table)->metadataFingerprint^=1;
        break;
    case LINK_REPRIME:
        carCurrentCache.owners[47]=CW_Get(0);
        break;
    }
}
void G_FreeEntity(gentity_t *e){
    CHECK(e==g_entities+1 && e->inuse);
    ++witness.rollback;event(5002);
    e->inuse=qfalse;
}
#define calloc(n,s) allocate(n,s)
#define free(p) release(p)
#define CAR_Current(t) entity_car(t)
#include "drop.inc"
#undef CAR_Current
#undef free
#undef calloc

int drop_private(const void *p,size_t n){
    return G_Cod1DroppedItemStorageProtected(p,n)||CAR_StorageProtected(p,n);
}
static void begin_case(int selected){
    memset(&cod1Drops,0,sizeof(cod1Drops));memset(g_entities,0,sizeof(g_entities));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));
    memset(bg_itemlist,0,sizeof(bg_itemlist));
    cod1Drops.epoch=cod1EntityEpoch=77;cod1Drops.key=88;
    cod1Drops.current=current;cod1Drops.user=&cod1Drops;
    cod1Drops.world=witness.mode==WORLD;
    if(witness.fault==STALE_READER)cod1Drops.serial=UINT64_MAX;
    level.num_entities=1;level.gentities=g_entities;g_entities[0].inuse=qtrue;
    cod1EntityGeneration[0]=6;
    bg_numItems=1;
    for(int w=1;w<WP_NUM_WEAPONS;++w){
        if(CW_WeaponRoot(w)==CW_FamilyRoot(selected-1)){
            CHECK(bg_numItems<MAX_ITEMS);
            gitem_t *item=&bg_itemlist[bg_numItems++];
            item->giType=IT_WEAPON;item->giTag=w;
        }
    }
}
/* Absolute addresses inside the live entity are stable in both paths.
 * Compare all bytes including the trajectory, linked bounds and ET_ITEM. */
void snapshot_drop(int compare){
    static gentity_t old_entity;
    static C1DroppedRow old_row;
    static GscEntityRef old_queue[32];
    CHECK(g_entities[1].inuse&&cod1Drops.rows[1].ref.slot==1);
    if(compare){
        CHECK(!memcmp(&old_entity,g_entities+1,sizeof(old_entity)));
        C1DroppedRow expected;
        memcpy(&expected,&old_row,sizeof(expected));
        if(witness.mode==WORLD){
            /* The independent World provider publishes a fresh QUERY.
             * The completed GSC provider publishes its exact VALIDATE. */
            CHECK(expected.model.operation==COD1_MODEL_RESOURCE_VALIDATE);
            CHECK(cod1Drops.rows[1].model.operation==COD1_MODEL_RESOURCE_QUERY);
            expected.model.operation=COD1_MODEL_RESOURCE_QUERY;
        }
        CHECK(!memcmp(&expected,cod1Drops.rows+1,sizeof(expected)));
        CHECK(!memcmp(old_queue,cod1Drops.queue,sizeof(old_queue)));
    }else{
        memcpy(&old_entity,g_entities+1,sizeof(old_entity));
        memcpy(&old_row,cod1Drops.rows+1,sizeof(old_row));
        memcpy(old_queue,cod1Drops.queue,sizeof(old_queue));
    }
}
static int read_one(int selected,cod1WeaponRegistrationRow_t *row){
    C1DropReads continuity={0};
    int prepared=0;
    if(!DropBeginRead(NULL,&prepared))return 0;
    cod1DropCall.request.cwIndex=selected-1;
    CHECK(G_Cod1DroppedItemStorageProtected(&cod1DropTable,sizeof(cod1DropTable)));
    CHECK(!G_Cod1ReadLegacyDropRegistration(&cod1DropTable,selected,row,NULL,0,current));
    CHECK(!G_Cod1ReadLegacyDropRegistration(&cod1DropTable,selected,
        (cod1WeaponRegistrationRow_t *)&cod1DropTable,NULL,0,DropFence));
    CHECK(!G_Cod1ReadLegacyDropRegistration(&cod1DropTable,selected,row,
        (char *)&cod1DropCall.owner,1,DropFence));
    CHECK(!G_Cod1ReadLegacyDropRegistration(&cod1DropTable,selected+1,row,NULL,0,DropFence));
    int ok=DropReadRegistration(selected,row,NULL,0,&continuity,prepared);
    cod1DropPublication_t publication=cod1DropCall.owner;
    if(ok){
        CHECK(publication.table && publication.typed==(witness.mode==PUBLISHED));
        CHECK(!!continuity.native==publication.typed);
        CHECK(!!continuity.adjacent==(witness.mode==ADJACENT_DROP));
        CHECK(!G_Cod1PendingDropPublication());
    }
    DropEnd();
    CHECK(G_Cod1DroppedItemStorageProtected(&cod1DropTable,sizeof(cod1DropTable)));
    return ok;
}
int run_drop(int selected,int only_row,cod1WeaponRegistrationRow_t *row){
    cod1DroppedItemRequest_t q={0};
    GscEntityRef ref,unchanged;
    int ok;
    CHECK(!cod1DropCall.busy && !cod1DropCall.publication);
    definitionReads=0;
    begin_case(selected);
    if(only_row)ok=read_one(selected,row);
    else{
        q.cwIndex=selected-1;q.clip=1;q.reserve=1;
        q.origin[0]=32.0f;q.origin[2]=16.0f;q.velocity[1]=50.0f;
        q.angular=1;q.angularDelta[1]=-45.0f;
        if(witness.fault==BAD_REQUEST)q.angular=2;
        memset(&ref,0x6a,sizeof(ref));unchanged=ref;
        ok=G_Cod1DroppedItemSpawn(&q,&ref,NULL,0);
        if(ok){
            C1DroppedRow *body=&cod1Drops.rows[1];
            CHECK(G_Cod1EntitySameAllocation(&ref)&&DropBody(body));
            CHECK(ref.slot==1 && cod1Drops.queue[0].slot==1);
            CHECK(g_entities[1].cod1DropClip==1 && g_entities[1].cod1DropReserve==1);
            CHECK(body->cwIndex==selected-1 && body->modelSlot>0);
            witness.registered=body->cwIndex;witness.material=body->modelSlot;
            witness.effective_weapon=body->wp;
            witness.clip=g_entities[1].cod1DropClip;witness.reserve=g_entities[1].cod1DropReserve;
        }else CHECK(!memcmp(&ref,&unchanged,sizeof(ref)));
    }
    witness.definitions=definitionReads;
    CHECK(!cod1DropCall.busy&&!cod1DropCall.publication&&!G_Cod1PendingDropPublication());
    CHECK(witness.allocations==witness.frees+(witness.fail_allocation>0 &&
          witness.fail_allocation<=witness.allocations));
    if(witness.fault==LINK_REPRIME)CHECK(carCurrentCache.valid&&CAR_CacheMatches());
    if(witness.fault==SPAWN_CACHE)carCurrentCache.valid=0;
    return ok;
}

/* Exercise the no-hand-tag branch. The owner and server services are
 * controlled fixtures. The game supplies allocation identity, drop state,
 * model validation, random draws, ammo distribution and finalization. */
#include "bg_cod1_drop_ammo.h"
#include "bg_cod1_drop_throw.h"
static struct {
    GscEntityRef item;
    int cwIndex,now,active,cancelled,checking;
    struct {int allow,approved,count,items;uint64_t registry;} read;
    uint64_t epoch;
    const cwDef_t *definition;
    unsigned hash;
    gentity_t body;
} cod1ActorDrop;
static int DropActorFence(void *unused){
    (void)unused;
    event(8100);
    const cwDef_t *live=CW_Get(cod1ActorDrop.cwIndex);
    return live && live==cod1ActorDrop.definition && live->hash==cod1ActorDrop.hash &&
        cod1ActorDrop.epoch==cod1EntityEpoch && cod1ActorDrop.now==level.time;
}
#include "actor_provider.inc"

/* Returns zero for a refused initial spawn, one for a complete throw, and
 * two for an expected refusal at the final ownership or ammo checks. */
int run_terminal(int selected,int seed,int bad){
    int i=selected-1,draw;
    float speed=0,yaw;
    const char *stage=NULL;
    char *error=NULL;size_t cap=0;
    GscEntityRef ref={0};
    cod1DroppedItemRequest_t q;
    c1daPlan ammo;
    c1dtPlan thrown;
    const cwDef_t *def=CW_Get(i);
    double lo,hi,clip;
    CHECK(def && !cod1DropCall.busy && !cod1DropCall.publication);
    begin_case(selected);
    memset(&cod1ActorDrop,0,sizeof(cod1ActorDrop));
    cod1ActorDrop.cwIndex=i;cod1ActorDrop.definition=def;cod1ActorDrop.hash=def->hash;
    cod1ActorDrop.epoch=cod1EntityEpoch;cod1ActorDrop.now=level.time;
    cod1ActorDrop.body.r.currentOrigin[0]=200;
    cod1ActorDrop.body.r.currentOrigin[1]=-300;
    cod1ActorDrop.body.r.currentOrigin[2]=24;
    cod1ActorDrop.body.r.mins[2]=-16;
    cod1ActorDrop.body.r.maxs[2]=64;
    cod1ActorDrop.body.r.currentAngles[1]=87;
    srand((unsigned)seed);
#include "actor_start.inc"
#include "actor_throw.inc"
    CHECK(stage && ref.slot==1 && witness.calls==16);
    CHECK(!cod1DropCall.busy && !cod1DropCall.publication && witness.allocations==witness.frees);
    CHECK(!g_entities[1].cod1DropClip && !g_entities[1].cod1DropReserve && !g_entities[1].count);
    witness.clip=q.clip;witness.reserve=q.reserve;witness.ammo_draws=ammo.draws;
    int registry_checks=witness.entity_car;
    switch(bad){
    case 1:q.clip=(int)clip+1;break;
    case 2:q.reserve=(int)CW_Number(def,"maxAmmo")+1;break;
    case 3:++cod1EntityGeneration[ref.slot];break;
    case 4:++cod1ActorDrop.item.generation;break;
    case 5:q.cwIndex=(i+1)%CW_Count();break;
    case 6:++cod1Drops.rows[ref.slot].model.scene;break;
    }
    int ok=DropActorFinalize(&q);
    CHECK(!cod1DropCall.busy && !cod1DropCall.publication && !G_Cod1PendingDropPublication());
    CHECK(witness.entity_car==registry_checks && witness.allocations==witness.frees);
    if(bad){
        CHECK(!ok && !g_entities[1].cod1DropClip && !g_entities[1].cod1DropReserve && !g_entities[1].count);
        return 2;
    }
    CHECK(ok && witness.calls==22 && DropBody(cod1Drops.rows+1));
    CHECK(g_entities[1].count==ammo.reserve);
    CHECK(g_entities[1].cod1DropClip==(ammo.clip<0?0:ammo.clip));
    CHECK(g_entities[1].cod1DropReserve==(ammo.reserve<0?0:ammo.reserve));
    CHECK(cod1Drops.rows[1].clip==ammo.clip && cod1Drops.rows[1].reserve==ammo.reserve);
    return 1;
done:
    CHECK(!ref.epoch && !cod1DropCall.busy && !cod1DropCall.publication);
    CHECK(witness.allocations==witness.frees);
    return 0;
}

/* ERR_DROP calls GAME_SHUTDOWN before leaving the frame. Never model
 * longjmp as an ordinary callback or reuse the module afterwards. */
static jmp_buf abort_frame;
static int abort_requested,reset_count;
void reset_now(void){
    const cod1DropPublication_t *owner=cod1DropCall.publication;
    uint64_t serial=cod1DropCall.serial;
    CHECK(cod1DropCall.busy && !cod1DropCall.cancelled && serial && ++reset_count==1);
    CHECK(!witness.allocations && !witness.frees);
    CHECK(G_Cod1DroppedItemStorageProtected(&cod1DropTable,sizeof(cod1DropTable)));
    if(witness.fault==RESET_REGISTER)CHECK(!owner && !cod1DropCall.registered);
    else CHECK(owner==&cod1DropCall.owner && owner->table==&cod1DropTable && cod1DropCall.registered);
    cod1ActorDrop.active=1;
    G_Cod1DroppedItemsReset();
    CHECK(cod1ActorDrop.active && cod1ActorDrop.cancelled && !cod1Drops.epoch);
    CHECK(cod1DropCall.busy && cod1DropCall.cancelled && cod1DropCall.serial==serial);
    CHECK(cod1DropCall.publication==owner && !G_Cod1PendingDropPublication());
    CHECK(!DropBegin(NULL) && cod1DropCall.serial==serial && cod1DropCall.publication==owner);
    if(abort_requested)longjmp(abort_frame,1);
}
void run_reset(int selected,int nonlocal_exit){
    abort_requested=nonlocal_exit;reset_count=0;
    memset(&cod1ActorDrop,0,sizeof(cod1ActorDrop));
    CHECK(!cod1DropCall.busy && !cod1DropCall.publication);
    if(setjmp(abort_frame)==0){
        CHECK(!run_drop(selected,0,NULL));
        CHECK(!nonlocal_exit && reset_count==1);
        CHECK(!cod1DropCall.busy && !cod1DropCall.publication);
        CHECK(witness.rollback==(witness.fault>=RESET_SPAWN));
    }else{
        CHECK(nonlocal_exit && reset_count==1 && cod1DropCall.busy && cod1DropCall.cancelled);
        CHECK(!witness.rollback && !G_Cod1PendingDropPublication());
        CHECK(G_Cod1DroppedItemStorageProtected(&cod1DropTable,sizeof(cod1DropTable)));
        CHECK(!DropBegin(NULL));
        printf("ERR_DROP mode=%d stage=%d guard cancelled, no live temporary blocks\n",
               witness.mode,witness.fault-RESET_REGISTER);
    }
    CHECK(!witness.allocations && !witness.frees);
}
