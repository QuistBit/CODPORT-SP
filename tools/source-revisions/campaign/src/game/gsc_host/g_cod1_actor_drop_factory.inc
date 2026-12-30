/* Original200678B0 ->2001BCA0 ->2001BB30 ->2001B980. Not a VM binding.
 * Initial link precedes ammo/tag/final throw. No extra link is invented. */
#include "../bg_cod1_drop_place.h"
#include "../bg_cod1_drop_throw.h"
#include "../g_cod1_actor_unmounted_tags.h"
#include "../g_cod1_turret_actor_tags.h"
static struct {
 int(*callerCurrent)(void*);void*callerUser;
 int active,cancelled,checking,now;uint64_t epoch,key;int(*current)(void*);void*user;
 const GscEntityRef*borrowed;GscEntityRef actor,item;cod1ActorLease_t lease;
 cod1ActorRecord_t record;gentity_t body;
 const char*nameSource,*handSource;char name[64],hand[64];size_t nameBytes,handBytes;
 unsigned definitionHash;int cwIndex;
 /* Local to the one private DropWeapon invocation. This approval never
  * survives a call that might write an item, allocate or expose GAME. */
 struct {int allow,approved,count,items;uint64_t registry;} read;
} cod1ActorDrop;
static int DropActorStorage(const void*p,size_t n){return ActorOverlap(p,n,&cod1ActorDrop,sizeof(cod1ActorDrop));}
static int DropActorBusy(void){if(cod1ActorDrop.active){cod1ActorDrop.cancelled=1;return 1;}return 0;}
static void DropActorReset(void){if(cod1ActorDrop.active)cod1ActorDrop.cancelled=1;else memset(&cod1ActorDrop,0,sizeof(cod1ActorDrop));}
/* The 32-slot queue owns moving drops. A stationary inventory exchange
 * has its own generation and no queue cell. An unregistered dropped gun,
 * a broken owner or conflicting registrations still invalidate the scan. */
static int DropActorQueueCovered(int *covered){
 /* Zero is uncovered. 1 is a fresh canonical moving-item scan. 2
  * retains the existing native contract but cannot cross a flag change
  * on the generic path (an exchange borrows an indirect classname). */
 int i,local=1,plain=1;C1DropRoots roots;
 if(covered)*covered=0;
 memset(roots.seen,0,sizeof(roots.seen));
 for(i=MAX_CLIENTS;i<level.num_entities;i++){
  gentity_t*e=g_entities+i;
  GscEntityRef ref;
  if(!e->inuse||e->s.eType!=ET_ITEM||!e->item)continue;
  /* Even an ignored item's type participates in ownership. An external
   * item could refer to the private registry cache or a checking flag.
   * Keep the original result, but withhold the nested read in that case. */
  if(covered&&local){
   uintptr_t offset=(uintptr_t)e->item-(uintptr_t)bg_itemlist;
   if(bg_numItems<=0||bg_numItems>MAX_ITEMS||
      offset>=sizeof(*e->item)*(size_t)bg_numItems||offset%sizeof(*e->item))local=0;
  }
  if(e->item->giType!=IT_WEAPON||
     (!e->cod1DroppedAmmo&&!(e->flags&FL_DROPPED_ITEM)))continue;
  if(!G_Cod1EntityCapture(e,&ref))return 0;
  if(LiveItemRefEqual(&ref,&cod1Exchanges[i].ref)){
   unsigned j;
   plain=0;
   if(!ExchangeBody(cod1Exchanges+i)||LiveItemRefEqual(&ref,&cod1Drops.rows[i].ref)||
      (cod1DropPickup.active&&LiveItemRefEqual(&ref,&cod1DropPickup.item)))return 0;
   for(j=0;j<32;j++)if(LiveItemRefEqual(&ref,cod1Drops.queue+j))return 0;
   continue;
  }
  if(!LiveItemRefEqual(&ref,&cod1Drops.rows[i].ref)||!DropBodyRead(cod1Drops.rows+i,&roots))return 0;
 }
 if(covered)*covered=local?(plain?1:2):0;
 return 1;
}
static int DropActorLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 if(!ActorClockLease(ref,l))return 0;
 return cod1Actors[l->actorIndex].alive||ActorMapDeathSource(cod1Actors+l->actorIndex);
}
/* This is a read interval in a single synchronous DropWeapon operation,
 * never an index of all drops on a map. Acquiring permission, checking the
 * world and publishing a reusable positive answer are distinct operations.
 * Only DropActorFenceCurrent can approve a complete, canonical scan after
 * recognizing the native Session + VM reader and checking both owners. */
static void DropActorReadEnd(void){
 cod1ActorDrop.read.approved=0;
 cod1ActorDrop.read.allow=0;
}
static void DropActorReadBegin(void){
 cod1ActorDrop.read.approved=0;
 cod1ActorDrop.read.allow=cod1ActorDrop.active&&!cod1ActorDrop.checking&&
    !cod1ActorDrop.cancelled&&cod1ActorDrop.cwIndex>=0&&G_Cod1DropRegistrationReadsActive();
}
static void DropActorApprove(void){
 if(!cod1ActorDrop.read.allow||cod1ActorDrop.cwIndex<0||!cod1ActorDrop.active||
    cod1ActorDrop.checking||cod1ActorDrop.cancelled||!G_Cod1DropRegistrationReadsActive())return;
 cod1ActorDrop.read.registry=CW_RegistryRevision();
 cod1ActorDrop.read.count=level.num_entities;
 cod1ActorDrop.read.items=bg_numItems;
 cod1ActorDrop.read.approved=cod1ActorDrop.read.registry!=0;
}
static int DropActorQueueRead(int *covered){
 if(!cod1ActorDrop.read.approved)return DropActorQueueCovered(covered);
 if(!cod1ActorDrop.read.allow||!cod1ActorDrop.active||cod1ActorDrop.cancelled||
    cod1ActorDrop.checking||cod1DropCall.checking||cod1ActorDrop.cwIndex<0||
    cod1ActorDrop.read.count!=level.num_entities||cod1ActorDrop.read.items!=bg_numItems||
    cod1ActorDrop.read.registry!=CW_RegistryRevision()||!G_Cod1DropRegistrationReadsActive()){
  DropActorReadEnd();
  return DropActorQueueCovered(covered);
 }
#if defined(COD1_VERIFY_DROP_READ) && COD1_VERIFY_DROP_READ
 {
  int local=0;
  if(!DropActorQueueCovered(&local)||!local){
   DropActorReadEnd();cod1ActorDrop.cancelled=1;
   if(covered)*covered=0;
   return 0;
  }
 }
#endif
 if(covered)*covered=2; /* Prior approval is never a fresh scan. */
 return 1;
}
static int DropActorScopeRead(int *covered){cod1ActorLease_t lease;const cwDef_t*d;
 if(covered)*covered=0;
 if(!cod1ActorDrop.active)return 1;
 if(cod1ActorDrop.cancelled||cod1ActorDrop.epoch!=cod1EntityEpoch||level.time!=cod1ActorDrop.now||
    !DropMap()||cod1ActorDrop.key!=cod1Drops.key||cod1ActorDrop.current!=cod1Drops.current||
    cod1ActorDrop.user!=cod1Drops.user||!DropActorLease(&cod1ActorDrop.actor,&lease)||
    memcmp(&lease,&cod1ActorDrop.lease,sizeof(lease)))return 0;
 /* Check the whole Actor and entity images, including padding, on every read. */
 if(!R242ExactATRBytesEqual(&cod1ActorDrop.record,cod1Actors+lease.actorIndex,sizeof(cod1ActorDrop.record))||
    !R242ExactATRBytesEqual(&cod1ActorDrop.body,g_entities+lease.entity.slot,sizeof(gentity_t)))return 0;
 /* All three original buffer checks had empty output and error spans,
  * so only the live range queries mattered. ActorGoalRanges probes one
  * enclosing span and checks the exact members on a hit, overflow or
  * split page. Never carry a range decision across a call. */
 if(!ActorGoalRanges(cod1ActorDrop.borrowed,sizeof(GscEntityRef),
     cod1ActorDrop.nameSource,cod1ActorDrop.nameBytes,
     cod1ActorDrop.handSource,cod1ActorDrop.handBytes)||
    memcmp(cod1ActorDrop.borrowed,&cod1ActorDrop.actor,sizeof(GscEntityRef))||
    memcmp(cod1ActorDrop.nameSource,cod1ActorDrop.name,cod1ActorDrop.nameBytes)||
    (cod1ActorDrop.handBytes&&memcmp(cod1ActorDrop.handSource,cod1ActorDrop.hand,
                                     cod1ActorDrop.handBytes)))return 0;
 d=cod1ActorDrop.cwIndex<0?NULL:CW_Get(cod1ActorDrop.cwIndex);return cod1ActorDrop.cwIndex<0||(d&&d->hash==cod1ActorDrop.definitionHash&&DropActorQueueRead(covered));
}
static int DropActorScope(void){return DropActorScopeRead(NULL);}
/* The caller's bytes cannot share any of the few writable objects between
 * the outer Actor check and map read, or during release of both guards.
 * This is a separate condition for reuse. Failing it changes no verdict. */
static int DropActorInputSeparate(const void *p,size_t n){
 return !n||(p&&!CAR_Overlap(p,n,&cod1ActorDrop,sizeof(cod1ActorDrop))&&
     !CAR_Overlap(p,n,&cod1DropCall,sizeof(cod1DropCall))&&!CAR_StorageProtected(p,n));
}
static int DropActorSourcesSeparate(void){
 return DropActorInputSeparate(cod1ActorDrop.borrowed,sizeof(GscEntityRef))&&
     DropActorInputSeparate(cod1ActorDrop.nameSource,cod1ActorDrop.nameBytes)&&
     DropActorInputSeparate(cod1ActorDrop.handSource,cod1ActorDrop.handBytes);
}
/* Two independent contracts. The full native pair can retain the original
 * queue/registration admission. With only GAME's exact map reader known,
 * use a fresh, directly owned Actor scope up to the caller, then take a
 * different full scope immediately after it. Neither crosses that call.
 * closedActor is valid only through the two checking-flag clears and never
 * authorizes a registration, native read or subsequent DropFence. */
static int DropActorFenceCurrent(int *nativeRead,int covered,int *closedActor){
 int ok,native=0,mapRead=0,after=0,closed=0;
 int borrowed=cod1ActorDrop.read.approved;
 int nested=covered&&!cod1ActorDrop.checking&&!cod1ActorDrop.cancelled;
 if(!cod1ActorDrop.active||(!nested&&!DropActorScopeRead(&covered))||cod1ActorDrop.checking){
  cod1ActorDrop.cancelled=1;return 0;
 }
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP && defined(COD1_GSC_R216_GAMEPLAY_WIP) && COD1_GSC_R216_GAMEPLAY_WIP
 {
  extern int G_Cod1NativeDropReader(int (*)(void *),void *,int (*)(void *),void *,
      const GscEntityRef *,const char *,const char *);
  native=(cod1ActorDrop.cwIndex<0||covered)&&
      G_Cod1NativeDropReader(cod1ActorDrop.current,cod1ActorDrop.user,
      cod1ActorDrop.callerCurrent,cod1ActorDrop.callerUser,cod1ActorDrop.borrowed,
      cod1ActorDrop.nameSource,cod1ActorDrop.handSource);
#if !defined(COD1_DROP_MAP_REFERENCE) || !COD1_DROP_MAP_REFERENCE
  /* The only intervening writes in DropScope are to the private CAR
   * cache and the outer checking flag. All item pointers must have been
   * checked directly, including ignored rows. No exchange or prior scan. */
  {
   extern int G_Cod1DropMapReader(int (*)(void *),void *);
   mapRead=!native&&!borrowed&&covered==1&&cod1ActorDrop.callerCurrent&&
       G_Cod1DropMapReader(cod1ActorDrop.current,cod1ActorDrop.user)&&
       DropActorSourcesSeparate();
  }
#endif
 }
#endif
 if(!native){
  DropActorReadEnd();
  if((borrowed||nested)&&!mapRead&&!DropActorScope()){
   cod1ActorDrop.cancelled=1;return 0;
  }
 }
 cod1ActorDrop.checking=1;
 ok=cod1ActorDrop.current(cod1ActorDrop.user)==1&&(native||mapRead||DropActorScope());
 if(ok&&cod1ActorDrop.callerCurrent){
  ok=cod1ActorDrop.callerCurrent(cod1ActorDrop.callerUser)==1;
  if(ok&&!native){
   ok=mapRead?DropActorScopeRead(&after):DropActorScope();
   /* An opaque caller can install an external item, cancel a lease or
    * change the source addresses. Decide anew before clearing checking. */
   closed=ok&&mapRead&&after==1&&cod1ActorDrop.checking==1&&DropActorSourcesSeparate();
  }
 }
 cod1ActorDrop.checking=0;
 if(!ok||!native){
  DropActorReadEnd();
  if(closed){if(closedActor)*closedActor=1;return 1;}
  return ok&&DropActorScope();
 }
 if(!cod1ActorDrop.active||cod1ActorDrop.cancelled){DropActorReadEnd();return 0;}
 if(covered)DropActorApprove();
 if(nativeRead)*nativeRead=1;
 return 1;
}
static int DropActorFence(void*u){(void)u;return DropActorFenceCurrent(NULL,0,NULL);}
static int DropActorProfileCurrent(int *nativeRead,int covered,int *closedActor){
 return cod1ActorDrop.active?DropActorFenceCurrent(nativeRead,covered,closedActor):
     cod1Drops.current&&cod1Drops.current(cod1Drops.user)==1;
}
static int DropActorDraw(void*u,int*out){int value;(void)u;if(!out||!DropActorFence(NULL))return 0;value=rand();if(value<0||value>32767||!DropActorFence(NULL))return 0;*out=value;return 1;}
static int DropActorString(const char*input,int allowEmpty,char copy[64],size_t*bytes,GscEntityRef*out,char*error,size_t cap){size_t n;if(!input)return 0;for(n=0;n<64&&input[n];n++){}if(n==64||(!n&&!allowEmpty)||!DropBuffers(input,n+1,out,sizeof(*out),error,cap)||!ActorGoalBuffers(input,n+1,out,sizeof(*out),error,cap))return 0;memcpy(copy,input,n+1);*bytes=n+1;return 1;}
/* Original DropWeapon calls engine83 on a real Actor after collision is
 * enabled. The old R125 public query intentionally admits only provisional
 * hidden/no-contents entities; do not extend that unrelated API silently. */
static int DropActorBone(const char*tag,cod1DObjQueryResult_t*out){cod1DObjQuery_t q,before;cod1DObjQueryResult_t result;const cod1DObjSummary_t*summary=&cod1ActorDrop.record.dobj.summary;int status;
 if(!tag||!out||!DropActorFence(NULL)||!cod1ActorDrop.record.dobj.present||cod1ActorDrop.record.dobj.busy||cod1ActorDrop.record.modelBusy||cod1ActorDrop.record.modelMethodBusy||!ActorDObjSummaryValid(summary,summary->modelCount+summary->skippedCount)||strlen(tag)>=sizeof(q.tag))return 0;
 memset(&q,0,sizeof(q));memset(&result,0,sizeof(result));q.version=COD1_DOBJ_QUERY_VERSION;q.bytes=sizeof(q);q.key=ActorSpatialKey(&cod1ActorDrop.lease);q.topologySerial=summary->topologySerial;q.phase=COD1_DOBJ_QUERY_BONE;strcpy(q.tag,tag);before=q;status=trap_Cod1DObjQuery(&q,&result);
 if(status!=COD1_DOBJ_OK||memcmp(&q,&before,sizeof(q))||!DropActorFence(NULL)||result.version!=COD1_DOBJ_QUERY_VERSION||result.bytes!=sizeof(result)||result.topologySerial!=summary->topologySerial||result.modelCount!=summary->modelCount||result.boneCount!=summary->boneCount||!memchr(result.model,0,sizeof(result.model))||Q_stricmpn(result.model,"xmodel/",7)||!result.model[7]||result.boneIndex< -1||result.boneIndex>=(int32_t)summary->boneCount)return 0;*out=result;return 1;
}
static int DropActorFinalize(const cod1DroppedItemRequest_t*q){C1DroppedRow*r;gentity_t*e;GscEntityRef ref=cod1ActorDrop.item;int i,ok=0;const cwDef_t*d=CW_Get(q->cwIndex);
 if(!d||!DropActorFence(NULL)||ref.slot>=MAX_GENTITIES||q->cwIndex!=cod1ActorDrop.cwIndex||q->clip< -1||q->reserve< -1||q->clip>(int)CW_Number(d,"clipSize")||q->reserve>(int)CW_Number(d,"maxAmmo"))return 0;
 r=cod1Drops.rows+ref.slot;if(!LiveItemRefEqual(&ref,&r->ref)||!DropBody(r)||!DropBegin(&ref))return 0;e=g_entities+ref.slot;
 if(!DropModelCurrent(r)||!DropFence(NULL)||!DropBody(r))goto done;
 DropActorReadEnd();
 r->reserve=q->reserve;r->clip=q->clip;e->count=q->reserve;e->cod1DropClip=q->clip<0?0:q->clip;e->cod1DropReserve=q->reserve<0?0:q->reserve;
 for(i=0;i<3;i++){r->state.origin[i]=r->state.base[i]=q->origin[i];r->state.delta[i]=q->velocity[i];r->state.angles[i]=r->state.angularBase[i]=q->angles[i];r->state.angularDelta[i]=q->angular?q->angularDelta[i]:0;}
 r->state.time=level.time;r->state.angularKind=q->angular?2:0;r->state.angularTime=q->angular?level.time:0;DropApply(r,&r->state);ok=DropBody(r)&&DropFence(NULL);
 done:DropEnd();return ok;
}
/* DropWeapon reads the position of the named hand before PutGunInHand
 * disconnects the model. Borrow the current sparse map tree without an
 * extra animation advance. Keep the existing request and item fences. */
typedef struct {
 C1MapEyeRead pose;
 GscEntityRef actor;
 const char*tag;
} C1MapDropRead;
static int ActorMapDropCurrent(void*p){
 C1MapDropRead*v=p;
 return v&&DropActorFence(NULL)&&v->pose.tick==level.time&&!v->pose.partial&&
    ActorMapEyeRead(&cod1ActorDrop.lease,level.time,&v->pose,1);
}
static int ActorMapDropTagOwned(const C1FActorTagCall*c,uint64_t*bind){
 C1MapDropRead*v=c->context;
 if(!v||c->current!=ActorMapDropCurrent||!c->scripted||c->jumper||c->poseRead||
    c->borrowed!=&v->actor||!cod1ActorDrop.active||!DropActorScope()||
    memcmp(&c->lease,&cod1ActorDrop.lease,sizeof(c->lease))||
    strcmp(c->copiedName,v->tag)||c->now!=v->pose.tick||v->pose.partial||
    c->treeOwnerIdentity!=v->pose.identity||c->genericBefore.revision!=v->pose.record||
    !ActorMapEyeRead(&c->lease,c->now,&v->pose,1))return 0;
 if(bind){*bind=v->pose.bank;return 1;}
 return c->sourcePose==3&&c->sourceRevision==v->pose.bank;
}
static int ActorMapDropMatrix(const char*tag,float out[16]){
 C1MapDropRead v={0};
 v.actor=cod1ActorDrop.actor;v.tag=tag;
 if((strcmp(tag,"tag_weapon_left")&&strcmp(tag,"tag_weapon_right"))||
    !ActorMapEyeRead(&cod1ActorDrop.lease,level.time,&v.pose,0)||!ActorMapDropCurrent(&v))return 0;
 return ActorFaceTagMatrixRead(&v.actor,tag,level.time,out,ActorMapDropCurrent,&v,NULL)&&
    ActorMapDropCurrent(&v);
}
static int DropActorInvoke(const GscEntityRef*input,const char*name,const char*hand,float speed,GscEntityRef*out,char*error,size_t cap,int(*callerCurrent)(void*),void*callerUser){
 GscEntityRef actor,ref={0};cod1ActorLease_t lease;cod1DroppedItemRequest_t q;c1daPlan ammo;c1dtPlan thrown;cod1DObjQueryResult_t bone;cod1SpatialTraceQuery_t traceQuery,traceBefore;trace_t trace;const cwDef_t*def;const char*tag=NULL;char tagName[COD1_DOBJ_NAME_MAX];float yaw,center[3],matrix[16];int draw,i,ok=0;const char*stage="arguments";C1GARecord*graph;double lo,hi,clip;
 if(cod1ActorDrop.active){cod1ActorDrop.cancelled=1;return 0;}
 if(!input||!out||!DropMap()||cod1DropCall.busy||!DropBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap))return 0;
 actor=*input;if(!DropActorLease(&actor,&lease))return 0;memset(&cod1ActorDrop,0,sizeof(cod1ActorDrop));cod1ActorDrop.cwIndex=-1;
 if(!DropActorString(name,0,cod1ActorDrop.name,&cod1ActorDrop.nameBytes,out,error,cap))goto done;
 cod1ActorDrop.callerCurrent=callerCurrent;cod1ActorDrop.callerUser=callerUser;cod1ActorDrop.active=1;cod1ActorDrop.actor=actor;cod1ActorDrop.borrowed=input;cod1ActorDrop.lease=lease;cod1ActorDrop.record=cod1Actors[lease.actorIndex];cod1ActorDrop.body=g_entities[actor.slot];cod1ActorDrop.epoch=cod1EntityEpoch;cod1ActorDrop.key=cod1Drops.key;cod1ActorDrop.current=cod1Drops.current;cod1ActorDrop.user=cod1Drops.user;cod1ActorDrop.now=level.time;cod1ActorDrop.nameSource=name;
 if(!DropActorFence(NULL))goto done;
 if(!Q_stricmp(cod1ActorDrop.name,"none")){*out=ref;ok=1;goto done;}
 if(!DropActorString(hand,1,cod1ActorDrop.hand,&cod1ActorDrop.handBytes,out,error,cap)||!isfinite(speed)||fabsf(speed)>1000000)goto done;cod1ActorDrop.handSource=hand;
 stage="existing weapon lookup";i=CW_Find(cod1ActorDrop.name);def=CW_Get(i);if(i<0||!def)goto done;stage="dropped weapon queue coverage";cod1ActorDrop.cwIndex=i;cod1ActorDrop.definitionHash=def->hash;if(!DropActorFence(NULL))goto done;
 /* Hand-space placement, its bone lookup and the subsequent capsule trace
  * must all observe the same pose. Publish before queue eviction or RNG. */
 if(cod1ActorDrop.record.teleportLinkCount){
  stage="pending teleport before weapon drop";
  if(!ActorTeleportBeforeDObj(&lease,&cod1ActorDrop.record,&cod1ActorDrop.body)||
     !DropActorFence(NULL))goto done;
 }
 memset(&q,0,sizeof(q));q.cwIndex=i;memcpy(q.origin,cod1ActorDrop.body.r.currentOrigin,12);q.origin[2]=(float)(((double)cod1ActorDrop.body.r.maxs[2]-cod1ActorDrop.body.r.mins[2])*0.5+q.origin[2]);
 yaw=(float)((double)cod1ActorDrop.body.r.currentAngles[1]*0.01745329238474369f);q.velocity[0]=(float)((double)(float)cos(yaw)*150.0);q.velocity[1]=(float)((double)(float)sin(yaw)*150.0);
 /* Pure CRT and the private registration path only. Spawn closes
  * the interval before reserving any entity or editing the queue. */
 DropActorReadBegin();
 if(!DropActorDraw(NULL,&draw))goto done;q.velocity[2]=(float)(((double)draw/32768.0*2.0-1.0)*50.0+200.0);
 stage="registered item creation";if(!G_Cod1DroppedItemSpawn(&q,&ref,error,cap))goto done;cod1ActorDrop.item=ref;
 DropActorReadBegin();
 stage="original ammo distribution";lo=CW_Number(def,"dropAmmoMin");hi=CW_Number(def,"dropAmmoMax");clip=CW_Number(def,"clipSize");if(!isfinite(lo)||!isfinite(hi)||!isfinite(clip)||lo<INT_MIN||lo>INT_MAX||hi<INT_MIN||hi>INT_MAX||clip<0||clip>1024||floor(lo)!=lo||floor(hi)!=hi||floor(clip)!=clip||!C1DA_Plan((int)lo,(int)hi,(int)clip,DropActorDraw,NULL,&ammo))goto done;q.reserve=ammo.reserve;q.clip=ammo.clip;
 DropActorReadEnd();
 if(!strcmp(cod1ActorDrop.hand,"left"))tag="tag_weapon_left";else if(!strcmp(cod1ActorDrop.hand,"right"))tag="tag_weapon_right";
 if(tag){
  stage="current Actor DObj tag query";memset(tagName,0,sizeof(tagName));strcpy(tagName,tag);if(!DropActorBone(tagName,&bone)||!DropActorFence(NULL))goto done;
  if(bone.boneIndex>=0){stage="current Actor animation pose";
   if(cod1ActorDrop.record.turretMount.mounted){if(!G_Cod1TurretActorTagMatrix(&actor,tag,level.time,matrix,DropActorFence,NULL))goto done;}
   else if(cod1GenericMapOwner.program&&cod1ActorDrop.record.mapPath.frame){
    if(!ActorMapDropMatrix(tagName,matrix))goto done;
   }
   else{graph=cod1GenericActors+lease.actorIndex;if(!graph->used||graph->tick>level.time)goto done;if(graph->tick<level.time&&!G_Cod1ActorGenericFrame(&actor,level.time,DropActorFence,NULL))goto done;if(!G_Cod1ActorUnmountedTagMatrix(&actor,tag,level.time,matrix,DropActorFence,NULL))goto done;}
   if(!DropActorFence(NULL)||!C1DP_Center(cod1ActorDrop.body.r.currentOrigin,cod1ActorDrop.body.r.mins,cod1ActorDrop.body.r.maxs,center))goto done;
   memset(&traceQuery,0,sizeof(traceQuery));traceQuery.version=COD1_SPATIAL_VERSION;traceQuery.bytes=sizeof(traceQuery);memcpy(traceQuery.start,center,12);memcpy(traceQuery.end,matrix+12,12);for(i=0;i<3;i++){traceQuery.mins[i]=-1;traceQuery.maxs[i]=1;}traceQuery.passEntity[0]=actor.slot;traceQuery.passEntity[1]=ENTITYNUM_NONE;traceQuery.contentsMask=0x411;
   stage="tag collision trace";traceBefore=traceQuery;if(trap_Cod1SpatialCapsuleTrace(&traceQuery,&trace)!=COD1_SPATIAL_OK||!DropActorFence(NULL)||memcmp(&traceQuery,&traceBefore,sizeof(traceQuery))||!isfinite(trace.fraction)||trace.fraction<0||trace.fraction>1||!LiveItemFinite(trace.endpos))goto done;memcpy(q.origin,trace.endpos,12);
  }
  DropActorReadBegin();
  stage="angular randomization";memcpy(q.angles,cod1ActorDrop.body.r.currentAngles,12);q.angular=1;if(!C1DP_Angular(DropActorDraw,NULL,q.angularDelta))goto done;
 }
 if(!tag)DropActorReadBegin();
 if(!DropActorFence(NULL)||!C1DT_Plan(cod1ActorDrop.body.r.currentOrigin,cod1ActorDrop.body.r.mins[2],cod1ActorDrop.body.r.maxs[2],q.origin,speed,level.time,&thrown))goto done;memcpy(q.velocity,thrown.velocity,12);
 stage="final throw publication";if(!DropActorFinalize(&q)||!DropActorFence(NULL)||!DropBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||memcmp(input,&actor,sizeof(actor)))goto done;*out=ref;ok=1;
 done:DropActorReadEnd();if(!ok&&ref.epoch&&G_Cod1EntitySameAllocation(&ref)&&LiveItemRefEqual(&ref,&cod1Drops.rows[ref.slot].ref)){gentity_t*e=g_entities+ref.slot;if(!e->client&&!e->r.bmodel&&!e->neverFree&&e->s.eType==ET_ITEM&&e->classname==cod1Drops.rows[ref.slot].classname){G_FreeEntity(e);if(!G_Cod1EntitySameAllocation(&ref))memset(cod1Drops.rows+ref.slot,0,sizeof(C1DroppedRow));}}
 /* Observe the completed throw, never the temporary centre used by
  * the initial link. The slot is not an identity without its generation. */
 if(ok&&c1ab.active){
  int traceMode=trap_Cvar_VariableIntegerValue("ab_dropTrace");
  if(traceMode==1||traceMode==2){
   if(!ref.epoch){
    G_Printf("[ABDrop] stage=none tick=%d owner=%u ogen=%u\n",level.time,actor.slot,actor.generation);
   }else if(ref.slot<MAX_GENTITIES&&G_Cod1EntitySameAllocation(&ref)&&
            LiveItemRefEqual(&ref,&cod1Drops.rows[ref.slot].ref)){
    const C1DroppedRow *row=cod1Drops.rows+ref.slot;
    const gentity_t *e=g_entities+ref.slot;
    G_Printf("[ABDrop] stage=game tick=%d owner=%u ogen=%u live=%d enabled=%u "
             "ent=%u gen=%u wp=%d item=%d model=%d marked=%d linked=%d start=%d "
             "name=%s hand=%s class=%s world=%s clip=%d reserve=%d xyz=%.3f,%.3f,%.3f\n",
             level.time,actor.slot,actor.generation,cod1ActorDrop.record.alive,
             (unsigned)cod1ActorDrop.record.nativeData.actor.dropweapon,
             ref.slot,ref.generation,row->wp,e->s.modelindex,e->s.modelindex2,e->s.otherEntityNum2,
             e->r.linked,e->s.pos.trTime,cod1ActorDrop.name,cod1ActorDrop.hand[0]?cod1ActorDrop.hand:"-",
             row->classname,row->model.name,e->cod1DropClip,e->cod1DropReserve,
             e->s.pos.trBase[0],e->s.pos.trBase[1],e->s.pos.trBase[2]);
   }
  }
 }
 if(!ok&&error&&cap)snprintf(error,cap,"Actor DropWeapon refused: %s",stage);memset(&cod1ActorDrop,0,sizeof(cod1ActorDrop));return ok;
}

int G_Cod1ActorDropWeaponChecked(const GscEntityRef*a,const char*n,const char*h,float speed,GscEntityRef*out,char*error,size_t cap,int(*current)(void*),void*user){if(!current)return 0;return DropActorInvoke(a,n,h,speed,out,error,cap,current,user);}
int G_Cod1ActorDropWeapon(const GscEntityRef*a,const char*n,const char*h,float speed,GscEntityRef*out,char*error,size_t cap){return DropActorInvoke(a,n,h,speed,out,error,cap,NULL,NULL);}
