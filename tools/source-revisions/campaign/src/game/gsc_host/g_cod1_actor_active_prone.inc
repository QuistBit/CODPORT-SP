/* Active native prone state shares the actor allocation, owned tree and
 * existing checked CoD capsule/box world. No synthetic script completion. */
#include "../bg_cod1_active_prone14.h"
typedef struct {c1apr14State_t state;GscActorAnimationRequest q;int weightsChanged,update;float weights[3];} C1ProneMutation;
static void ActorProneRead(const cod1ActorRecord_t*a,c1apr14State_t*s){
 const uint32_t*z=a->nativeData.actor.zeroCells;
 memset(s,0,sizeof(*s));memcpy(s->nodes,a->nativeData.actor.proneNodes16c,12);memcpy(s->inverse,z,8);memcpy(&s->angle,z+2,4);
 s->ground=a->nativeData.actor.proneGround188;memcpy(&s->disabled,z+3,24);
}
static void ActorProneWrite(cod1ActorRecord_t*a,const c1apr14State_t*s,uint64_t runtime,uint64_t catalog,int tick){
 uint32_t*z=a->nativeData.actor.zeroCells;
 memcpy(a->nativeData.actor.proneNodes16c,s->nodes,12);memcpy(z,s->inverse,8);memcpy(z+2,&s->angle,4);
 a->nativeData.actor.proneGround188=s->ground;memcpy(z+3,&s->disabled,24);a->nativeData.actor.proneRuntime=runtime;a->nativeData.actor.proneCatalog=catalog;a->nativeData.actor.proneTick=tick;
}
static int ActorProneFence(void*ctx){C1CheckProneCall*m=ctx;return !m->failed&&ActorMayMoveCurrent(&m->owner);}
static int ActorProneApply(C1GARecord*r,void*ctx){
 C1ProneMutation*m=ctx;unsigned i,p,n;float f[3];
 if(!ActorLocomotionClosure(r))return 0;
 /* These original 109/110 calls have notify0. Retain the proven empty
  * notification-path domain; unrelated facial/body notes remain owned. */
 for(i=0;i<(m->update?5u:3u);i++){
  n=i<3?m->state.nodes[i]:m->q.animation[i-3].ordinal;
  if(!n||n>=C1GA_COUNT)return 0;
  for(p=n;;p=cod1GenericDefinitions[p].parent){
   if(r->notify->flags[p].token||r->notify->flags[p].clientType||r->notify->flags[p].cursor!=-1||r->notify->flags[p].descendant||
      r->notify->generation[p]||r->notify->pending[p]||ActorGenericName(r,p)[0])return 0;
   if(!p)break;
  }
 }
 memcpy(f,m->q.scalar_bits,12);
 if(m->update)for(i=0;i<2;i++)if(!C1AGT14_SetAnim(cod1GenericDefinitions,r->nodes,C1GA_COUNT,m->q.animation[i].ordinal,f[0],f[1],f[2],0))return 0;
 if(m->weightsChanged)for(i=0;i<3;i++)if(!C1AAW14_SetWeight(cod1GenericDefinitions,r->nodes,C1GA_COUNT,m->state.nodes[i],m->weights[i],.05f,1))return 0;
 return ActorLocomotionClosure(r);
}
static __declspec(noinline) int ActorProneMath(C1ProneMutation*m,int frame,int*query,int checked){
 unsigned char saved[108];uint32_t mx,nearMx=0x1f80;const unsigned short cw=0x027f;float f[3];unsigned nodes[3],i;int ok=1;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 memcpy(f,m->q.scalar_bits,12);*query=0;
 if(frame){if(C1APR14_Active(&m->state,m->q.now_ms))*query=2;}
 else if(m->q.method==GSC_ACTOR_ANIMATION_PRONE_NODES){for(i=0;i<3;i++)nodes[i]=m->q.animation[i].ordinal;ok=C1APR14_Nodes(&m->state,nodes,f[0],f[1]);}
 else if(m->q.method==GSC_ACTOR_ANIMATION_ENTER_PRONE)*query=C1APR14_Enter(&m->state,m->q.now_ms,(int)((double)f[0]*1000));
 else if(m->q.method==GSC_ACTOR_ANIMATION_EXIT_PRONE)C1APR14_Exit(&m->state,m->q.now_ms,(int)((double)f[0]*1000));
 else if(m->q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE){if(!checked)m->update=C1APR14_Active(&m->state,m->q.now_ms);if(m->update)m->weightsChanged=C1APR14_Weights(&m->state,1,m->weights);}
 else ok=0;
 __asm ldmxcsr mx
 __asm frstor saved
 return ok;
}
static __declspec(noinline) int ActorProneGround(C1CheckProneCall*m,C1ProneMutation*v,int already){
 unsigned char saved[108];uint32_t mx,nearMx=0x1f80;const unsigned short cw=0x027f;int ok;
 const float*origin=m->owner.entity.r.currentOrigin;float yaw=m->owner.entity.r.currentAngles[1];
 if(!C1MMP14_Vec(origin)||!isfinite(yaw)||fabsf(yaw)>3600||!ActorProneFence(m))return 0;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 v->state.ground=C1AP14_QueryRaw(m->owner.call->entity.slot,origin,15,24,yaw,&v->state.height,&v->state.bodyPitch,&v->state.feetPitch,already,1,NULL,ActorCheckProneCapsule,ActorCheckProneBox,1);
 if(already)v->weightsChanged=C1APR14_Weights(&v->state,0,v->weights);
 ok=isfinite(v->state.height)&&isfinite(v->state.bodyPitch)&&isfinite(v->state.feetPitch);
 __asm ldmxcsr mx
 __asm frstor saved
 return ok&&ActorProneFence(m);
}
static int ActorMapProneStage(C1MapSetReview*a,C1ActorXAnim*owner,const C1ProneMutation*v){
 c1XAnimCommand_t cmd={0};
 float f[3];
 unsigned i;
 memcpy(f,v->q.scalar_bits,sizeof(f));
 a->items=a->local;a->capacity=4;
 if(!C1XAnimStart(&a->tx,&owner->tree))return 0;
 for(i=v->update?0:2;i<5;i++){
  cmd.kind=i<2?C1XANIM_SET:C1XANIM_SET_WEIGHT;
  cmd.target=i<2?v->q.animation[i].ordinal:v->state.nodes[i-2];
  cmd.weight=i<2?f[0]:v->weights[i-2];cmd.blend=i<2?f[1]:.05f;cmd.rate=i<2?f[2]:1;
  if(!cmd.target||cmd.target>=C1GA_COUNT||
     !C1XAnimCommandStage(&a->tx,&cmd,cod1LocoResources.metadata))return 0;
 }
 return 1;
}
extern int MapSessionScriptedProne(const GscActorAnimationRequest*,int(*)(void*),void*,uint64_t,int);
/* A scripted note uses the same normal-record ownership as a scripted
 * goal. Pin its sparse leaf as well as the selection across callbacks.
 * The current receiver still has to own the validated instruction. */
static int ActorMapScriptedProne(C1ActorMapCommand*m,C1MapGoalOwner*saved,int finish){
 const unsigned i=m->lease.actorIndex;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const C1NormalRecord*p=cod1NormalRecords[i];
 const C1GARecord*r=cod1GenericActors+i;
 const c1XAnimRow_t*row;
 C1MapGoalOwner value;
 unsigned n;
 if(!p||cod1Actors[i].mapPath.frame||!ActorMapBlendClock(m)||
    ActorMapGoalCapture(&m->lease,&value)!=1||value.record!=p||
    !value.controller.lastSelectionFrame||value.controller.lastSelectionFrame>f->frame||
    value.tree!=f->identity||!(n=p->value.clip)||n>=C1GA_COUNT||
    p->clipNative!=cod1GenericSourceOrder.order[n]||
    !(row=C1XAnimGet(&cod1ActorXAnim[i].tree,n))||
    row->generation!=value.slot||row->registrationGeneration!=value.registration||
    memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))||
    memcmp(&row->server,r->nodes+n,sizeof(row->server))||
    (finish&&memcmp(saved,&value,sizeof(value))))return 0;
 if(!MapSessionScriptedProne(m->q,m->current,m->ctx,f->frame,finish))return 0;
 if(!finish)memcpy(saved,&value,sizeof(value));
 return 1;
}
static int ActorMapProneChange(C1ActorMapCommand*map,C1MapPoseCall*p,
 C1CheckProneCall*m,const C1ProneMutation*v){
 const cod1ActorLease_t*l=&m->owner.call->lease;
 const unsigned index=l->actorIndex;
 C1GARecord*r=cod1GenericActors+index;
 C1ActorXAnim*owner=cod1ActorXAnim+index;
 C1MapSetReview a={0};
 int ok=0,live,stage=0,borrowed=0;
 C1ActorPoseRead prior;
 C1MapGoalOwner selection;
 const int scripted=map&&!m->owner.actor.mapPath.frame;
 uint64_t identity=owner->identity;
 if(((map==NULL)==(p==NULL))||cod1MapReview||cod1GenericOperation.busy||!r->used||
    !ActorMapFaceBound(index)||!r->revision||r->revision==UINT64_MAX||
    !r->notify||!r->nodes||!r->names||
    !identity||identity!=r->notify->ownerIdentity||!ActorLeaseValid(l))goto done;
 if(map){
  if(map!=m->owner.call->mapCommand||map->triggerPose||map->q!=m->owner.call->source)goto done;
  /* Only the just-closed pose may back this VM instruction. Review
   * rechecks the trigger receipt on both sides of the external fence.
   * Keep physical time for the transition and leave the tree clock alone. */
  if(r->tick!=level.time){
   if(scripted||!map->q||map->q->method!=v->q.method||
      (v->q.method!=GSC_ACTOR_ANIMATION_PRONE_NODES&&v->q.method!=GSC_ACTOR_ANIMATION_ENTER_PRONE&&
       v->q.method!=GSC_ACTOR_ANIMATION_EXIT_PRONE&&v->q.method!=GSC_ACTOR_ANIMATION_UPDATE_PRONE)||
      !G_Cod1ActorReserveSettled()||!ActorMapTriggerPathEdit(map,r)||
      !ActorPoseReadBegin(&l->entity,map->now,&prior))goto done;
   map->triggerPose=&prior;borrowed=1;
  }
  if(!ActorMapReviewOwner(map,&a,0)||
     !(scripted?ActorMapScriptedProne(map,&selection,0):ActorMapPathCommandCurrent(map,0)))goto done;
 }else if(r->tick!=level.time||v->update||!ActorMapLookFrameCurrent(p)||memcmp(l,&p->clock.owner.lease,sizeof(*l)))goto done;
 stage=1;
 if(v->update||v->weightsChanged){
  if(!v->weightsChanged||!ActorMapProneStage(&a,owner,v)||
     !ActorMapReviewRows(&a,r,0)||!ActorMapInitialNodes(&a))goto done;
 }
 stage=2;
 /* The STEP call holds the Look read lease until the ground query
  * returns. Its callback checks that lease, the row and both revisions.
  * The outer publication check requires the lease to have closed. */
 if(map)cod1MapReview=&a;
 live=ActorProneFence(m);
 if(map)cod1MapReview=NULL;
 if(!live||owner->identity!=identity||!ActorMapFaceBound(index)||
    (map&&map->triggerPose!=(borrowed?&prior:NULL))||
    (map?!ActorMapReviewOwner(map,&a,1):!ActorMapLookFrameCurrent(p))||
    (a.tx.tree&&!ActorMapReviewRows(&a,r,1)))goto done;
 stage=3;
 if(map&&!(scripted?ActorMapScriptedProne(map,&selection,1):ActorMapPathCommandCurrent(map,1)))goto done;
 if(a.tx.tree){
  C1ActorXAnimCommand edit={0};
  if(!C1XAnimApply(&a.tx))goto done;
  edit.owner=owner;edit.source=edit.stage=r;edit.tx=a.tx;
  ActorXAnimPublishRows(&edit);ActorMapFaceProject(index);
  if(p){p->record=r->revision;p->tree=owner->tree.revision;}
 }
 ok=1;
done:
 if(borrowed)map->triggerPose=NULL;
 if(!ok)G_Printf("[map prone] refused owner=%u tick=%d method=%d stage=%d\n",
    l->entity.slot,level.time,v->q.method,stage);
 C1XAnimDiscard(&a.tx);if(a.items&&a.items!=a.local)free(a.items);
 return ok;
}
/* Only a live initial Actor command can project these five ordered edits.
 * Keep the calculated numeric state private until the same tree commits. */
static int ActorMapInitialProne(C1ActorMapCommand*map,C1CheckProneCall*m,const C1ProneMutation*v){
 C1MapSetReview a={0};
 const C1GARecord*r;
 int live,ok=0;
 if(!map||!v->update||!v->weightsChanged||v->q.method!=GSC_ACTOR_ANIMATION_UPDATE_PRONE||
    cod1MapReview||cod1GenericOperation.busy||m->owner.call->mapCommand!=map||
    m->owner.call->source!=map->q||!ActorMapInitialOwner(map,&a,0))return 0;
 r=cod1GenericActors+map->lease.actorIndex;
 if(!r->used)return 0;
 if(!ActorMapProneStage(&a,cod1ActorXAnim+map->lease.actorIndex,v))goto done;
 if(!ActorMapReviewRows(&a,r,0)||!ActorMapInitialNodes(&a))goto done;
 /* ActorLook owns the Actor/entity/graph snapshots through this callback. */
 cod1MapReview=&a;
 live=ActorProneFence(m);
 cod1MapReview=NULL;
 if(!live||!ActorMapInitialOwner(map,&a,1)||!ActorMapReviewRows(&a,r,1))goto done;
 ok=ActorMapInitialApply(map,&a);
done:
 C1XAnimDiscard(&a.tx);
 if(a.items!=a.local)free(a.items);
 return ok;
}
static int ActorProneRun(const GscActorAnimationRequest*input,const GscEntityRef*frameRef,int now,char*error,size_t cap,int(*current)(void*),void*ctx,C1ActorMapCommand*mapCommand,C1MapPoseCall*pose){
 C1ALCall call;C1CheckProneCall*m=NULL;C1ProneMutation v;cod1ActorLease_t lease;GscEntityRef ref;const void*borrowed;size_t bytes;unsigned i;int ok=0,query=0,frame=frameRef!=NULL;
 memset(&v,0,sizeof(v));
 if(frame){
  if(!ActorGoalBuffers(frameRef,sizeof(*frameRef),NULL,0,error,cap)||
     (!ActorGoalLease(frameRef,&lease)&&(!pose||current!=ActorMapLookFrameCurrent||!ActorMapDeathPoseLease(frameRef,&lease))))return 0;
  ref=*frameRef;
  if(!cod1Actors[lease.actorIndex].nativeData.actor.zeroCells[4]||(!pose&&cod1Actors[lease.actorIndex].nativeData.actor.proneTick==now))return 1;
  v.q.entity=ref;v.q.now_ms=now;v.q.runtime_identity=cod1Actors[lease.actorIndex].nativeData.actor.proneRuntime;v.q.catalog_identity=cod1Actors[lease.actorIndex].nativeData.actor.proneCatalog;
  borrowed=frameRef;bytes=sizeof(*frameRef);
 }else{
  if(!input||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorLookPrivate(input,sizeof(*input)))return 0;
  v.q=*input;ref=v.q.entity;now=v.q.now_ms;borrowed=input;bytes=sizeof(*input);
  if(v.q.precision_bits!=53||v.q.rounding||v.q.notify[0]||!(mapCommand?ActorMapAnimationLease(&ref,&lease,input,NULL):ActorGoalLease(&ref,&lease)))return 0;
  if(v.q.method==GSC_ACTOR_ANIMATION_PRONE_NODES){for(i=0;i<3;i++)if(!ActorGenericBinding(v.q.animation+i,v.q.runtime_identity))return 0;}
  else if(v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE){for(i=0;i<2;i++)if(!ActorGenericBinding(v.q.animation+i,v.q.runtime_identity))return 0;}
  for(i=0;i<(v.q.method==GSC_ACTOR_ANIMATION_PRONE_NODES?2u:v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE?3u:1u);i++){
   float f;memcpy(&f,v.q.scalar_bits+i,4);if(!isfinite(f)||fabsf(f)>600||((v.q.method!=GSC_ACTOR_ANIMATION_PRONE_NODES)&&f<0))return 0;
  }
 }
 if(!v.q.runtime_identity||!v.q.catalog_identity||!ActorLookBeginScope(&call,&ref,now,borrowed,bytes,frame?(const void*)&ref:(const void*)&v.q,current,ctx,mapCommand,pose?3:0))return 0;
 /* Check the same graph prerequisite before allocating a full world copy. */
 if(!cod1GenericActors[lease.actorIndex].used)goto done;
 m=calloc(1,sizeof(*m));if(!m)goto done;
 m->owner.call=&call;m->owner.actor=cod1Actors[lease.actorIndex];m->owner.entity=g_entities[ref.slot];m->owner.graph=cod1GenericActors[lease.actorIndex];memcpy(m->owner.sentients,cod1Sentients,sizeof(m->owner.sentients));
 cod1ActorLookOperation.stage=m;cod1ActorLookOperation.bytes=sizeof(*m);
 if(!m->owner.graph.used||m->owner.graph.runtime!=v.q.runtime_identity||m->owner.graph.catalog!=v.q.catalog_identity||memcmp(&m->owner.graph.lease,&lease,sizeof(lease))||!ActorProneFence(m))goto done;
 ActorProneRead(&m->owner.actor,&v.state);
 if(mapCommand&&v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE){
  /* The inactive method does not consume stored node bindings. Evaluate
   * the signed deadline once, before reading any correction coefficients. */
  v.update=C1APR14_Active(&v.state,now);
 }
 if(v.q.method!=GSC_ACTOR_ANIMATION_PRONE_NODES&&
    (mapCommand&&v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE?v.update:(frame||v.q.method==GSC_ACTOR_ANIMATION_ENTER_PRONE||v.state.start))){
  /* Exit does not consume any node or weight for a disabled transition. */
  if(!(v.q.method==GSC_ACTOR_ANIMATION_EXIT_PRONE&&v.state.disabled)&&
    (m->owner.actor.nativeData.actor.proneRuntime!=v.q.runtime_identity||m->owner.actor.nativeData.actor.proneCatalog!=v.q.catalog_identity||!v.state.nodes[0]||!v.state.nodes[1]||!v.state.nodes[2]))goto done;
 }
 if(!ActorProneMath(&v,frame,&query,mapCommand!=NULL)||(query&&!ActorProneGround(m,&v,query==2))||!ActorProneFence(m))goto done;
 if(pose||(mapCommand&&(m->owner.actor.mapPath.frame||cod1NormalRecords[lease.actorIndex]))){
  if(!ActorMapProneChange(mapCommand,pose,m,&v))goto done;
 }else if(v.update||v.weightsChanged){
  if(mapCommand){
   if(!ActorMapInitialProne(mapCommand,m,&v))goto done;
  }else if(!ActorGenericTransactionCore(&ref,v.q.runtime_identity,v.q.catalog_identity,now,borrowed,bytes,error,cap,ActorProneFence,m,ActorProneApply,&v,!frame))goto done;
 }else if(mapCommand&&(v.q.method==GSC_ACTOR_ANIMATION_PRONE_NODES||v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE)){
  /* The immediately preceding fence also covers numeric-only commits. */
  C1MapSetReview check={0};
  if(!ActorMapInitialOwner(mapCommand,&check,0)||
     !MapSessionInitialSet(input,current,ctx,1))goto done;
 }else if(!ActorProneFence(m))goto done;
 /* The tree owner closes all external callbacks before committing its tree.
  * Publish the paired numeric state immediately, without a new callback. */
 {c1apr14State_t before;ActorProneRead(&m->owner.actor,&before);
  if(frame||v.q.method==GSC_ACTOR_ANIMATION_PRONE_NODES||memcmp(&before,&v.state,sizeof(before)))
   ActorProneWrite(cod1Actors+lease.actorIndex,&v.state,v.q.runtime_identity,v.q.catalog_identity,now);
 }ok=1;
 if(!frame&&g_debugMove.integer>1)G_Printf("[417 prone] owner=%u tick=%d method=%u start=%d duration=%d fit=%d terrain=%.7g,%.7g,%.7g traces=%d\n",ref.slot,now,v.q.method,v.state.start,v.state.duration,v.state.ground,v.state.height,v.state.bodyPitch,v.state.feetPitch,m->owner.queryCount);
done:
 if(!ok&&error&&cap&&!error[0])snprintf(error,cap,"active prone owner/tree/ground refused method=%u",v.q.method);
 cod1ActorLookOperation.stage=NULL;cod1ActorLookOperation.bytes=0;cod1ActorLookOperation.busy=0;free(m);return ok;
}
static int ActorProneInvokeSelected(const GscActorAnimationRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx,C1ActorMapCommand*mapCommand){
 GscActorAnimationRequest q;int owned,ok;
 if(!input||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorLookPrivate(input,sizeof(*input))||ActorLookPrivate(error,cap))return 0;q=*input;
 owned=ActorControllerGenericSourceEnter(&input->entity,q.runtime_identity,q.catalog_identity,q.now_ms,input,sizeof(*input),current,ctx,&q,7);
 if(owned<0||(!owned&&!ActorControllerForeignMutationAllowed()))return 0;
 ok=ActorProneRun(input,NULL,q.now_ms,error,cap,owned?ActorControllerGenericSourceCurrent:current,owned?ActorControllerGenericSourceContext():ctx,mapCommand,NULL);
 return ActorControllerGenericSourceFinish(owned,ok);
}
static int ActorProneInvoke(const GscActorAnimationRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx){
 return ActorProneInvokeSelected(input,error,cap,current,ctx,NULL);
}
static int ActorProneFrame(const GscEntityRef*input,int now,int(*current)(void*),void*ctx){
 if(!ActorControllerForeignMutationAllowed())return 0;
 return ActorProneRun(NULL,input,now,NULL,0,current,ctx,NULL,NULL);
}

/* 4E633..4E67A. The current entity angles and position are already
 * linked. An EnterProne this tick does not consume this ground check. */
static int ActorMapProneFrame(C1MapPoseCall*p){
 const cod1ActorLease_t*l=&p->clock.owner.lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 GscEntityRef ref=l->entity;
 if(!a->nativeData.actor.zeroCells[4]||(!a->mapPath.frame&&!cod1NormalRecords[l->actorIndex]))return 1;
 return ActorMapPublishCurrent(p)&&ActorMapFaceBound(l->actorIndex)&&
    ActorProneRun(NULL,&ref,p->request.now,NULL,0,ActorMapLookFrameCurrent,p,NULL,p)&&
    ActorMapPublishCurrent(p);
}
