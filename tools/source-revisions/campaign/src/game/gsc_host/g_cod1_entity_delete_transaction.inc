/* Death notification precedes the production G_FreeEntity. Placed actors
 * and dynamic actors retain distinct lifetime receipts. */
typedef struct { GscEntityRef entity;int attempted,notified,retired; } Cod1DeleteAttempt;
/* Script delete may follow conversion to a body during a wait. The
 * retired actor index may have been reassigned. Pin the body itself. */
typedef struct {
    cod1ActorLease_t lease;
    uint64_t generation,identity,tree,record,model,topology,registration,frame;
    unsigned slot,names;
    int tick,gameFrame,placed;
} Cod1DeleteBody;
static int DeleteBodyCapture(const GscEntityRef*,Cod1DeleteBody*);
static int DeleteBodyCurrent(const GscEntityRef*,const Cod1DeleteBody*,int);
static int DeleteBodyRetired(const GscEntityRef*,const Cod1DeleteBody*);
static Cod1DeleteAttempt cod1DeleteAttempts[MAX_GENTITIES];
static cod1ActorDeleteOwnerHooks_t cod1DeleteOwnerHooks;
static uint64_t cod1DeleteOwnerEpoch;
static void DeleteTransactionOwnerReset(void) {
    if(cod1EntityDeleteBusy)cod1EntityDeleteCancelled=1;
    RuntimeActorDeleteReset();
    memset(&cod1DeleteOwnerHooks,0,sizeof(cod1DeleteOwnerHooks));cod1DeleteOwnerEpoch=0;
}
static const cod1ActorDeleteOwnerHooks_t jumperRetireHooks;
static const cod1ActorDeleteOwnerHooks_t factoryRetireHooks;
static const char*FactoryRetireProblem(const GscEntityRef *,const cod1ActorLease_t *);
static int FactoryRetireEntry(const GscEntityRef *,const cod1ActorLease_t *);
static int FactoryRetireQuiesce(const GscEntityRef *,const cod1ActorLease_t *,int(*)(void*),void *);
enum { DELETE_FACTORY_ACTOR=5 };
static int DeleteTransactionOwnerCurrent(uint64_t epoch,const cod1ActorDeleteOwnerHooks_t *owner) {
    if(!memcmp(owner,&jumperRetireHooks,sizeof(*owner))||!memcmp(owner,&factoryRetireHooks,sizeof(*owner)))
        return epoch&&epoch==G_Cod1EntityMapEpoch();
    return epoch&&epoch==G_Cod1EntityMapEpoch()&&epoch==cod1DeleteOwnerEpoch&&
        !memcmp(owner,&cod1DeleteOwnerHooks,sizeof(*owner));
}
#include "g_cod1_entity_delete_item.inc"
/* A bound brush is a structural child. A vehicle's spawned gun uses
 * the same detach before spatial unlink. Pin the owner, tag and both
 * sides of the splice while the original linked body is still live. */
typedef struct {
    GscEntityRef first,prior,following;
    unsigned count;
} Cod1TriggerSiblings;
typedef struct {
    C1EntityLink edge;
    C1LinkTag tag;
    Cod1TriggerSiblings siblings;
    uint64_t factoryGun;
} Cod1DeleteTriggerLink;
/* Report the surviving list, omitting only this child. The predecessor
 * of edge->next (or the tail) is identical before and after the splice. */
static int DeleteTriggerSiblings(const GscEntityRef *ref,const C1EntityLink *edge,
                                 int attached,Cod1TriggerSiblings *out){
    const GscEntityRef *parent=&edge->parent;
    GscEntityRef previous={0};
    unsigned key,n=0,found=0;
    memset(out,0,sizeof(*out));
    if(parent->slot>=MAX_GENTITIES||parent->slot==ref->slot||parent->epoch!=ref->epoch||
       !G_Cod1EntitySameAllocation(parent)||!EntityLinkSame(parent,cod1EntityLinkParents+parent->slot))return 0;
    for(key=cod1EntityLinkHeads[parent->slot];key;key=cod1EntityLinks[key-1].next){
        const C1EntityLink *child;
        if(key>MAX_GENTITIES||++n>MAX_GENTITIES)return 0;
        child=cod1EntityLinks+key-1;
        if(child->owner.slot!=key-1||!EntityLinkSame(parent,&child->parent)||
           !G_Cod1EntitySameAllocation(&child->owner))return 0;
        if(key==ref->slot+1){if(!attached||found)return 0;found=1;continue;}
        if(!out->count)out->first=child->owner;
        ++out->count;
        if(key==edge->next){out->prior=previous;out->following=child->owner;}
        previous=child->owner;
    }
    if(!edge->next)out->prior=previous;
    return found==(unsigned)attached&&(!edge->next||out->following.epoch);
}
static int DeleteTriggerCapture(const GscEntityRef *ref,Cod1DeleteTriggerLink *out){
    C1EntityLink *edge=&out->edge;
    memset(out,0,sizeof(*out));
    if(!ref||ref->slot>=MAX_GENTITIES||cod1EntityLinkBusy||!G_Cod1EntitySameAllocation(ref))return 0;
    if(G_Cod1TurretFactoryOwns(ref)){
        out->factoryGun=G_Cod1TurretFactoryNavigation(ref);
        if(!out->factoryGun||!EntityDeleteOwnerAllowed(ref)||cod1EntityLinkHeads[ref->slot]||
           cod1EntityLinkParents[ref->slot].epoch)return 0;
    }
    memcpy(edge,cod1EntityLinks+ref->slot,sizeof(*edge));
    if(!edge->owner.epoch)return !edge->parent.epoch&&!edge->triggerKind&&!edge->named&&!edge->next;
    if((out->factoryGun?(!EntityLinkSame(ref,&edge->owner)||edge->triggerKind||edge->triggerDue):
        !G_Cod1TriggerLinkEnabled(ref))||edge->actorSerial||edge->brushIndex||
       edge->placed||edge->suspendedHealth)return 0;
    if(!edge->parent.epoch)return !edge->named&&!edge->next;
    if(!EntityLinkCapable(ref)||!C1EL_Finite(edge->local,12)||
       !DeleteTriggerSiblings(ref,edge,1,&out->siblings))return 0;
    if(edge->named){
        memcpy(&out->tag,cod1LinkTags+ref->slot,sizeof(out->tag));
        if(edge->named!=1||out->tag.index<0||!memchr(out->tag.name,0,sizeof(out->tag.name))||
           !EntityLinkModelCurrent(&edge->parent,&out->tag))return 0;
    }
    return 1;
}
static int DeleteTriggerBefore(const GscEntityRef *ref,const Cod1DeleteTriggerLink *snap){
    Cod1DeleteTriggerLink now;
    return DeleteTriggerCapture(ref,&now)&&!memcmp(&now,snap,sizeof(now));
}
static int DeleteTriggerDetached(const GscEntityRef *ref,const Cod1DeleteTriggerLink *snap){
    static const C1EntityLink emptyEdge={0};
    static const C1LinkTag emptyTag={0};
    Cod1TriggerSiblings now;
    if(!ref||ref->slot>=MAX_GENTITIES||cod1EntityLinkBusy||
       memcmp(cod1EntityLinks+ref->slot,&emptyEdge,sizeof(emptyEdge))||
       cod1EntityLinkParents[ref->slot].epoch||cod1EntityLinkHeads[ref->slot])return 0;
    if(!snap->edge.parent.epoch)return 1;
    return DeleteTriggerSiblings(ref,&snap->edge,0,&now)&&!memcmp(&now,&snap->siblings,sizeof(now))&&
        (!snap->edge.named||(!memcmp(cod1LinkTags+ref->slot,&emptyTag,sizeof(emptyTag))&&
          EntityLinkModelCurrent(&snap->edge.parent,&snap->tag)));
}
static struct {
    int active,checking,isActor,hostTime,runtimeActor,stage;
    int scriptItem,trigger,scriptHealth,placedWeapon;
    Cod1DeleteTriggerLink triggerLink;
    Cod1DeleteBody body;
    uint64_t spawnerIntake,factoryGun;
    Cod1DeleteItem item;GscEntityRef entity;cod1ActorLease_t lease;
    gentity_t runtimeBody;cod1ActorRecord_t runtimeOwner;
    const GscDeleteTransactionRequest *input;const GscDeleteTransactionServices *services;
    GscDeleteTransactionRequest request;GscDeleteTransactionServices api;
    cod1ActorDeleteOwnerHooks_t owner;
} cod1DeleteFreeFence;
/* Predict the same stationary publication as EntityLinkDetachChecked.
 * Keep r.linked for the original trigger predicate. The ordinary guard
 * subtracts spatial unlink only when comparing with the live body. */
static void DeleteTriggerFence(const gentity_t *before,const Cod1DeleteTriggerLink *snap){
    gentity_t *expected=&cod1DeleteFreeFence.runtimeBody;
    cod1DeleteFreeFence.trigger=1;
    cod1DeleteFreeFence.factoryGun=snap->factoryGun;
    cod1DeleteFreeFence.triggerLink=*snap;
    memcpy(expected,before,sizeof(*expected));
    if(snap->edge.parent.epoch)
        EntityLinkPose(expected,before->r.currentOrigin,before->r.currentAngles,0);
}
/* A hidden BSP spawner is a class-0 script owner. Its registry intake
 * belongs to this allocation only. Completed factory Actors have their own
 * leases, and deleting the source must neither visit nor free them. */
static int ActorFactoryBorrowsSpawner(const GscEntityRef *);
static int DeleteSpawnerCurrent(const GscEntityRef *ref,uint64_t intake){
    const gentity_t *e;
    if(!intake||!EntityDeleteOwnerAllowed(ref)||G_Cod1SpawnerIntakeIdentity(ref)!=intake||
       !G_Cod1AiDomainCanDeleteSpawner(ref,intake)||
       ActorFactoryBorrowsSpawner(ref)||G_Cod1ItemLifecycleOwns(ref))return 0;
    e=g_entities+ref->slot;
    return !e->item&&!e->takedamage&&!e->think&&!e->nextthink&&!e->touch&&!e->use;
}
/* Compare with the exact predicted body and recheck the original trigger
 * contract, including its model, actor ownership and callbacks. */
static int DeleteTransactionOrdinaryCurrent(const GscEntityRef *entity) {
    gentity_t expected;
    if(cod1DeleteFreeFence.spawnerIntake)
        return cod1DeleteFreeFence.stage>=0&&cod1DeleteFreeFence.stage<2&&
            DeleteSpawnerCurrent(entity,cod1DeleteFreeFence.spawnerIntake)&&
            !memcmp(&cod1DeleteFreeFence.runtimeBody,&g_entities[entity->slot],sizeof(gentity_t));
    if(cod1DeleteFreeFence.scriptHealth||cod1DeleteFreeFence.placedWeapon)
        return cod1DeleteFreeFence.stage>=0&&cod1DeleteFreeFence.stage<2&&
            EntityDeleteOwnerAllowed(entity)&&
            (cod1DeleteFreeFence.scriptHealth?
             G_Cod1ScriptHealthUnlinked(entity,&cod1DeleteFreeFence.runtimeBody):
             G_Cod1PathWeaponUnlinked(entity,&cod1DeleteFreeFence.runtimeBody));
    if(!cod1DeleteFreeFence.trigger)return EntityDeleteEligible(entity);
    if(!EntityDeleteOwnerAllowed(entity))return 0;
    memcpy(&expected,&cod1DeleteFreeFence.runtimeBody,sizeof(expected));
    expected.r.linked=qfalse;
    return !memcmp(&expected,&g_entities[entity->slot],sizeof(expected))&&
        (cod1DeleteFreeFence.factoryGun?
         G_Cod1TurretFactoryDeleteStage(entity,cod1DeleteFreeFence.factoryGun,cod1DeleteFreeFence.stage):
         EntityDeleteTriggerEligible(entity,&cod1DeleteFreeFence.runtimeBody));
}
static int DeleteTransactionOrdinaryGuard(const GscEntityRef *entity,int commit){
    if(!DeleteTransactionOrdinaryCurrent(entity))return 0;
    if(cod1DeleteFreeFence.trigger&&(cod1DeleteFreeFence.stage<0||cod1DeleteFreeFence.stage>=2||
       !DeleteTriggerDetached(entity,&cod1DeleteFreeFence.triggerLink)))return 0;
    if(commit&&(cod1DeleteFreeFence.spawnerIntake||cod1DeleteFreeFence.trigger||
                cod1DeleteFreeFence.scriptHealth||cod1DeleteFreeFence.placedWeapon))++cod1DeleteFreeFence.stage;
    return 1;
}
static int DeleteTransactionTopology(const GscEntityRef *,const cod1ActorLease_t *);
static int FactoryRetireTopology(const GscEntityRef *,const cod1ActorLease_t *);
static int DeleteFreeTopology(const cod1ActorDeleteOwnerHooks_t *owner,
                              const GscEntityRef *ref,const cod1ActorLease_t *lease) {
    return owner->candidate==factoryRetireHooks.candidate?
        FactoryRetireTopology(ref,lease):DeleteTransactionTopology(ref,lease);
}
static int DeleteBodyGuard(const GscEntityRef*entity){
    return cod1DeleteFreeFence.stage>=0&&cod1DeleteFreeFence.stage<2&&
        DeleteBodyCurrent(entity,&cod1DeleteFreeFence.body,0)&&
        !memcmp(&cod1DeleteFreeFence.runtimeBody,&g_entities[entity->slot],sizeof(gentity_t));
}
static int DeleteTransactionFreeGuard(const GscEntityRef *entity) {
    gentity_t before;cod1ActorRecord_t actor,expected;int live,result;
    if(!cod1DeleteFreeFence.active||!ActorRefEqual(entity,&cod1DeleteFreeFence.entity))return 1;
    if(cod1DeleteFreeFence.checking){cod1EntityDeleteCancelled=1;return 0;}
    if(cod1EntityDeleteCancelled||G_Cod1EntityMapEpoch()!=entity->epoch||
       level.time!=cod1DeleteFreeFence.hostTime||level.spawning||level.restarted||
       !G_Cod1EntitySameAllocation(entity)||
       memcmp(cod1DeleteFreeFence.input,&cod1DeleteFreeFence.request,sizeof(cod1DeleteFreeFence.request))||
       memcmp(cod1DeleteFreeFence.services,&cod1DeleteFreeFence.api,sizeof(cod1DeleteFreeFence.api)))return 0;
    if(cod1DeleteFreeFence.isActor) {
        if(!DeleteTransactionOwnerCurrent(entity->epoch,&cod1DeleteFreeFence.owner)||
           !DeleteFreeTopology(&cod1DeleteFreeFence.owner,entity,&cod1DeleteFreeFence.lease))return 0;
        if(cod1DeleteFreeFence.runtimeActor){
            if(cod1DeleteFreeFence.stage<0||cod1DeleteFreeFence.stage>1)return 0;
            expected=cod1DeleteFreeFence.runtimeOwner;
            if(cod1DeleteFreeFence.stage==1){expected.dobj.present=0;memset(&expected.dobj.summary,0,sizeof(expected.dobj.summary));memset(&expected.assignedModel,0,sizeof(expected.assignedModel));memset(&expected.registeredAttachments,0,sizeof(expected.registeredAttachments));}
            if(memcmp(&cod1DeleteFreeFence.runtimeBody,&g_entities[entity->slot],sizeof(gentity_t))||
               memcmp(&expected,&cod1Actors[cod1DeleteFreeFence.lease.actorIndex],sizeof(expected)))return 0;
        }
        actor=cod1Actors[cod1DeleteFreeFence.lease.actorIndex];
    } else if(cod1DeleteFreeFence.body.generation) {
        if(!DeleteBodyGuard(entity))return 0;
    } else if(cod1DeleteFreeFence.scriptItem) {
        if(cod1DeleteFreeFence.stage<0||cod1DeleteFreeFence.stage>1||
           !DeleteItemAfter(entity,&cod1DeleteFreeFence.item,&cod1DeleteFreeFence.runtimeBody))return 0;
    } else if(!DeleteTransactionOrdinaryGuard(entity,0))return 0;
    before=g_entities[entity->slot];cod1DeleteFreeFence.checking=1;
    /* Recheck the Session/map transaction after each engine callback, while
     * the original component still exists. Expected death-canceled tasks do
     * not invalidate this lease; true Session abort/reentry does. */
    live=cod1DeleteFreeFence.api.current(cod1DeleteFreeFence.api.context);
    cod1DeleteFreeFence.checking=0;
    if(live!=1||cod1EntityDeleteCancelled||G_Cod1EntityMapEpoch()!=entity->epoch||
       level.time!=cod1DeleteFreeFence.hostTime||level.spawning||level.restarted||
       !G_Cod1EntitySameAllocation(entity)||memcmp(&before,&g_entities[entity->slot],sizeof(before))||
       memcmp(cod1DeleteFreeFence.input,&cod1DeleteFreeFence.request,sizeof(cod1DeleteFreeFence.request))||
       memcmp(cod1DeleteFreeFence.services,&cod1DeleteFreeFence.api,sizeof(cod1DeleteFreeFence.api)))return 0;
    if(cod1DeleteFreeFence.isActor){
        result=DeleteTransactionOwnerCurrent(entity->epoch,&cod1DeleteFreeFence.owner)&&
            DeleteFreeTopology(&cod1DeleteFreeFence.owner,entity,&cod1DeleteFreeFence.lease)&&
            !memcmp(&actor,&cod1Actors[cod1DeleteFreeFence.lease.actorIndex],sizeof(actor));
        if(result&&cod1DeleteFreeFence.runtimeActor)cod1DeleteFreeFence.stage++;
        return result;
    }
    if(cod1DeleteFreeFence.body.generation){
        if(!DeleteBodyGuard(entity))return 0;
        ++cod1DeleteFreeFence.stage;
        return 1;
    }
    if(cod1DeleteFreeFence.scriptItem){
        if(!DeleteItemAfter(entity,&cod1DeleteFreeFence.item,&cod1DeleteFreeFence.runtimeBody))return 0;
        ++cod1DeleteFreeFence.stage;
        return 1;
    }
    return DeleteTransactionOrdinaryGuard(entity,1);
}
/* Pure range check shared by all host storage fences; no host callbacks or
 * global storage recursion. These transaction witnesses must remain immutable. */
static int DeleteStoragePrivate(const void *p,size_t n) {
    return RuntimeActorDeletePrivate(p,n)||
        ActorOverlap(p,n,cod1DeleteAttempts,sizeof(cod1DeleteAttempts))||
        ActorOverlap(p,n,&cod1DeleteOwnerHooks,sizeof(cod1DeleteOwnerHooks))||
        ActorOverlap(p,n,&cod1DeleteOwnerEpoch,sizeof(cod1DeleteOwnerEpoch))||
        ActorOverlap(p,n,&cod1DeleteFreeFence,sizeof(cod1DeleteFreeFence))||
        ActorOverlap(p,n,&cod1EntityDeleteBusy,sizeof(cod1EntityDeleteBusy))||
        ActorOverlap(p,n,&cod1EntityDeleteCancelled,sizeof(cod1EntityDeleteCancelled));
}
static int DeleteTransactionPrivate(const void *p,size_t n) {
    return (n&&(!p||n>UINTPTR_MAX-(uintptr_t)p))||G_Cod1EntityStorageProtected(p,n)||DeleteStoragePrivate(p,n)||ActorOverlap(p,n,g_entities,sizeof(g_entities))||ActorOverlap(p,n,&level,sizeof(level))||
        ActorOverlap(p,n,cod1Actors,sizeof(cod1Actors))||ActorOverlap(p,n,cod1Sentients,sizeof(cod1Sentients))||
        ActorOverlap(p,n,cod1EntityNativeStatic,sizeof(cod1EntityNativeStatic))||
        ActorOverlap(p,n,cod1AmmoCandidates,sizeof(cod1AmmoCandidates));
}

int G_Cod1EntitySelectActorDeleteOwner(uint64_t epoch,const cod1ActorDeleteOwnerHooks_t *hooks) {
    if(cod1EntityDeleteBusy){cod1EntityDeleteCancelled=1;return 0;}
    if(!hooks||DeleteTransactionPrivate(hooks,sizeof(*hooks))||
       !epoch||epoch!=G_Cod1EntityMapEpoch()||!hooks->candidate||!hooks->admit||!hooks->notified||
       !hooks->current||!hooks->commit||!hooks->fail)return 0;
    if(cod1DeleteOwnerEpoch==epoch)return !memcmp(hooks,&cod1DeleteOwnerHooks,sizeof(*hooks));
    cod1DeleteOwnerHooks=*hooks;cod1DeleteOwnerEpoch=epoch;return 1;
}
static int DeleteTransactionShape(const GscEntityRef *ref,const cod1ActorLease_t *lease) {
    const gentity_t *e;const cod1ActorRecord_t *a;int i;
    if(!ref||!lease||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||
       !EntityValidate(NULL,ref)||!ActorRefEqual(ref,&lease->entity)||
       !ActorLeaseValid(lease)||AmmoCandidateOwned(ref))return 0;
    e=&g_entities[ref->slot];a=&cod1Actors[lease->actorIndex];
    if(e->neverFree||e->client||e->teamchain||e->teammaster||e->tagParent||e->tagName||
       (e->team&&e->team[0])||(e->spawnflags&1)||e->aiName||e->aiCharacter||e->aiAttributes||
       e->AIScript_AlertEntity||e->aiInactive||e->item||a->criticalBusy||cod1ActorCriticalBusy||
       a->initialized||!a->dataInitialized||!a->nativeDataInitialized)return 0;
    for(i=0;i<level.num_entities;++i)if(g_entities[i].inuse&&g_entities[i].tagParent==e)return 0;
    return 1;
}
static int DeleteTransactionTopology(const GscEntityRef *ref,const cod1ActorLease_t *lease) {
    return DeleteTransactionShape(ref,lease)&&ActorDObjStageValid(lease,0);
}
static int ActorMapRetireLinkedRecord(const cod1ActorLease_t*,int);
static int ActorMapDetachDyingRecord(const cod1ActorLease_t*,int);
static int DeleteActorEntry(const cod1ActorDeleteOwnerHooks_t *owner,const GscEntityRef *ref,
                            const cod1ActorLease_t *lease,int *lane,const char **failure){
    if(owner->candidate==factoryRetireHooks.candidate){
        *failure=FactoryRetireProblem(ref,lease);
        if(*failure)return 0;
        *lane=DELETE_FACTORY_ACTOR;
        return 1;
    }
    if(owner->candidate!=jumperRetireHooks.candidate&&DeleteTransactionTopology(ref,lease))
        return ActorMapRetireLinkedRecord(lease,0);
    *lane=RuntimeActorDeleteEntry(ref,lease);
    return *lane!=0;
}
static int DeleteActorCurrent(const GscEntityRef *ref,const cod1ActorLease_t *lease,int lane){
    if(lane==DELETE_FACTORY_ACTOR)return FactoryRetireEntry(ref,lease);
    return lane?RuntimeActorDeleteEntry(ref,lease)==lane:DeleteTransactionTopology(ref,lease);
}
/* Pure identity/component postcondition, deliberately independent of the VM
 * caller (which death may already have canceled). At commit no replacement
 * generation is permitted. A committed tombstone later survives slot reuse. */
int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef *ref,const cod1ActorLease_t *lease) {
    uint32_t i;
    if(!ref||!ref->epoch||ref->epoch!=G_Cod1EntityMapEpoch()||!ref->generation||
       ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||
       cod1EntityGeneration[ref->slot]!=ref->generation||g_entities[ref->slot].inuse||
       cod1ActorByEntity[ref->slot]||cod1SentientByEntity[ref->slot]||AmmoCandidateOwned(ref)||
       ActorRefEqual(ref,&cod1EntityNativeStatic[ref->slot].owner))return 0;
    if(lease){
        if(!ActorRefEqual(ref,&lease->entity)||!lease->serial||lease->kind!=COD1_ACTOR_LEASE_ACTOR||
           lease->actorIndex>=COD1_ACTOR_CAPACITY||lease->sentientIndex>=COD1_SENTIENT_CAPACITY)return 0;
        for(i=0;i<COD1_ACTOR_CAPACITY;++i)if(cod1Actors[i].activation>=0&&
            (cod1Actors[i].serial==lease->serial||ActorRefEqual(ref,&cod1Actors[i].owner)))return 0;
        for(i=0;i<COD1_SENTIENT_CAPACITY;++i)if(cod1Sentients[i].activation>=0&&
            (cod1Sentients[i].serial==lease->serial||ActorRefEqual(ref,&cod1Sentients[i].owner)))return 0;
    }
    return 1;
}
/* Used synchronously by the census owner. A missing registry entry alone
 * cannot distinguish a successful script delete from a broken allocation. */
int G_Cod1EntitySpawnerDeleteCommitting(const GscEntityRef *ref,uint64_t intake){
    const Cod1DeleteAttempt *attempt;
    if(!ref||ref->slot>=MAX_GENTITIES||!intake||!cod1EntityDeleteBusy||cod1EntityDeleteCancelled||
       !cod1DeleteFreeFence.active||cod1DeleteFreeFence.checking||cod1DeleteFreeFence.stage!=2||
       cod1DeleteFreeFence.spawnerIntake!=intake||cod1DeleteFreeFence.hostTime!=level.time||
       !ActorRefEqual(ref,&cod1DeleteFreeFence.entity)||G_Cod1SpawnerIntakeIdentity(ref))return 0;
    attempt=&cod1DeleteAttempts[ref->slot];
    return attempt->attempted&&attempt->notified&&!attempt->retired&&
           ActorRefEqual(ref,&attempt->entity)&&G_Cod1EntityDeleteRetiredIdentity(ref,NULL);
}
typedef struct {
 const GscDeleteTransactionRequest*input;const GscDeleteTransactionServices*services;
 GscDeleteTransactionRequest request;GscDeleteTransactionServices api;
 cod1ActorDeleteOwnerHooks_t owner;cod1ActorDeleteReceipt_t receipt;int time;
} Cod1RuntimeDeleteCall;
static int DeleteRuntimeCurrent(void*opaque){Cod1RuntimeDeleteCall*c=opaque;
 return c&&!memcmp(c->input,&c->request,sizeof(c->request))&&!memcmp(c->services,&c->api,sizeof(c->api))&&
  DeleteTransactionOwnerCurrent(c->request.entity.epoch,&c->owner)&&
  EntityDeleteLease(c->request.entity.epoch,c->time,c->api.current,c->api.context)&&
  !memcmp(c->input,&c->request,sizeof(c->request))&&!memcmp(c->services,&c->api,sizeof(c->api))&&
  DeleteTransactionOwnerCurrent(c->request.entity.epoch,&c->owner)&&c->owner.current(&c->receipt);
}
static int DeleteTransactionInvoke(void *user,const GscDeleteTransactionRequest *input,
    const GscDeleteTransactionServices *services,char *error,size_t size) {
    GscDeleteTransactionRequest request;GscDeleteTransactionServices api;
    cod1ActorLease_t actor={0};cod1ActorDeleteReceipt_t receipt;
    Cod1DeleteBody body={0};
    cod1ActorRecord_t beforeActor;gentity_t before;Cod1DeleteAttempt *attempt;
    Cod1DeleteItem item;int scriptItem=0,scriptHealth=0,placedWeapon=0;
    Cod1DeleteTriggerLink triggerLink;int trigger=0,factoryGun=0;
    uint64_t spawnerIntake;
    const char *failure=NULL;
    cod1ActorDeleteOwnerHooks_t owner;
    int isActor=0,runtimeActor=0,hostTime,admitted=0,ok=0;Cod1RuntimeDeleteCall runtimeCall;
    (void)user;memset(&actor,0,sizeof(actor));memset(&receipt,0,sizeof(receipt));
    if(cod1EntityDeleteBusy){cod1EntityDeleteCancelled=1;return 0;}
    if(!input||!services||input->vehicle_program||DeleteTransactionPrivate(input,sizeof(*input))||
       DeleteTransactionPrivate(services,sizeof(*services))||DeleteTransactionPrivate(error,size)||
       ActorOverlap(input,sizeof(*input),services,sizeof(*services))||
       ActorOverlap(input,sizeof(*input),error,size)||ActorOverlap(services,sizeof(*services),error,size))return 0;
    request=*input;api=*services;
    memset(&owner,0,sizeof(owner));
    if(cod1DeleteOwnerEpoch==request.entity.epoch&&cod1DeleteOwnerEpoch==G_Cod1EntityMapEpoch())owner=cod1DeleteOwnerHooks;
    if(!api.current||!api.notify_death||request.now_ms<0||!EntityValidate(NULL,&request.entity)||
       request.entity.slot<MAX_CLIENTS||request.entity.slot>=ENTITYNUM_MAX_NORMAL)goto refuse;
    attempt=&cod1DeleteAttempts[request.entity.slot];
    if(ActorRefEqual(&attempt->entity,&request.entity)&&attempt->attempted)goto refuse;
    spawnerIntake=G_Cod1SpawnerIntakeIdentity(&request.entity);
    if(spawnerIntake){
        if(!DeleteSpawnerCurrent(&request.entity,spawnerIntake)){failure="spawner owner";goto refuse;}
    }else if(G_Cod1TurretFactoryOwns(&request.entity)){
        if(G_Cod1ItemLifecycleOwns(&request.entity)||!DeleteTriggerCapture(&request.entity,&triggerLink)||
           !triggerLink.factoryGun){failure="factory gun owner";goto refuse;}
        factoryGun=trigger=1;
    }else if(BodyAllocationHeld(&request.entity)){
        if(!DeleteBodyCapture(&request.entity,&body)){failure="body owner";goto refuse;}
    }else if(!EntityDeleteEligible(&request.entity)) {
        if(jumperRetireHooks.candidate(&request.entity,&actor))owner=jumperRetireHooks;
        else if(factoryRetireHooks.candidate(&request.entity,&actor))owner=factoryRetireHooks;
        if(!owner.candidate||!owner.candidate(&request.entity,&actor)){
            failure="actor candidate";goto refuse;
        }
        if(!DeleteActorEntry(&owner,&request.entity,&actor,&runtimeActor,&failure))goto refuse;
        isActor=1;beforeActor=cod1Actors[actor.actorIndex];
    }
    if(!isActor&&!body.generation&&!factoryGun&&!spawnerIntake&&G_Cod1ItemLifecycleOwns(&request.entity)){
        if(!DeleteItemCapture(&request.entity,&item))goto refuse;
        scriptItem=1;
    }else if(!isActor&&!body.generation&&!factoryGun&&!spawnerIntake){
        if(G_Cod1ScriptHealthOwner(&request.entity))scriptHealth=1;
        else if(g_entities[request.entity.slot].s.eType==ET_ITEM&&G_Cod1PathWeaponPickupCurrent(&request.entity))placedWeapon=1;
    }
    before=g_entities[request.entity.slot];hostTime=level.time;
    if(!isActor&&!body.generation&&!factoryGun&&!scriptItem&&!spawnerIntake&&EntityDeleteTriggerEligible(&request.entity,&before)){
        if(!DeleteTriggerCapture(&request.entity,&triggerLink)){failure="trigger link owner";goto refuse;}
        trigger=1;
    }
    cod1EntityDeleteBusy=1;cod1EntityDeleteCancelled=0;
    if(!EntityDeleteLease(request.entity.epoch,hostTime,api.current,api.context)||
       memcmp(input,&request,sizeof(request))||memcmp(services,&api,sizeof(api))||
       memcmp(&before,&g_entities[request.entity.slot],sizeof(before)))goto done;
    if(isActor) {
        if(!DeleteTransactionOwnerCurrent(request.entity.epoch,&owner)||!DeleteActorCurrent(&request.entity,&actor,runtimeActor)||
           memcmp(&beforeActor,&cod1Actors[actor.actorIndex],sizeof(beforeActor))||
           !owner.admit(&request.entity,&actor,&receipt))goto done;
        admitted=1;
    }else if(spawnerIntake){
        if(!DeleteSpawnerCurrent(&request.entity,spawnerIntake)){failure="spawner before death";goto done;}
    }else if(body.generation){
        if(!DeleteBodyCurrent(&request.entity,&body,1)){failure="body changed";goto done;}
    }else if(!factoryGun&&!EntityDeleteEligible(&request.entity))goto done;
    if(scriptItem&&!DeleteItemBefore(&request.entity,&item))goto done;
    if(trigger&&!DeleteTriggerBefore(&request.entity,&triggerLink)){failure="trigger link changed";goto done;}
    memset(attempt,0,sizeof(*attempt));attempt->entity=request.entity;attempt->attempted=1;
    if(isActor&&!owner.notified(&receipt))goto done;
    attempt->notified=1;
    if(api.notify_death(api.context,error,size)!=1||
       memcmp(input,&request,sizeof(request))||memcmp(services,&api,sizeof(api))||
       !EntityDeleteLease(request.entity.epoch,hostTime,api.current,api.context)||
       memcmp(&before,&g_entities[request.entity.slot],sizeof(before)))goto done;
    if(isActor) {
        if(!DeleteTransactionOwnerCurrent(request.entity.epoch,&owner)||!owner.current(&receipt)||!DeleteActorCurrent(&request.entity,&actor,runtimeActor)||
           memcmp(&beforeActor,&cod1Actors[actor.actorIndex],sizeof(beforeActor)))goto done;
    }else if(spawnerIntake){
        if(!DeleteSpawnerCurrent(&request.entity,spawnerIntake)){failure="spawner after death";goto done;}
    }else if(body.generation){
        if(!DeleteBodyCurrent(&request.entity,&body,1)){failure="body changed";goto done;}
    }else if(!factoryGun&&!EntityDeleteEligible(&request.entity))goto done;
    if(scriptItem&&!DeleteItemBefore(&request.entity,&item))goto done;
    if(trigger&&!DeleteTriggerBefore(&request.entity,&triggerLink)){failure="trigger link changed";goto done;}
    if(runtimeActor){
        memset(&runtimeCall,0,sizeof(runtimeCall));runtimeCall.input=input;runtimeCall.services=services;
        runtimeCall.request=request;runtimeCall.api=api;runtimeCall.owner=owner;runtimeCall.receipt=receipt;runtimeCall.time=hostTime;
        if(runtimeActor==DELETE_FACTORY_ACTOR&&receipt.occupiedGun.epoch){
            GscEntityRef gun=receipt.occupiedGun;
            if(!api.release_turret||api.release_turret(api.context,&gun)!=1||
               !ActorRefEqual(&gun,&receipt.occupiedGun)||!DeleteRuntimeCurrent(&runtimeCall)||
               memcmp(&beforeActor,&cod1Actors[actor.actorIndex],sizeof(beforeActor))||
               memcmp(&before,&g_entities[request.entity.slot],sizeof(before))){
                failure="mounted actor release";goto done;
            }
        }
        if(!(runtimeActor==DELETE_FACTORY_ACTOR?
                FactoryRetireQuiesce(&request.entity,&actor,DeleteRuntimeCurrent,&runtimeCall):
                RuntimeActorDeleteQuiesce(&request.entity,&actor,DeleteRuntimeCurrent,&runtimeCall))||
           !DeleteFreeTopology(&owner,&request.entity,&actor))goto done;
    }
    if(isActor&&!runtimeActor&&!ActorMapRetireLinkedRecord(&actor,1)){
        failure="linked animation";goto done;
    }
    /* Final pure admission to actual production free. No host callback here. */
    cod1DeleteFreeFence.active=1;cod1DeleteFreeFence.isActor=isActor;
    cod1DeleteFreeFence.hostTime=hostTime;cod1DeleteFreeFence.entity=request.entity;cod1DeleteFreeFence.lease=actor;
    cod1DeleteFreeFence.input=input;cod1DeleteFreeFence.services=services;
    cod1DeleteFreeFence.request=request;cod1DeleteFreeFence.api=api;
    cod1DeleteFreeFence.owner=owner;
    if(body.generation){
        cod1DeleteFreeFence.body=body;
        memcpy(&cod1DeleteFreeFence.runtimeBody,&before,sizeof(before));
        cod1DeleteFreeFence.runtimeBody.r.linked=qfalse;
    }else if(spawnerIntake){
        cod1DeleteFreeFence.spawnerIntake=spawnerIntake;
        memcpy(&cod1DeleteFreeFence.runtimeBody,&before,sizeof(before));
    }else if(trigger)DeleteTriggerFence(&before,&triggerLink);
    else if(scriptHealth||placedWeapon){
        cod1DeleteFreeFence.scriptHealth=scriptHealth;
        cod1DeleteFreeFence.placedWeapon=placedWeapon;
        memcpy(&cod1DeleteFreeFence.runtimeBody,&before,sizeof(before));
    }
    if(runtimeActor){
        cod1DeleteFreeFence.runtimeActor=1;cod1DeleteFreeFence.stage=0;
        cod1DeleteFreeFence.runtimeBody=g_entities[request.entity.slot];cod1DeleteFreeFence.runtimeBody.r.linked=qfalse;
        cod1DeleteFreeFence.runtimeOwner=cod1Actors[actor.actorIndex];
    }
    if(scriptItem){
        gentity_t *expected=&cod1DeleteFreeFence.runtimeBody;
        cod1DeleteFreeFence.scriptItem=1;cod1DeleteFreeFence.item=item;
        *expected=before;
        if(item.link.parent.epoch)
            EntityLinkPose(expected,expected->r.currentOrigin,expected->r.currentAngles,0);
        expected->r.linked=qfalse;
    }
    G_FreeEntity(&g_entities[request.entity.slot]);
    if(body.generation&&(cod1EntityDeleteCancelled||cod1DeleteFreeFence.stage!=2||level.time!=hostTime||
        !DeleteBodyRetired(&request.entity,&body))){failure="body free";goto done;}
    if(spawnerIntake&&!G_Cod1AiDomainCommitSpawnerDelete(&request.entity,spawnerIntake)){
        failure="spawner free";goto done;
    }
    if(trigger&&(cod1DeleteFreeFence.stage!=2||!DeleteTriggerDetached(&request.entity,&triggerLink))){
        failure="trigger free";goto done;
    }
    if((scriptItem||scriptHealth||placedWeapon||runtimeActor==DELETE_FACTORY_ACTOR)&&cod1DeleteFreeFence.stage!=2)goto done;
    memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
    if(cod1EntityDeleteCancelled||G_Cod1EntityMapEpoch()!=request.entity.epoch||
       level.time!=hostTime||!G_Cod1EntityDeleteRetiredIdentity(&request.entity,isActor?&actor:NULL))goto done;
    if(isActor&&(!DeleteTransactionOwnerCurrent(request.entity.epoch,&owner)||!owner.commit(&receipt)))goto done;
    if(scriptItem){
        if(!DeleteItemDetached(&request.entity,&item))goto done;
        memset(cod1LiveItems.rows+request.entity.slot,0,sizeof(item.owner));
    }
    attempt->retired=1;
    /* The tombstone now precedes the first copied-map-certificate callback. */
    if(!EntityDeleteLease(request.entity.epoch,hostTime,api.current,api.context)||
       (isActor&&!DeleteTransactionOwnerCurrent(request.entity.epoch,&owner))||
       memcmp(input,&request,sizeof(request))||memcmp(services,&api,sizeof(api)))goto done;
    ok=1;
done:
    memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
    if(admitted&&!ok)owner.fail(&receipt);
    cod1EntityDeleteBusy=0;
    if(ok){
        if(body.generation&&g_debugMove.integer)G_Printf("[body retired] owner=%u/%u tick=%d body=%u model=%llu\n",
            request.entity.slot,request.entity.generation,hostTime,body.slot,(unsigned long long)body.model);
        if(spawnerIntake&&g_debugMove.integer)G_Printf("[spawner retired] owner=%u/%u tick=%d intake=%llu\n",
            request.entity.slot,request.entity.generation,hostTime,(unsigned long long)spawnerIntake);
        if(runtimeActor>=2 && g_debugMove.integer)G_Printf("[actor retired] owner=%u/%u tick=%d goal=%llu motion=%llu\n",
            request.entity.slot,request.entity.generation,hostTime,(unsigned long long)beforeActor.goal.assignment,
            (unsigned long long)beforeActor.motion.assignment);
        return 1;
    }
refuse:
    if(g_debugMove.integer)G_Printf("[delete refused] owner=%u/%u tick=%d actor=%d admitted=%d lane=%d reason=%s\n",
        request.entity.slot,request.entity.generation,level.time,isActor,admitted,runtimeActor,
        failure?failure:"transaction");
    if(failure){EntityError(error,size,failure);return 0;}
    EntityError(error,size,"R204 delete requires a current entity or a confirmed actor owner. A failed death/free transaction is terminal");return 0;
}
const GscDeleteTransactionHost *G_Cod1EntityDeleteTransactionHost(void) {
    static const GscDeleteTransactionHost host={NULL,DeleteTransactionInvoke};return &host;
}
