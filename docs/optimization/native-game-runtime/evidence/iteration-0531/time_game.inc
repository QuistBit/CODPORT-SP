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
