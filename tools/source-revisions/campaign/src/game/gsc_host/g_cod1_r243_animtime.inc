
#include "../cod1_gsc/animtime-profile.h"
static int r243_animtime_resources_current(void){
 return cod1GenericDefinitions&&cod1GenericEpoch==cod1EntityEpoch&&cod1GenericReceipt==cod1TurretAnimationReceipt&&
  cod1GenericLookEpoch==cod1EntityEpoch&&C1AUT14_Ready(&cod1GenericUnmountedBank);
}
/* ENGINE47E0E0 accepts synchronized branches. Their stored phase is owned by
 * the prepared ordinary tree clock, not by a leaf's notetrack token. A
 * positive current weight proves this selected domain has live node info;
 * absent-info handling remains separate and is never guessed as zero. */
static int r243_animtime_sync_current(const C1GARecord*r,unsigned n){
 return cod1GenericDefinitions[n].children&&(cod1GenericDefinitions[n].flags&3)&&
  ActorLocomotionReady(cod1EntityEpoch)&&ActorLocomotionTarget(n)&&ActorOrdinaryClockOwner(r)&&
  r->nodes[n].currentWeight>0&&r->nodes[n].currentWeight<=1;
}
static int r243_animtime_validate(void*u,const GscEntityRef*e){cod1ActorLease_t l;GscEntityRef copy;(void)u;if(!e||!R243AnimTimeValidationRefCurrent(e))return 0;copy=*e;return ActorGoalLease(&copy,&l);}
static int r243_animtime_query(void*u,const R243AnimTimeRequest*input,R243AnimTimeReply*out,char*error,size_t cap,int(*current)(void*),void*ctx){
 R243AnimTimeRequest q;cod1ActorLease_t l,after;C1GARecord saved;C1GARecord*r;c1atl14Node_t node;c1agt14Definition_t definition;uint64_t epoch,resourceRevision;uint32_t bits;int ok=0,group;unsigned n,p;(void)u;
 if(!input||!out||cod1GenericOperation.busy||!R243AnimTimeNativeBuffersCurrent(input,out,error,cap,current,ctx)||!R243AnimTimeSessionHostTimeCurrent(input,level.time))return 0;
 q=*input;n=q.animation.ordinal;
 if(!r243_animtime_resources_current())goto hold;
 if(!ActorGoalLease(&q.entity,&l)||!ActorGenericBinding(&q.animation,q.runtime)||!n||n>=C1GA_COUNT)goto hold;
 r=cod1GenericActors+l.actorIndex;
 if(!r->used||!r->nodes||!r->notify||memcmp(&r->lease,&l,sizeof(l))||r->runtime!=q.runtime||r->catalog!=q.catalog||(r->tick<0||r->tick>level.time))goto hold;
 group=cod1GenericDefinitions[n].children!=0;
 if(group){if(!r243_animtime_sync_current(r,n))goto hold;}
 else{
  if(ActorGenericShuffleIndex(q.animation.name)<0||!r->notify->flags[n].token||!r->notify->generation[n]||
     !(r->nodes[n].currentWeight>0)||!(r->nodes[n].goalWeight>0))goto hold;
  for(p=n;p;p=cod1GenericDefinitions[p].parent)if(cod1GenericDefinitions[p].flags&3)goto hold;
 }
 /* Original 47CB30 reads stored phase without advancing. VM executes before the course animation frame; the owned row may still carry the previous tick. */
 saved=*r;node=r->nodes[n];definition=cod1GenericDefinitions[n];epoch=cod1EntityEpoch;resourceRevision=cod1LocoResources.revision;
 memcpy(&bits,&node.phase,4);if(bits>0x3f800000u)goto hold;
 cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 if(current(ctx)!=1||cod1GenericOperation.cancelled||!ActorGoalLease(&q.entity,&after)||memcmp(&after,&l,sizeof(l))||
 memcmp(input,&q,sizeof(q))||memcmp(r,&saved,sizeof(saved))||memcmp(r->nodes+n,&node,sizeof(node))||!R243AnimTimeSessionHostTimeCurrent(&q,level.time)||
 !R243AnimTimeNativeBuffersCurrent(input,out,error,cap,current,ctx)||cod1GenericOperation.cancelled||memcmp(r,&saved,sizeof(saved))||memcmp(r->nodes+n,&node,sizeof(node))||
 cod1EntityEpoch!=epoch||!r243_animtime_resources_current()||memcmp(cod1GenericDefinitions+n,&definition,sizeof(definition))||
 (group&&(cod1LocoResources.revision!=resourceRevision||!r243_animtime_sync_current(r,n))))goto done;
 out->bits=bits;ok=1;
 if(group)G_Printf("[498 getanimtime] owner=%u tick=%d node=%u bits=%08x stored_tick=%d\n",q.entity.slot,level.time,n,bits,r->tick);
done:cod1GenericOperation.busy=0;return ok;
hold:if(error&&cap)snprintf(error,cap,"getAnimTime requires owned shuffle leaf or active ordinary synchronized group; absent-info domain HOLD");return 0;
}
/* Map GAME reads the published server half of a sparse row. Keep only
 * generations, addresses as integers and the requested scalar over the
 * last callback. An empty registered tree and a missing tree differ. */
extern Cod1TimeView G_Cod1MapTimeView(const cod1ActorBankOwner_t*,const Cod1TimeRead*,int,uint32_t);
typedef struct {
 cod1ActorLease_t lease;
 c1agt14Definition_t definition;
 uint64_t generation,peer,look,loco,face,scripted,revision,serial,pose;
 uint64_t record,identity,row;
 uintptr_t slots,rows,nodes,notify;
 unsigned capacity,high,live,slot;
 uint32_t bits;
 C1MapClipRead clip;
} C1MapTimeSample;
static int ActorMapTimeSample(const cod1ActorBankOwner_t*b,const R243AnimTimeRequest*q,int now,
 C1MapTimeSample*out){
 const c1XAnimTree_t*t;
 const C1ActorXAnim*owner;
 const C1GARecord*r;
 const c1XAnimRow_t*row;
 GscEntityRef ref=q->entity;
 unsigned i,n=q->animation.ordinal,slot;
 memset(out,0,sizeof(*out));
 if(!n||n>=C1GA_COUNT||!q->runtime||!q->catalog||q->program!=b->program||ref.epoch!=b->epoch||
    now!=level.time||now<0||!cod1EntityReady||level.spawning||cod1GenericOperation.cancelled||
    cod1MapTrees.moving||cod1MapTrees.closing||!ActorGoalLease(&ref,&out->lease)||
    !G_Cod1ActorPlacedMapDataCurrent(b,C1GA_COUNT-1)||!(t=ActorMapTreeForLease(&out->lease))||
    !cod1MapTrees.generation||t->live>t->high||t->high>t->capacity||!!t->rows!=!!t->capacity||
    cod1GenericNames[n].ordinal!=n||q->animation.flags!=cod1GenericNames[n].flags||
    !memchr(q->animation.name,0,sizeof(q->animation.name))||strcmp(q->animation.name,cod1GenericNames[n].name))return 0;
 i=out->lease.actorIndex;owner=cod1ActorXAnim+i;r=cod1GenericActors+i;
 if(owner->importChecked||owner->importedRevision||owner->commandBaseValid||owner->closureBaseValid||
    cod1MapTrees.deferred[i].used)return 0;
 if(r->used){
  if(!r->nodes||!r->notify||!r->names||r->detachedMG||r->tick<0||r->tick>now||
     !r->revision||r->revision!=cod1MapTrees.projection[i].record||t->revision!=cod1MapTrees.projection[i].tree||
     r->runtime!=q->runtime||r->catalog!=q->catalog||memcmp(&r->lease,&out->lease,sizeof(r->lease))||
     !owner->identity||owner->identity!=r->notify->ownerIdentity)return 0;
 }else if(owner->identity||r->revision||t->high||t->rows||
          cod1MapTrees.projection[i].record||cod1MapTrees.projection[i].tree)return 0;
 out->definition=t->defs[n];
 if(out->definition.children){
  if(!(out->definition.flags&3u))return 0;
 }else if(!ActorMapClipRead(n,b->epoch,&out->clip))return 0;
 out->generation=cod1MapTrees.generation;out->peer=cod1GenericMapPeer;
 out->look=cod1GenericLookRevision;out->loco=cod1LocoResources.revision;
 out->face=cod1FaceResources.revision;out->scripted=cod1ScriptedResources.revision;
 out->revision=t->revision;out->serial=t->serial;out->pose=t->serverPoseRevision;
 out->record=r->revision;out->identity=owner->identity;
 out->slots=(uintptr_t)t->slots;out->rows=(uintptr_t)t->rows;
 out->nodes=(uintptr_t)r->nodes;out->notify=(uintptr_t)r->notify;
 out->capacity=t->capacity;out->high=t->high;out->live=t->live;
 slot=t->slots[n];out->slot=slot;
 if(!slot)return 1; /* ENGINE 47CB50, +0 only for a valid unallocated node. */
 if(slot>t->high||!t->live||!r->used)return 0;
 row=t->rows+slot;
 if(row->slot!=slot||row->ordinal!=n||!row->generation||row->generation>t->serial||
    memcmp(&row->server,r->nodes+n,sizeof(row->server)))return 0;
 out->row=row->generation;
 memcpy(&out->bits,&row->server.phase,sizeof(out->bits));
 return Cod1ValidPhase(out->bits);
}
static int ActorMapTimeQuery(void*unused,const R243AnimTimeRequest*q,R243AnimTimeReply*out,
 char*error,size_t cap,int(*current)(void*),void*ctx){
 const cod1ActorBankOwner_t bank=cod1GenericMapOwner;
 C1MapTimeSample a,b;Cod1TimeView first,last;
 Cod1TimeRead read={q,out,error,cap,current,ctx,0,level.time};
 int ok;
 (void)unused;
 if(!q||!out||!current||cod1GenericOperation.busy||
    !Cod1SessionTimeTake(&read)||!ActorMapTimeSample(&bank,q,read.host,&a))return 0;
 read.serial=a.lease.serial;
 first=G_Cod1MapTimeView(&bank,&read,0,0);
 if(!first.index||first.index>=first.nodes||first.declared!=C1GA_COUNT-1||
    first.parent!=a.definition.parent)return 0;
 cod1GenericOperation.busy=1;
 ok=Cod1SessionTimeValidate(&read)&&cod1GenericOperation.busy&&!cod1GenericOperation.cancelled;
 cod1GenericOperation.busy=0;
 if(!ok||!ActorMapTimeSample(&bank,q,read.host,&b)||memcmp(&a,&b,sizeof(a)))return 0;
 last=G_Cod1MapTimeView(&bank,&read,1,b.bits);
 if(memcmp(&first,&last,sizeof(first)))return 0;
 out->bits=b.bits;return 1;
}
const R243AnimTimeHost*Cod1GameMapTimeHost(void){
 static const R243AnimTimeHost host={NULL,r243_animtime_validate,ActorMapTimeQuery};
 return &host;
}
const R243AnimTimeHost*R243GameAnimTimeHost(void){static const R243AnimTimeHost h={NULL,r243_animtime_validate,r243_animtime_query};return &h;}
