/* R233 selected moving CoD weapon items. Include after real item/Actor hosts.
 * Original reference:2001B980/2001B880/2001CBC0/2001C890. No VM admission. */
#include "../g_cod1_dropped_item.h"
#include "../bg_cod1_drop_queue.h"
#include "g_cod1_drop_registration.h"
typedef struct {GscEntityRef ref;c1dfState state;cod1ModelResourceReference_t model;int modelSlot,itemIndex,wp,cwIndex,broken,reserve,clip,touching,evictionDue;unsigned definitionHash;char classname[64];} C1DroppedRow;
static struct {uint64_t epoch,key,serial;int world;int(*current)(void*);void*user;GscEntityRef queue[32];C1DroppedRow rows[MAX_GENTITIES];} cod1Drops;
static struct {int busy,cancelled,checking,hasItem,time,count,registered,queuePinned;GscEntityRef player,queueRefs[32];float playerOrigin[3],queueOrigins[32][3];int queueAlive[32];uint64_t epoch,key,serial;int(*current)(void*);void*user;GscEntityRef ref;gentity_t before;const cod1DroppedItemRequest_t*source;cod1DroppedItemRequest_t request;c1dfState state;cod1DropPublication_t owner;const cod1DropPublication_t *publication;} cod1DropCall;
/* Spawn is exclusive. Never carry a calloc across a GAME import: ERR_DROP
 * tears GAME down and jumps past ordinary C cleanup. The header belongs
 * to the live guard, the large table to this module. CAR_Build overwrites
 * it completely before every use. A nested reset cancels the guard but
 * cannot reuse its slot. Only DropEnd or a new module retires the guard. */
static cod1AmmoRegistryReceipt_t cod1DropTable;
/* Spawn's private, single-use read. Native may cross the two V1 model
 * reads. Adjacent never crosses an import, even one that advertises V1. */
typedef struct {const cod1DropPublication_t *native,*adjacent;} C1DropReads;
/* An inventory swap stays at the position of the pickup. It
 * owns clip and reserve, but never enters the 32 moving-drop slots. */
typedef struct {
 GscEntityRef ref;
 int index,weapon,owner,clip,reserve,born,model;
 unsigned definition;
 const char *classname;
} C1ExchangeWeapon;
static C1ExchangeWeapon cod1Exchanges[MAX_GENTITIES];
/* A pickup owns one player/input snapshot across model/log callbacks.
 * After acquisition only allocation identity is checked; no inventory rollback. */
static struct {int active,cancelled;GscEntityRef item,player;gentity_t body;gclient_t client;} cod1DropPickup;
static int DropPickupPlayer(int full){gentity_t*e;return cod1DropPickup.active&&!cod1DropPickup.cancelled&&G_Cod1EntitySameAllocation(&cod1DropPickup.player)&&(e=g_entities+cod1DropPickup.player.slot)->client==cod1DropPickup.body.client&&e->client&&e->client->ps.persistant[PERS_SPAWN_COUNT]==cod1DropPickup.client.ps.persistant[PERS_SPAWN_COUNT]&&(!full||(!memcmp(e,&cod1DropPickup.body,sizeof(*e))&&!memcmp(e->client,&cod1DropPickup.client,sizeof(gclient_t))));}
static int cod1DropsStopping;
static int DropActorProfileCurrent(int *,int,int *);
static int DropActorScopeRead(int *);
static int DropActorScope(void);
static int DropActorStorage(const void*,size_t);
static void DropActorReset(void);
static void DropActorReadEnd(void);
static int DropActorBusy(void);
int G_Cod1DroppedItemStorageProtected(const void *p,size_t n){
    if(CAR_Overlap(p,n,&cod1DropTable,sizeof(cod1DropTable)))return 1;
    return CAR_Overlap(p,n,cod1Exchanges,sizeof(cod1Exchanges))||CAR_Overlap(p,n,&cod1DropsStopping,sizeof(cod1DropsStopping))||DropActorStorage(p,n)||CAR_Overlap(p,n,&cod1DropPickup,sizeof(cod1DropPickup))||CAR_Overlap(p,n,&cod1Drops,sizeof(cod1Drops))||CAR_Overlap(p,n,&cod1DropCall,sizeof(cod1DropCall));}
static int DropBuffers(const void*a,size_t n,void*out,size_t m,char*error,size_t cap){return LiveItemBuffers(a,n,out,m,error,cap)&&!G_Cod1DroppedItemStorageProtected(a,n)&&!G_Cod1DroppedItemStorageProtected(out,m)&&!G_Cod1DroppedItemStorageProtected(error,cap);}
static int DropMap(void){return !cod1DropsStopping&&LiveItemMap()&&cod1Drops.epoch==cod1EntityEpoch&&cod1Drops.key&&cod1Drops.current;}
static int DropQueuePinned(void){int i;if(!cod1DropCall.queuePinned)return 1;if(!G_Cod1EntitySameAllocation(&cod1DropCall.player)||memcmp(cod1DropCall.playerOrigin,g_entities[0].r.currentOrigin,12)||memcmp(cod1DropCall.queueRefs,cod1Drops.queue,sizeof(cod1Drops.queue)))return 0;for(i=0;i<32;i++)if(cod1DropCall.queueRefs[i].epoch){int live=G_Cod1EntitySameAllocation(cod1DropCall.queueRefs+i)?1:0;if(live!=cod1DropCall.queueAlive[i]||(live&&memcmp(cod1DropCall.queueOrigins[i],g_entities[cod1DropCall.queueRefs[i].slot].r.currentOrigin,12)))return 0;}return 1;}
/* Only this stack can pass its prior, and only along synchronous reads.
 * A fresh scope always rechecks the full queue and actor images first.
 * World and public registrations always recheck their full table. */
static int DropRegistryCurrent(int covered,const C1DropReads *prior) {
    const cod1DropPublication_t *p=cod1DropCall.publication;
    if(p!=&cod1DropCall.owner || p->table!=&cod1DropTable || p->serial!=cod1DropCall.serial ||
       cod1DropCall.request.cwIndex<0 || cod1DropCall.request.cwIndex>=CW_MAX_DEFS ||
       p->epoch!=cod1DropCall.epoch || p->key!=cod1DropCall.key ||
       p->selected!=cod1DropCall.request.cwIndex+1)return 0;
    if(prior && ((p->typed && covered && prior->native==p) ||
                 (!p->typed && covered==1 && prior->adjacent==p && !cod1Drops.world)) &&
       G_Cod1DropRegistrationReadsActive() &&
       p->table->registryRevision && p->table->registryRevision==CW_RegistryRevision() &&
       p->table->weaponCount==CW_Count())return 1;
    return CAR_Current(p->table);
}
static int DropCallScope(int covered,const C1DropReads *prior){return cod1DropCall.busy&&!cod1DropCall.cancelled&&DropMap()&&cod1DropCall.epoch==cod1Drops.epoch&&cod1DropCall.key==cod1Drops.key&&cod1DropCall.serial==cod1Drops.serial&&cod1DropCall.current==cod1Drops.current&&cod1DropCall.user==cod1Drops.user&&DropQueuePinned()&&(!cod1DropCall.registered||DropRegistryCurrent(covered,prior))&&level.time==cod1DropCall.time&&level.num_entities==cod1DropCall.count&&(!cod1DropCall.source||!memcmp(cod1DropCall.source,&cod1DropCall.request,sizeof(cod1DropCall.request)))&&(!cod1DropCall.hasItem||(G_Cod1EntitySameAllocation(&cod1DropCall.ref)&&!memcmp(g_entities+cod1DropCall.ref.slot,&cod1DropCall.before,sizeof(gentity_t))));}
static int DropScope(int *covered,const C1DropReads *prior){
    return DropActorScopeRead(covered)&&DropCallScope(covered?*covered:0,prior);
}
/* Consume both permissions before the first check, including on failure.
 * No pending read is visible inside a caller or a reentrant operation. */
static int DropFenceRead(C1DropReads *continuity,int *native) {
    C1DropReads prior={0};
    int ok,nativeRead=0,covered=0,closedActor=0;
    if(continuity){prior=*continuity;*continuity=(C1DropReads){0};}
    if(native)*native=0;
    if(!DropScope(&covered,&prior))return 0;
    if(cod1DropCall.checking){cod1DropCall.cancelled=1;return 0;}
    cod1DropCall.checking=1;
    ok=DropActorProfileCurrent(&nativeRead,covered,&closedActor)==1;
    cod1DropCall.checking=0;
    if(ok&&nativeRead) {
        if(!cod1DropCall.busy || cod1DropCall.cancelled)return 0;
        if(native)*native=!!covered;
        if(continuity && covered && cod1DropCall.registered && cod1DropCall.publication &&
           cod1DropCall.publication->typed &&
           G_Cod1DropRegistrationReadsActive())continuity->native=cod1DropCall.publication;
        return 1;
    }
    /* No call since the fresh post-caller Actor scope. Still check the
     * request, queue pins, current CAR image, item and owner after release. */
    if(!ok || !(closedActor?DropCallScope(0,NULL):DropScope(NULL,NULL)))return 0;
#if !defined(COD1_DROP_ADJACENT_REFERENCE) || !COD1_DROP_ADJACENT_REFERENCE
    /* The fresh, unconditional CAR_Current above is the only evidence for
     * the adjacent read. Restrict its use to registered local map drops.
     * This grants no native, Actor, queue, model or registration approval. */
    if(continuity && closedActor && covered==1 && cod1DropCall.registered &&
       !cod1Drops.world && cod1DropCall.publication==&cod1DropCall.owner &&
       !cod1DropCall.owner.typed && G_Cod1DropRegistrationReadsActive())
        continuity->adjacent=cod1DropCall.publication;
#endif
    return 1;
}
static int DropFence(void *u) {
    (void)u;
    return DropFenceRead(NULL,NULL);
}
/* Keep the original full terminal CAR check for the V1 read. Only a
 * completed post-caller CAR with no intervening import can feed this
 * entry. No permission leaves this function. */
static int DropCloseRead(C1DropReads *prior) {
    C1DropReads last={0};
    last.adjacent=prior->adjacent;
    *prior=(C1DropReads){0};
    return last.adjacent?DropFenceRead(&last,NULL):DropFence(NULL);
}
int G_Cod1OwnsDropRegistration(const cod1AmmoRegistryReceipt_t *table,int selected,
                              int (*current)(void *)) {
    return table==&cod1DropTable && current==DropFence && cod1DropCall.busy &&
        !cod1DropCall.cancelled && !cod1DropCall.checking && !cod1Drops.world &&
        !cod1DropCall.registered && !cod1DropCall.publication && DropMap() &&
        cod1DropCall.epoch==cod1Drops.epoch && cod1DropCall.key==cod1Drops.key &&
        cod1DropCall.serial && cod1DropCall.serial==cod1Drops.serial &&
        selected>=1 && selected<=CW_MAX_DEFS && selected-1==cod1DropCall.request.cwIndex;
}
const cod1DropPublication_t *G_Cod1PendingDropPublication(void) {
    const cod1DropPublication_t *p=cod1DropCall.publication;
    if(p!=&cod1DropCall.owner || !p->typed || p->table!=&cod1DropTable || !cod1DropCall.busy || cod1DropCall.checking ||
       cod1DropCall.cancelled || cod1DropCall.registered || cod1Drops.world ||
       !G_Cod1DropRegistrationReadsActive() ||
       !DropMap() || p->epoch!=cod1Drops.epoch || p->key!=cod1Drops.key ||
       p->epoch!=cod1DropCall.epoch || p->key!=cod1DropCall.key ||
       !p->serial || p->serial!=cod1Drops.serial || p->serial!=cod1DropCall.serial ||
       cod1DropCall.request.cwIndex<0 || cod1DropCall.request.cwIndex>=CW_MAX_DEFS ||
       p->selected!=cod1DropCall.request.cwIndex+1)return NULL;
    return p;
}
int G_Cod1DropPublicationFence(const cod1DropPublication_t *owner) {
    int native=0;
    return owner && G_Cod1PendingDropPublication()==owner &&
        DropFenceRead(NULL,&native) && native && G_Cod1PendingDropPublication()==owner;
}
static int DropBeginRead(const GscEntityRef*ref,int *native){if(cod1DropCall.busy){cod1DropCall.cancelled=1;return 0;}if(!DropMap()||cod1Drops.serial==UINT64_MAX)return 0;memset(&cod1DropCall,0,sizeof(cod1DropCall));cod1DropCall.busy=1;cod1DropCall.epoch=cod1Drops.epoch;cod1DropCall.key=cod1Drops.key;cod1DropCall.serial=++cod1Drops.serial;cod1DropCall.current=cod1Drops.current;cod1DropCall.user=cod1Drops.user;cod1DropCall.time=level.time;cod1DropCall.count=level.num_entities;if(ref){if(!G_Cod1EntitySameAllocation(ref)){cod1DropCall.busy=0;return 0;}cod1DropCall.ref=*ref;cod1DropCall.hasItem=1;cod1DropCall.before=g_entities[ref->slot];}if(!DropFenceRead(NULL,native)){cod1DropCall.busy=0;return 0;}return 1;}
static int DropBegin(const GscEntityRef *ref){return DropBeginRead(ref,NULL);}
static void DropEnd(void){memset(&cod1DropCall,0,sizeof(cod1DropCall));}
void G_Cod1DroppedItemsReset(void){DropActorReset();memset(cod1Exchanges,0,sizeof(cod1Exchanges));memset(&cod1DropPickup,0,sizeof(cod1DropPickup));if(cod1DropCall.busy)cod1DropCall.cancelled=1;memset(&cod1Drops,0,sizeof(cod1Drops));}
int G_Cod1DroppedItemsSelect(uint64_t key,int(*current)(void*),void*user){if(cod1DropsStopping)return 0;int i,time=level.time,ok=0;uint64_t epoch=cod1EntityEpoch;if(cod1DropCall.busy){cod1DropCall.cancelled=1;return 0;}if(!key||!current||!LiveItemMap()||cod1Drops.key)return 0;memset(&cod1DropCall,0,sizeof(cod1DropCall));cod1DropCall.busy=cod1DropCall.checking=1;if(current(user)!=1||cod1DropCall.cancelled||level.time!=time||cod1EntityEpoch!=epoch||!LiveItemMap())goto done;for(i=0;i<MAX_GENTITIES;i++)if(cod1Drops.rows[i].ref.epoch&&G_Cod1EntitySameAllocation(&cod1Drops.rows[i].ref))goto done;if(current(user)!=1||cod1DropCall.cancelled||level.time!=time||cod1EntityEpoch!=epoch||!LiveItemMap())goto done;ok=1;done:DropEnd();if(ok){memset(&cod1Drops,0,sizeof(cod1Drops));cod1Drops.epoch=epoch;cod1Drops.key=key;cod1Drops.current=current;cod1Drops.user=user;}return ok;}

static int DropNativeId(int port){if(port==ENTITYNUM_NONE)return 2047;if(port==ENTITYNUM_WORLD)return 2046;return port>=0&&port<ENTITYNUM_WORLD?port:-1;}
static int DropPortId(int native){if(native==2047)return ENTITYNUM_NONE;if(native==2046)return ENTITYNUM_WORLD;return native>=0&&native<ENTITYNUM_WORLD?native:-1;}
static int DropKind(int native){return native==0?TR_STATIONARY:native==2?TR_LINEAR:native==5?TR_GRAVITY:native==8?TR_GRAVITY_PAUSED:-1;}
/* A coverage scan has no callbacks. Only the pure name-to-root lookup
 * is shared for the same weapon inside that scan. Never retain a result
 * across an owner callback, trap, queue write or subsequent coverage scan. */
typedef struct {
 uint32_t seen[(WP_NUM_WEAPONS+31)/32];
 int root[WP_NUM_WEAPONS];
} C1DropRoots;
static int DropWeaponRoot(C1DropRoots*roots,int weapon){
 unsigned wp=(unsigned)weapon;
 if(!roots||wp>=WP_NUM_WEAPONS)return CW_WeaponRoot(weapon);
 uint32_t bit=1u<<(wp&31);
 if(roots->seen[wp>>5]&bit)return roots->root[wp];
 roots->root[wp]=CW_WeaponRoot(weapon);
 roots->seen[wp>>5]|=bit;
 return roots->root[wp];
}
static int DropBodyRead(const C1DroppedRow*r,C1DropRoots*roots){const gentity_t*e;if(!r||r->broken||!r->ref.epoch||!G_Cod1EntitySameAllocation(&r->ref))return 0;e=g_entities+r->ref.slot;if(!CW_Get(r->cwIndex)||CW_Get(r->cwIndex)->hash!=r->definitionHash||DropWeaponRoot(roots,r->wp)!=CW_FamilyRoot(r->cwIndex))return 0;return !e->client&&!e->aiCharacter&&!cod1ActorByEntity[r->ref.slot]&&!e->r.bmodel&&!e->neverFree&&!e->physicsObject&&e->s.eType==ET_ITEM&&e->s.modelindex==r->itemIndex&&e->s.modelindex2==r->modelSlot&&e->item==bg_itemlist+r->itemIndex&&e->item->giType==IT_WEAPON&&e->item->giTag==r->wp&&e->classname==r->classname&&!strcmp(e->classname,r->classname)&&e->touch==Touch_Item_Auto&&!e->use&&e->cod1DroppedAmmo&&e->count==r->reserve&&e->cod1DropClip==(r->clip<0?0:r->clip)&&e->cod1DropReserve==(r->reserve<0?0:r->reserve)&&!e->wait&&!e->random&&!e->spawnflags&&!e->target&&!e->targetname&&e->r.contents==(CONTENTS_TRIGGER|CONTENTS_ITEM)&&e->r.svFlags==SVF_USE_CURRENT_ORIGIN&&(e->flags&FL_DROPPED_ITEM)&&!(e->flags&FL_NODRAW)&&!(e->s.eFlags&(EF_NODRAW|EF_SPINNING))&&e->r.ownerNum==ENTITYNUM_NONE&&e->s.pos.trType==DropKind(r->state.kind)&&e->s.pos.trTime==r->state.time&&!e->s.pos.trDuration&&!memcmp(e->s.pos.trBase,r->state.base,12)&&!memcmp(e->s.pos.trDelta,r->state.delta,12)&&!memcmp(e->r.currentOrigin,r->state.origin,12)&&!memcmp(e->s.origin,r->state.origin,12)&&e->s.apos.trType==DropKind(r->state.angularKind)&&e->s.apos.trTime==r->state.angularTime&&!e->s.apos.trDuration&&!memcmp(e->s.apos.trBase,r->state.angularBase,12)&&!memcmp(e->s.apos.trDelta,r->state.angularDelta,12)&&!memcmp(e->r.currentAngles,r->state.angles,12)&&!memcmp(e->s.angles,r->state.angles,12)&&!memcmp(e->r.mins,r->state.mins,12)&&!memcmp(e->r.maxs,r->state.maxs,12)&&e->s.groundEntityNum==DropPortId(r->state.ground)&&e->physicsBounce==0&&(!e->think||e->think==G_FreeEntity);}
static int DropBody(const C1DroppedRow*r){return DropBodyRead(r,NULL);}
static int ExchangeBody(const C1ExchangeWeapon*x){
 const gentity_t*e;
 const gitem_t*item;
 const cwDef_t*weapon;
 if(!x->ref.epoch||x->ref.slot<MAX_CLIENTS||x->ref.slot>=ENTITYNUM_MAX_NORMAL||
    !G_Cod1EntitySameAllocation(&x->ref)||x->owner<0||x->owner>=MAX_CLIENTS||
    x->index<=0||x->index>=bg_numItems||bg_numItems>MAX_ITEMS||
    x->born<0||x->born>INT_MAX-500||x->born>level.time||x->clip<0||x->reserve<0||
    x->clip>INT_MAX-x->reserve||x->model<0||x->model>=MAX_MODELS)return 0;
 e=g_entities+x->ref.slot;item=bg_itemlist+x->index;
 weapon=CW_WeaponDef(x->weapon);
 return weapon&&weapon->hash==x->definition&&e->item==item&&item->giType==IT_WEAPON&&
  item->giTag==x->weapon&&x->classname&&e->classname==x->classname&&
  x->classname==CW_String(weapon,"radiantName")&&*x->classname&&
  e->s.eType==ET_ITEM&&e->s.modelindex==x->index&&e->s.modelindex2==x->model&&
  !e->client&&!e->r.bmodel&&!e->neverFree&&!e->physicsObject&&!e->freeAfterEvent&&
  e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY&&
  e->r.ownerNum==ENTITYNUM_NONE&&e->r.svFlags==SVF_USE_CURRENT_ORIGIN&&
  e->r.linked&&e->r.contents==(CONTENTS_TRIGGER|CONTENTS_ITEM)&&
  (e->flags&FL_DROPPED_ITEM)&&!(e->flags&FL_NODRAW)&&!(e->s.eFlags&EF_NODRAW)&&
  e->touch==Touch_Item_Auto&&!e->use&&!e->think&&!e->nextthink&&!e->wait&&!e->random&&
  !e->spawnflags&&!e->target&&!e->targetname&&e->count==x->reserve&&
  !(e->s.eFlags&(EF_BOUNCE_HALF|EF_SPINNING))&&
  e->cod1DroppedAmmo&&e->cod1DropOwner==x->owner&&e->cod1DropOwnerUntil==x->born+500&&
  e->cod1DropClip==x->clip&&e->cod1DropReserve==x->reserve;
}
int G_Cod1InventoryExchangeBind(gentity_t*player,gentity_t*drop){
 C1ExchangeWeapon x={0};
 GscEntityRef owner;
 const cwDef_t*weapon;
 if(!player||!drop||!player->client||!G_Cod1EntityCapture(player,&owner)||
    owner.slot>=MAX_CLIENTS||!G_Cod1EntityCapture(drop,&x.ref)||owner.epoch!=x.ref.epoch||
    x.ref.slot<MAX_CLIENTS||x.ref.slot>=ENTITYNUM_MAX_NORMAL||
    drop->s.pos.trType!=TR_STATIONARY||!drop->item||
    !(weapon=CW_WeaponDef(drop->item->giTag)))return 0;
 x.owner=owner.slot;x.index=drop->s.modelindex;x.weapon=drop->item->giTag;
 x.clip=drop->cod1DropClip;x.reserve=drop->cod1DropReserve;
 x.definition=weapon->hash;x.born=level.time;x.model=drop->s.modelindex2;
 x.classname=CW_String(weapon,"radiantName");
 if(!ExchangeBody(&x)||LiveItemRefEqual(&x.ref,&cod1Drops.rows[x.ref.slot].ref)||
    LiveItemRefEqual(&x.ref,&cod1Exchanges[x.ref.slot].ref))return 0;
 cod1Exchanges[x.ref.slot]=x;
 return 1;
}
static int ExchangeRead(const C1ExchangeWeapon*x,C1CWItem*out){
 C1CWItem v;
 if(!ExchangeBody(x))return 0;
 memset(&v,0,sizeof(v));
 v.selection=x->ref.epoch;v.serial=x->ref.generation;v.index=x->index;v.weapon=x->weapon;
 v.drop.definition=x->definition;v.drop.clip=x->clip;v.drop.reserve=x->reserve;
 v.drop.owner=x->owner;v.drop.until=x->born+500;
 *out=v;
 return 1;
}
/* Area queries do not advance dropped trajectories. 1B880 can reuse
 * the farthest weapon's queue cell before the old entity runs its
 * deferred free. Until that visit, bind the same allocation to the
 * scheduled free instead. A missing cell alone proves nothing. */
int G_Cod1ContactDropRead(const GscEntityRef*input,C1CWItem*out){
 C1CWItem v;
 const C1DroppedRow*r;
 const gentity_t*e;
 unsigned i,slot=0;
 if(!input||!out||cod1DropCall.busy||cod1DropPickup.active||
    !DropBuffers(input,sizeof(*input),out,sizeof(*out),NULL,0)||
    input->slot<MAX_CLIENTS||input->slot>=ENTITYNUM_MAX_NORMAL||!input->epoch)return 0;
 if(LiveItemRefEqual(input,&cod1Exchanges[input->slot].ref))
  return ExchangeRead(cod1Exchanges+input->slot,out);
 if(!DropMap()||input->epoch!=cod1Drops.epoch||!cod1Drops.serial)return 0;
 r=cod1Drops.rows+input->slot;e=g_entities+input->slot;
 if(!LiveItemRefEqual(input,&r->ref)||r->touching||!e->r.linked||
    r->itemIndex<=0||r->itemIndex>=bg_numItems||bg_numItems>MAX_ITEMS||
    r->modelSlot<=0||r->modelSlot>=MAX_MODELS||!r->model.scene||
    !memchr(r->model.name,0,sizeof(r->model.name))||!DropBody(r))return 0;
 for(i=0;i<32;i++)if(cod1Drops.queue[i].slot==input->slot){
  if(slot||!LiveItemRefEqual(input,cod1Drops.queue+i))return 0;
  slot=i+1;
 }
 if(r->evictionDue){
  if(slot||r->evictionDue<1||e->think!=G_FreeEntity||e->nextthink!=r->evictionDue||
     level.time<r->evictionDue-1||level.previousTime>=r->evictionDue)return 0;
 }else if(!slot)return 0;
 memset(&v,0,sizeof(v));
 v.selection=cod1Drops.key;v.serial=cod1Drops.serial;v.registry=r->cwIndex;
 v.index=r->itemIndex;v.weapon=r->wp;v.model=r->model.scene;v.revision=r->modelSlot;
 v.drop.queue=slot;v.drop.definition=r->definitionHash;v.drop.serverId=r->model.serverId;
 v.drop.evictionDue=r->evictionDue;
 v.drop.clip=r->clip;v.drop.reserve=r->reserve;
 v.drop.owner=e->cod1DropOwner;v.drop.until=e->cod1DropOwnerUntil;
 memcpy(v.name,r->model.name,sizeof(r->model.name));*out=v;
 return 1;
}
static int DropReadModel(const C1DroppedRow *r,C1DropReads *prior) {
    cod1ModelResourceReference_t q=r->model,expected,result;
    char name[MAX_STRING_CHARS];
    q.operation=COD1_MODEL_RESOURCE_VALIDATE;
    expected=q;
    if(!DropFenceRead(prior,NULL))return 0;
    /* The offer covers only valid slot reads and private VALIDATE requests.
     * Defer to the ordinary full reader for any other input. */
    if(q.version!=COD1_MODEL_RESOURCE_REFERENCE_VERSION || q.bytes!=sizeof(q) ||
       q.reserved || !q.scene || q.slot<1 || q.slot>COD1_PRECACHE_MODELS ||
       !memchr(q.name,0,sizeof(q.name)) || !q.name[0]) {DropActorReadEnd();if(prior)*prior=(C1DropReads){0};prior=NULL;}
    if(prior)prior->adjacent=NULL;
    if(trap_Cod1ModelResourceReference(&q,&result)!=1 || !DropFenceRead(prior,NULL) ||
       memcmp(&q,&expected,sizeof(q)) || memcmp(&result,&expected,sizeof(result)))return 0;
    if(r->modelSlot<=0 || r->modelSlot>=MAX_MODELS) {DropActorReadEnd();if(prior)*prior=(C1DropReads){0};prior=NULL;}
    if(prior)prior->adjacent=NULL;
    trap_GetConfigstring(CS_MODELS+r->modelSlot,name,sizeof(name));
    return DropFenceRead(prior,NULL) && !strcmp(name,r->model.name);
}
static int DropModelCurrent(const C1DroppedRow *r) {
    return DropReadModel(r,NULL);
}
static void DropApply(C1DroppedRow*r,const c1dfState*s){gentity_t*e=g_entities+r->ref.slot;r->state=*s;e->s.pos.trType=DropKind(s->kind);e->s.pos.trTime=s->time;e->s.pos.trDuration=0;memcpy(e->s.pos.trBase,s->base,12);memcpy(e->s.pos.trDelta,s->delta,12);memcpy(e->r.currentOrigin,s->origin,12);memcpy(e->s.origin,s->origin,12);e->s.apos.trType=DropKind(s->angularKind);e->s.apos.trTime=s->angularTime;e->s.apos.trDuration=0;memcpy(e->s.apos.trBase,s->angularBase,12);memcpy(e->s.apos.trDelta,s->angularDelta,12);memcpy(e->r.currentAngles,s->angles,12);memcpy(e->s.angles,s->angles,12);e->s.groundEntityNum=DropPortId(s->ground);cod1DropCall.before=*e;}
/* Only Spawn can supply an adjacent CAR proof. Queue staging
 * writes the new entity and GAME's own drop rows, never a weapon definition
 * or the private table. Keep the full Actor, queue, body and owner checks.
 * Physics calls DropLink without a proof. No proof crosses LinkEntity. */
static int DropLinkRead(C1DroppedRow *r,const c1dfState *s,C1DropReads *prior){
    gentity_t after;
    if(!DropFenceRead(prior,NULL)||!DropBody(r))return 0;
    DropApply(r,s);
    if(prior)*prior=(C1DropReads){0};
    trap_LinkEntity(g_entities+r->ref.slot);
    if(!G_Cod1EntitySameAllocation(&r->ref))return 0;
    after=g_entities[r->ref.slot];
    after.r.linked=cod1DropCall.before.r.linked;
    after.r.linkcount=cod1DropCall.before.r.linkcount;
    memcpy(after.r.absmin,cod1DropCall.before.r.absmin,12);
    memcpy(after.r.absmax,cod1DropCall.before.r.absmax,12);
    if(memcmp(&after,&cod1DropCall.before,sizeof(after)))return 0;
    cod1DropCall.before=g_entities[r->ref.slot];
    /* Revalidate all bytes after the import. The next model entry
     * immediately follows these checks and a private DropBody read. */
    return DropFenceRead(prior,NULL)&&DropBody(r)&&g_entities[r->ref.slot].r.linked;
}
static int DropLink(void *u,const c1dfState *s){return DropLinkRead(u,s,NULL);}
static int DropTrace(void*u,int capsule,const float start[3],const float mins[3],const float maxs[3],const float end[3],int pass,unsigned mask,c1dfTrace*out){cod1SpatialTraceQuery_t q;trace_t tr;int id=DropPortId(pass),status;(void)u;if(!capsule||id<0||!DropFence(NULL))return 0;memset(&q,0,sizeof(q));q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);memcpy(q.start,start,12);memcpy(q.end,end,12);memcpy(q.mins,mins,12);memcpy(q.maxs,maxs,12);q.passEntity[0]=id;q.passEntity[1]=ENTITYNUM_NONE;q.contentsMask=mask;status=trap_Cod1SpatialCapsuleTrace(&q,&tr);if(status!=COD1_SPATIAL_OK||!DropFence(NULL)||!isfinite(tr.fraction)||tr.fraction<0||tr.fraction>1||!LiveItemFinite(tr.endpos)||!LiveItemFinite(tr.plane.normal)||DropNativeId(tr.entityNum)<0)return 0;out->fraction=tr.fraction;memcpy(out->end,tr.endpos,12);memcpy(out->normal,tr.plane.normal,12);out->ground=DropNativeId(tr.entityNum);out->startsolid=tr.startsolid?1:0;return 1;}
static int DropContents(void*u,const float p[3],int pass,unsigned mask,int*out){int result;(void)u;if(pass!=-1||mask!=0x80000000u||!DropFence(NULL))return 0;result=trap_PointContents(p,-1);if(!DropFence(NULL))return 0;*out=(uint32_t)result&mask;return 1;}
static int DropRemove(void*u,c1dfState*s){C1DroppedRow*r=u;GscEntityRef ref=r->ref;if(!DropFence(NULL)||!DropBody(r))return 0;cod1DropCall.hasItem=0;G_FreeEntity(g_entities+ref.slot);if(G_Cod1EntitySameAllocation(&ref))return 0;memset(r,0,sizeof(*r));s->alive=0;return DropFence(NULL);}
static int DropThink(void*u,c1dfState*s){C1DroppedRow*r=u;gentity_t*e;if(!DropFence(NULL)||!DropBody(r))return 0;e=g_entities+r->ref.slot;if(e->nextthink>0&&e->nextthink<=level.time){if(e->think!=G_FreeEntity)return 0;return DropRemove(u,s);}return 1;}
static int DropRandom(void*u,int*out){(void)u;if(!DropFence(NULL))return 0;*out=rand();return *out>=0&&*out<=32767&&DropFence(NULL);}
static void DropQuarantine(C1DroppedRow*r){GscEntityRef ref=r->ref;r->broken=1;if(G_Cod1EntitySameAllocation(&ref)){gentity_t*e=g_entities+ref.slot;e->r.contents=0;e->r.svFlags|=SVF_NOCLIENT;e->flags|=FL_NODRAW;e->s.eFlags|=EF_NODRAW;e->touch=NULL;e->think=NULL;e->nextthink=0;trap_UnlinkEntity(e);}G_Printf("[R233 DROP] owned item refused/quarantined slot%u generation%u\n",ref.slot,ref.generation);}
int G_Cod1DroppedItemFrame(gentity_t*e){GscEntityRef ref;C1DroppedRow*r;c1dfServices h;int ok;if(!e||!G_Cod1EntityCapture(e,&ref)||ref.slot>=MAX_GENTITIES)return 0;
 /* A stationary exchange has no timer and cannot enter RTCW item physics. */
 if(LiveItemRefEqual(&ref,&cod1Exchanges[ref.slot].ref))return 1;
 r=cod1Drops.rows+ref.slot;if(!LiveItemRefEqual(&ref,&r->ref))return 0;if(r->broken)return 1;if(r->touching){r->touching=-1;return 1;}if(!DropBody(r)||!DropBegin(&ref)){DropQuarantine(r);return 1;}memset(&h,0,sizeof(h));h.user=r;h.current=DropFence;h.trace=DropTrace;h.link=DropLink;h.think=DropThink;h.contents=DropContents;h.remove=DropRemove;h.draw_random=DropRandom;cod1DropCall.state=r->state;ok=DropModelCurrent(r)&&C1DF_Run(&cod1DropCall.state,level.time,level.previousTime,&h);if(ok&&cod1DropCall.state.alive){ok=DropFence(NULL)&&DropBody(r);if(ok){DropApply(r,&cod1DropCall.state);ok=DropFence(NULL)&&DropBody(r);}}if(!ok&&LiveItemRefEqual(&ref,&r->ref))DropQuarantine(r);DropEnd();return 1;}
/* Direct ownership check for the current navigation snapshot. No VM,
 * registration or drop queue mutation while the world is borrowed. */
int G_Cod1MapDroppedWeapon(const GscEntityRef*ref){
    const C1DroppedRow*r;
    if(!ref||!ref->epoch||ref->slot>=MAX_GENTITIES)return 0;
    if(LiveItemRefEqual(ref,&cod1Exchanges[ref->slot].ref))
        return ExchangeBody(cod1Exchanges+ref->slot);
    if(!DropMap()||ref->epoch!=cod1Drops.epoch)return 0;
    r=cod1Drops.rows+ref->slot;
    return LiveItemRefEqual(ref,&r->ref)&&DropBody(r);
}
int G_Cod1DroppedItemRead(const GscEntityRef*input,c1dfState*out,char*error,size_t cap){GscEntityRef ref;C1DroppedRow*r;int ok=0;if(!input||!out||!DropBuffers(input,sizeof(*input),out,sizeof(*out),error,cap))return 0;ref=*input;if(ref.slot>=MAX_GENTITIES||!LiveItemRefEqual(&ref,&cod1Drops.rows[ref.slot].ref)||!DropBody(cod1Drops.rows+ref.slot)||!DropBegin(&ref))return 0;r=cod1Drops.rows+ref.slot;if(DropModelCurrent(r)&&!memcmp(input,&ref,sizeof(ref))&&DropBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)&&DropFence(NULL)){*out=r->state;ok=1;}DropEnd();return ok;}
static void DropOwnRegistry(int selected,int typed) {
    cod1DropPublication_t *owner=&cod1DropCall.owner;
    owner->epoch=cod1DropCall.epoch;owner->key=cod1DropCall.key;
    owner->serial=cod1DropCall.serial;owner->selected=selected;
    owner->table=&cod1DropTable;owner->typed=typed;
    cod1DropCall.publication=owner;
}
static int DropReadRegistration(int cap,cod1WeaponRegistrationRow_t *row,char *error,
    size_t size,C1DropReads *prior,int prepared) {
    int native=0,paired=prepared&&G_Cod1DropRegistrationReadsActive();
    if(!CAR_Build(&cod1DropTable) || !DropFenceRead(NULL,&native))return 0;
    if(native && paired && G_Cod1DropRegistrationReadsActive()) {
        DropOwnRegistry(cap,1);
        if(!G_Cod1ReadDropWeaponRegistration(row,error,size))return 0;
    } else {
        DropActorReadEnd();
        if(!G_Cod1ReadLegacyDropRegistration(&cod1DropTable,cap,row,error,size,DropFence))return 0;
        DropOwnRegistry(cap,0);
    }
    cod1DropCall.registered=1;
    return DropFenceRead(prior,NULL);
}
/* Non-scripted local worlds do not have a GSC item transaction. They
 * must acquire the same world model, resource lease and CS_MODELS slot,
 * then use the normal moving-item queue. The mode cannot change on a
 * running queue, and a failed session registration never retries here. */
int G_Cod1DroppedItemsSelectWorld(uint64_t key,int(*current)(void*),void *user) {
    if (!G_Cod1DroppedItemsSelect(key,current,user)) return 0;
    cod1Drops.world=1;
    return 1;
}

static int DropWorldModel(int weapon,C1DroppedRow *row) {
    cod1ItemDescriptor_t descriptor;
    cod1ModelPrecache_t request={0},expected;
    cod1ModelResourceReference_t lookup={0},before,model;
    const char *path=NULL;
    int slot;
    if (!cod1Drops.world || !DropFence(NULL)) return 0;
    if (!CAR_Build(&cod1DropTable) || !DropFence(NULL) ||
        weapon<0 || weapon>=cod1DropTable.weaponCount) return 0;
    DropOwnRegistry(weapon+1,0);
    cod1DropCall.registered=1;
    if (!DropFence(NULL) || !CI_Descriptor(weapon+1,&descriptor) ||
        descriptor.type!=1 || descriptor.weapon_index!=weapon ||
        !descriptor.model_present[0] || !descriptor.models[0][0] ||
        strlen(descriptor.classname)>=sizeof(row->classname) ||
        strlen(descriptor.models[0])>=sizeof(request.name)) return 0;
    request.version=COD1_PRECACHE_VERSION;
    request.bytes=sizeof(request);
    strcpy(request.name,descriptor.models[0]);
    expected=request;
    slot=trap_Cod1ModelPrecache(&request);
    if (!DropFence(NULL) || slot<1 || slot>COD1_PRECACHE_MODELS ||
        memcmp(&request,&expected,sizeof(request))) return 0;
    lookup.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;
    lookup.bytes=sizeof(lookup);
    lookup.operation=COD1_MODEL_RESOURCE_QUERY;
    lookup.slot=(uint32_t)slot;
    strcpy(lookup.name,request.name);
    before=lookup;
    if (trap_Cod1ModelResourceReference(&lookup,&model)!=1 || !DropFence(NULL) ||
        memcmp(&lookup,&before,sizeof(lookup)) ||
        model.version!=lookup.version || model.bytes!=sizeof(model) ||
        model.operation!=lookup.operation || model.reserved || !model.scene ||
        model.slot!=lookup.slot || !memchr(model.name,0,sizeof(model.name)) ||
        strcmp(model.name,request.name)) return 0;
    row->modelSlot=G_Cod1ScriptModelResolve(request.name,&path);
    if (!DropFence(NULL) || row->modelSlot<=0 || row->modelSlot>=MAX_MODELS ||
        !path || strcmp(path,request.name)) return 0;
    row->model=model;
    strcpy(row->classname,descriptor.classname);
    return 1;
}

static int DropResolveModel(int weapon,C1DroppedRow *row,char *error,size_t cap,
    C1DropReads *prior,int prepared) {
    cod1WeaponRegistrationRow_t selected={0};
    const cod1WeaponRegistrationRow_t *registered=&selected;
    if (cod1Drops.world) {DropActorReadEnd();return DropWorldModel(weapon,row);}
    if (!DropReadRegistration(weapon+1,&selected,error,cap,prior,prepared) ||
        weapon>=cod1DropTable.weaponCount) return 0;
    if (!registered->descriptor.model_present[0] || !registered->descriptor.models[0][0] ||
        strlen(registered->descriptor.classname)>=sizeof(row->classname) ||
        registered->models[0].configstringSlot<=0 || registered->models[0].configstringSlot>=MAX_MODELS) return 0;
    row->model=registered->models[0].resource;
    row->modelSlot=registered->models[0].configstringSlot;
    strcpy(row->classname,registered->descriptor.classname);
    return 1;
}

int G_Cod1DroppedItemSpawn(const cod1DroppedItemRequest_t*input,GscEntityRef*out,char*error,size_t cap){cod1DroppedItemRequest_t q;GscEntityRef ref={0};C1DroppedRow staged,*row=NULL;gentity_t*e=NULL;c1dqEntry queue[32];c1dqPlan plan;int i,j,wp=-1,item=-1,ok=0,prepared=0;const cwDef_t*def;
 if(!input||!out||!DropBuffers(input,sizeof(*input),out,sizeof(*out),error,cap))return 0;q=*input;if(q.cwIndex<0||q.cwIndex>=CW_Count()||(q.angular!=0&&q.angular!=1)||q.reserve< -1||q.clip< -1||!LiveItemFinite(q.origin)||!LiveItemFinite(q.angles)||!LiveItemFinite(q.velocity)||!LiveItemFinite(q.angularDelta)||!DropBeginRead(NULL,&prepared))return 0;cod1DropCall.source=input;cod1DropCall.request=q;memset(&staged,0,sizeof(staged));
 C1DropReads prior={0};
 if(!DropResolveModel(q.cwIndex,&staged,error,cap,&prior,prepared))goto done;
 def=CW_Get(q.cwIndex);if(!def)goto done;
 for(i=1;i<WP_NUM_WEAPONS;i++)if(CW_WeaponRoot(i)==CW_FamilyRoot(q.cwIndex)){if(wp!=-1)goto done;wp=i;}if(wp<1||q.clip>(int)CW_Number(def,"clipSize")||q.reserve>(int)CW_Number(def,"maxAmmo"))goto done;
 for(i=1;i<bg_numItems;i++)if(bg_itemlist[i].giType==IT_WEAPON&&bg_itemlist[i].giTag==wp){if(item!=-1)goto done;item=i;}if(item<1||item>=MAX_ITEMS)goto done;
 staged.itemIndex=item;staged.wp=wp;staged.cwIndex=q.cwIndex;staged.definitionHash=def->hash;staged.reserve=q.reserve;staged.clip=q.clip;if(!DropReadModel(&staged,&prior))goto done;
 if(!G_Cod1EntityCapture(g_entities,&cod1DropCall.player))goto done;memcpy(cod1DropCall.playerOrigin,g_entities[0].r.currentOrigin,12);memcpy(cod1DropCall.queueRefs,cod1Drops.queue,sizeof(cod1Drops.queue));memset(queue,0,sizeof(queue));for(i=0;i<32;i++){GscEntityRef old=cod1Drops.queue[i];if(!old.epoch)continue;queue[i].entity=old.slot;queue[i].inuse=G_Cod1EntitySameAllocation(&old)?1:0;cod1DropCall.queueAlive[i]=queue[i].inuse;if(queue[i].inuse){memcpy(queue[i].origin,g_entities[old.slot].r.currentOrigin,12);memcpy(cod1DropCall.queueOrigins[i],queue[i].origin,12);}}cod1DropCall.queuePinned=1;if(!g_entities[0].inuse||!C1DQ_Plan(queue,g_entities[0].r.currentOrigin,level.time,&plan)||!DropCloseRead(&prior)||level.num_entities>ENTITYNUM_MAX_NORMAL||(level.num_entities==ENTITYNUM_MAX_NORMAL&&!G_EntitiesFree()))goto done;
 /* G_Spawn may reenter. Discard the model-read proof, then require a fresh
  * full check before touching a queue slot. Only the CAR proof can be shared
  * through the following private writes up to the initial link. */
 prior=(C1DropReads){0};
 DropActorReadEnd();
 e=G_Spawn();
 if(!G_Cod1EntityCapture(e,&ref))goto done;
 if(level.num_entities!=cod1DropCall.count&&
    (ref.slot!=(unsigned)cod1DropCall.count||level.num_entities!=cod1DropCall.count+1))goto done;
 cod1DropCall.count=level.num_entities;cod1DropCall.hasItem=1;
 cod1DropCall.ref=ref;cod1DropCall.before=*e;
 if(!DropFenceRead(&prior,NULL)||e->client||e->r.bmodel||e->neverFree||cod1ActorByEntity[ref.slot])goto done;
 if(plan.evictEntity){
  GscEntityRef old=cod1Drops.queue[plan.slot];
  if(!G_Cod1EntitySameAllocation(&old)||!LiveItemRefEqual(&old,&cod1Drops.rows[old.slot].ref)||
     cod1Drops.rows[old.slot].evictionDue||!DropBody(cod1Drops.rows+old.slot))goto done;
  g_entities[old.slot].think=G_FreeEntity;g_entities[old.slot].nextthink=plan.nextThink;
  cod1Drops.rows[old.slot].evictionDue=plan.nextThink;
 }
 cod1DropCall.queuePinned=0;row=cod1Drops.rows+ref.slot;*row=staged;row->ref=ref;row->state.alive=1;row->state.kind=5;row->state.ground=0;row->state.time=level.time;row->state.angularKind=q.angular?2:0;row->state.angularTime=q.angular?level.time:0;row->state.number=ref.slot;row->state.owner=2047;row->state.flags=16;row->state.weapon=1;for(j=0;j<3;j++){row->state.base[j]=row->state.origin[j]=q.origin[j];row->state.delta[j]=q.velocity[j];row->state.angles[j]=row->state.angularBase[j]=q.angles[j];row->state.angularDelta[j]=q.angular?q.angularDelta[j]:0;row->state.mins[j]=-C1DM_RADIUS;row->state.maxs[j]=C1DM_RADIUS;}
 e->classname=row->classname;e->item=bg_itemlist+item;e->s.eType=ET_ITEM;e->s.modelindex=item;e->s.modelindex2=row->modelSlot;e->s.otherEntityNum2=1;e->s.eFlags&=~(EF_NODRAW|EF_SPINNING);e->flags=FL_DROPPED_ITEM;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;e->r.contents=CONTENTS_TRIGGER|CONTENTS_ITEM;e->r.ownerNum=ENTITYNUM_NONE;memcpy(e->r.mins,row->state.mins,12);memcpy(e->r.maxs,row->state.maxs,12);e->touch=Touch_Item_Auto;e->use=NULL;e->think=NULL;e->nextthink=0;e->physicsObject=qfalse;e->physicsBounce=0;e->cod1DroppedAmmo=qtrue;e->count=q.reserve;e->cod1DropClip=q.clip<0?0:q.clip;e->cod1DropReserve=q.reserve<0?0:q.reserve;e->cod1DropOwner=ENTITYNUM_NONE;e->cod1DropOwnerUntil=0;e->active=qtrue;DropApply(row,&row->state);cod1Drops.queue[plan.slot]=ref;
 if(!DropBody(row)||!DropLinkRead(row,&row->state,&prior)||
    !DropReadModel(row,&prior)||!DropCloseRead(&prior)||
    !DropBuffers(input,sizeof(*input),out,sizeof(*out),error,cap))goto done;
 *out=ref;ok=1;
 done:if(!ok&&ref.epoch&&G_Cod1EntitySameAllocation(&ref)){cod1DropCall.hasItem=0;G_FreeEntity(g_entities+ref.slot);if(row&&LiveItemRefEqual(&row->ref,&ref))memset(row,0,sizeof(*row));}DropEnd();return ok;
}

/* Unmarked map weapons use the ordinary pickup path. A marked CoD SP
 * drop must belong to this allocation's drop queue or exchange. */
static int DropUnownedPickup(const gentity_t *e){
 return e && (e->cod1DroppedAmmo||(e->flags&FL_DROPPED_ITEM)) && e->item &&
        e->item->giType==IT_WEAPON && g_gametype.integer==GT_SINGLE_PLAYER &&
        G_Cod1MapEntities() ? -1 : 0;
}
int G_Cod1DroppedItemPickupOwner(gentity_t*e,GscEntityRef*out){GscEntityRef ref;C1DroppedRow*r;if(!e||!out||!DropBuffers(NULL,0,out,sizeof(*out),NULL,0))return 0;
 if(!G_Cod1EntityCapture(e,&ref)||ref.slot>=MAX_GENTITIES)return DropUnownedPickup(e);
 if(LiveItemRefEqual(&ref,&cod1Exchanges[ref.slot].ref)){
  if(!LiveItemRefEqual(&ref,&cod1DropPickup.item)||!DropPickupPlayer(1)||
     !ExchangeBody(cod1Exchanges+ref.slot))return -1;
  *out=ref;return 1;
 }
 r=cod1Drops.rows+ref.slot;
 if(!LiveItemRefEqual(&ref,&r->ref))return DropUnownedPickup(e);
 if(r->touching!=1||!DropBody(r))return -1;*out=ref;return 1;}
int G_Cod1DroppedItemPickupBegin(gentity_t*e,gentity_t*player,GscEntityRef*out){GscEntityRef ref,p;C1DroppedRow*r;int ok=0;if(!e||!out||!DropBuffers(NULL,0,out,sizeof(*out),NULL,0))return 0;
 if(!G_Cod1EntityCapture(e,&ref)||ref.slot>=MAX_GENTITIES)return DropUnownedPickup(e);
 r=cod1Drops.rows+ref.slot;
 int exchange=LiveItemRefEqual(&ref,&cod1Exchanges[ref.slot].ref);
 if(!exchange&&!LiveItemRefEqual(&ref,&r->ref))return DropUnownedPickup(e);
 if(DropActorBusy())return -1;if(cod1DropPickup.active){cod1DropPickup.cancelled=1;return -1;}if(!exchange&&r->touching){r->touching=-1;return -1;}
 if((exchange?!ExchangeBody(cod1Exchanges+ref.slot):!DropBody(r))||!G_Cod1EntityCapture(player,&p)||p.slot>=MAX_CLIENTS||p.slot>=(unsigned)level.maxclients||!level.clients||player->client!=level.clients+p.slot||player->client->ps.aiChar)return -1;
 memset(&cod1DropPickup,0,sizeof(cod1DropPickup));cod1DropPickup.active=1;cod1DropPickup.item=ref;cod1DropPickup.player=p;cod1DropPickup.body=*player;cod1DropPickup.client=*player->client;
 if(exchange){*out=ref;return 1;}
 r->touching=1;
 if(DropBegin(&ref)){ok=DropPickupPlayer(1)&&DropModelCurrent(r)&&DropFence(NULL)&&r->touching==1&&DropPickupPlayer(1);DropEnd();}if(!ok){if(LiveItemRefEqual(&ref,&r->ref))r->touching=0;memset(&cod1DropPickup,0,sizeof(cod1DropPickup));return -1;}*out=ref;return 1;}
int G_Cod1DroppedItemPickupCurrent(const GscEntityRef*input){GscEntityRef ref;C1DroppedRow*r;int ok=0;if(!input||!DropBuffers(input,sizeof(*input),NULL,0,NULL,0))return 0;ref=*input;if(ref.slot>=MAX_GENTITIES||!LiveItemRefEqual(&ref,&cod1DropPickup.item)||!DropPickupPlayer(1))return 0;
 if(LiveItemRefEqual(&ref,&cod1Exchanges[ref.slot].ref))return ExchangeBody(cod1Exchanges+ref.slot);
 r=cod1Drops.rows+ref.slot;if(!LiveItemRefEqual(&ref,&r->ref)||r->touching!=1||!DropBody(r)||!DropBegin(&ref))return 0;ok=DropPickupPlayer(1)&&DropModelCurrent(r)&&DropFence(NULL)&&r->touching==1&&!memcmp(input,&ref,sizeof(ref))&&DropPickupPlayer(1);DropEnd();return ok;}
int G_Cod1DroppedItemPickupPlayerAlive(const GscEntityRef*input,const gentity_t*player){return input&&DropBuffers(input,sizeof(*input),NULL,0,NULL,0)&&LiveItemRefEqual(input,&cod1DropPickup.item)&&player==g_entities+cod1DropPickup.player.slot&&DropPickupPlayer(0);}
void G_Cod1DroppedItemPickupEnd(const GscEntityRef*input){GscEntityRef ref;if(!input||!DropBuffers(input,sizeof(*input),NULL,0,NULL,0))return;ref=*input;if(ref.slot<MAX_GENTITIES&&LiveItemRefEqual(&ref,&cod1Drops.rows[ref.slot].ref))cod1Drops.rows[ref.slot].touching=0;if(LiveItemRefEqual(&ref,&cod1DropPickup.item))memset(&cod1DropPickup,0,sizeof(cod1DropPickup));}
int G_Cod1DroppedItemPickupCommit(const GscEntityRef*input,int respawn){GscEntityRef ref;C1DroppedRow*r;gentity_t*e;if(!input||!DropBuffers(input,sizeof(*input),NULL,0,NULL,0))return 1;ref=*input;if(ref.slot>=MAX_GENTITIES||!G_Cod1EntitySameAllocation(&ref))return 1;r=cod1Drops.rows+ref.slot;e=g_entities+ref.slot;
 /* Acquisition is committed. No callback-current test may revive the item
  * if the Session stopped afterward. Never adopt a replacement allocation. */
 if(LiveItemRefEqual(&ref,&cod1Exchanges[ref.slot].ref)){
  C1ExchangeWeapon*x=cod1Exchanges+ref.slot;
  if(respawn!=-1||!LiveItemRefEqual(&ref,&cod1DropPickup.item)||e->client||e->r.bmodel||
     e->neverFree||cod1ActorByEntity[ref.slot]||e->s.eType!=ET_ITEM||
     e->item!=bg_itemlist+x->index||!x->classname||e->classname!=x->classname)return 1;
  G_FreeEntity(e);
  if(!G_Cod1EntitySameAllocation(&ref)&&LiveItemRefEqual(&ref,&x->ref))memset(x,0,sizeof(*x));
  return 1;
 }
 if(!LiveItemRefEqual(&ref,&r->ref)||!r->touching||e->client||e->r.bmodel||e->neverFree||cod1ActorByEntity[ref.slot]||e->s.eType!=ET_ITEM||e->item!=bg_itemlist+r->itemIndex||e->classname!=r->classname)return 1;
 if(respawn!=-1){DropQuarantine(r);return 1;}
 G_FreeEntity(e);if(G_Cod1EntitySameAllocation(&ref)){DropQuarantine(r);return 1;}if(LiveItemRefEqual(&ref,&r->ref))memset(r,0,sizeof(*r));return 1;
}

#include "g_cod1_actor_drop_factory.inc"

/* Session teardown retires only this selection's still-owned allocations.
 * New generations/Actors are never adopted. Failed exact-owner cleanup is
 * quarantined and retained until map retirement, never reported as success. */
int G_Cod1DroppedItemsStop(uint64_t key){uint64_t epoch;int i,ok=1;if(cod1DropsStopping||!key||key!=cod1Drops.key)return 0;cod1DropsStopping=1;epoch=cod1Drops.epoch;DropActorReset();cod1DropPickup.cancelled=1;if(cod1DropCall.busy)cod1DropCall.cancelled=1;cod1Drops.key=0;cod1Drops.current=NULL;cod1Drops.user=NULL;
 for(i=0;i<MAX_GENTITIES;i++){C1DroppedRow*r=cod1Drops.rows+i;GscEntityRef ref=r->ref;gentity_t*e;if(cod1Drops.epoch!=epoch){ok=0;break;}if(!ref.epoch)continue;if(!G_Cod1EntitySameAllocation(&ref)){memset(r,0,sizeof(*r));continue;}e=g_entities+ref.slot;
  if(!e->client&&!e->r.bmodel&&!e->neverFree&&!cod1ActorByEntity[ref.slot]&&e->s.eType==ET_ITEM&&e->classname==r->classname){G_FreeEntity(e);if(cod1Drops.epoch!=epoch){ok=0;break;}if(!G_Cod1EntitySameAllocation(&ref)){if(LiveItemRefEqual(&ref,&r->ref))memset(r,0,sizeof(*r));continue;}if(LiveItemRefEqual(&ref,&r->ref))DropQuarantine(r);}
  ok=0;
 }
 if(cod1Drops.epoch==epoch){memset(cod1Drops.queue,0,sizeof(cod1Drops.queue));memset(&cod1DropPickup,0,sizeof(cod1DropPickup));}cod1DropsStopping=0;return ok;
}
