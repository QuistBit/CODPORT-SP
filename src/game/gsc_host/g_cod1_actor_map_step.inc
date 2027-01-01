#include "../cod1_gsc/gsc_map_ordinary_source.h"
/* Phase six reopens the just-prepared clock without executing Begin again.
 * Use the real closed frame for controller authority. Never publish it as
 * an open VM frame, or allow the phase-two/three API to grant this call. */
extern C1MCRequest G_Cod1MapStepView(const cod1ActorBankOwner_t*,const GscActorScriptedControllerHost*,
 const GscActorControllerRequest*,const GscActorControllerAnimationServices*,int(*)(void*),
 void*,int,const cod1ActorLease_t*,uint64_t,uint64_t);
/* A normal animation note can rebuild the DObj. The currently selected
 * motion and the open clock have to survive both sides of that method.
 * The caller checks the model against the proper before/after image. */
static int ActorMapOrdinaryFrame(const C1ControllerAnimationOperation*o){
 const C1MapControllerStep*m=&o->map;
 const cod1ActorLease_t*l=&o->lease;
 const GscActorControllerRequest*q=&o->q;
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a;
 const C1FaceFrame*f;
 if(i>=COD1_ACTOR_CAPACITY||!GscMapControllerSource(q->locomotion_source)||
    cod1NormalRecords[i]||m->address||cod1ControllerOperation.busy||
    cod1NormalOperation.busy||cod1NormalUpdate.busy)return 0;
 a=cod1Actors+i;f=cod1FaceFrames+i;
 return ActorLocomotionAnimationScope(a,q)&&ActorMapRouteGoal(l,a)&&
    !a->modelBusy&&!a->modelMethodBusy&&!a->spatial.busy&&a->dobj.present&&!a->dobj.busy&&
    (!(a->nativeData.entity.nativeEntityFlags&0x10000u)||
     (q->locomotion_source==GSC_MAP_DEATH&&ActorMapDeathPlayback(a)))&&
    a->scriptedController.revision==o->controllerRevision&&a->scriptedController.selectionSerial==m->selection&&
    (q->locomotion_source==GSC_MAP_DEATH?ActorMapDeathSource(a):ActorMapControllerStack(a))&&
    a->scriptedAux.actorSerial==l->serial&&a->scriptedAux.revision==m->aux&&
    a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&f->frame==m->frame.generation&&
    f->gameFrame==m->frame.gameFrame&&f->tick==o->now;
}
static int ActorMapStepOwner(const C1ControllerAnimationOperation*o){
 const C1MapControllerStep*m=&o->map;
 const cod1ActorLease_t*l=&o->lease;
 unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*c;
 const C1FaceFrame*f;
 const C1NormalRecord*r;
 const C1GARecord*g;
 C1MCOperation read={0};
 const GscActorControllerRequest*q=&o->q;
 C1MCRequest live;
 if(!m->mapped)return !cod1GenericMapOwner.program;
 if(o!=&cod1ControllerAnimation||!o->busy||o->cancelled||!m->frame.generation||i>=COD1_ACTOR_CAPACITY||
    o->vm_running||o->epoch!=cod1EntityEpoch||!o->input||!o->borrowed||
    memcmp(o->input,q,sizeof(*q))||memcmp(o->borrowed,&o->api,sizeof(o->api))||
    o->now!=level.time||m->frame.stage||(q->locomotion_source&&!GscMapControllerSource(q->locomotion_source))||!m->selection||
    o->resources!=cod1ScriptedResources.revision||q->actor_serial!=l->serial||
    q->now_ms!=m->frame.now||q->frame_generation!=m->frame.generation||
    q->runtime_identity!=m->frame.binding.key.runtime||q->catalog_identity!=m->frame.binding.key.catalog||
    !ActorRefEqual(&q->entity,&l->entity)||memcmp(l,&m->owner.lease,sizeof(*l))||cod1MapActorCall||
    cod1ControllerOperation.busy||cod1NormalOperation.busy||cod1NormalUpdate.busy||actorStop.busy)return 0;
 live=G_Cod1MapStepView(&m->frame.binding.bank,&cod1ControllerHost,o->input,o->borrowed,o->current,o->context,
                         0,l,m->owner.identity,m->selection);
 if(!live.generation||memcmp(&live,&m->frame,sizeof(live)))return 0;
 read.q=&live;read.owner=m->owner;
 if(!ActorMapClockOwner(&read))return 0;
 a=cod1Actors+i;c=&a->scriptedController;f=cod1FaceFrames+i;r=cod1NormalRecords[i];g=cod1GenericActors+i;
 if(q->locomotion_source)
  return !memcmp(&a->dobj,&o->dobj,sizeof(o->dobj))&&ActorMapOrdinaryFrame(o);
 if(!a->dobj.present||a->dobj.busy||memcmp(&a->dobj,&o->dobj,sizeof(o->dobj))||
    a->modelBusy||a->modelMethodBusy||a->spatial.busy||a->nativeData.entity.nativeEntityFlags&0x10000u||
    !ActorMapScriptedStartDomain(l,a,r)||memcmp(&a->goal,&m->goal,sizeof(a->goal))||
    a->goalGraphReceipt!=m->goalGraph||a->initialGoalAssignment!=m->initialGoal||
    c->currentSource!=4||c->revision!=o->controllerRevision||
    c->selectionSerial!=m->selection||c->lastSelectionFrame!=live.generation||
    a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=9||
    a->critical.top!=1||a->critical.stack[1]!=9||a->critical.command_count||
    a->scriptedAux.actorSerial!=l->serial||a->scriptedAux.revision!=m->aux||
    !EntityLinkScripted(a)||a->scriptedAux.record!=FRESH_AUX_OWNED||
    a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||
    f->frame!=live.generation||f->gameFrame!=live.gameFrame||f->tick!=o->now||
    !r||r!=m->address||memcmp(r,&m->record,sizeof(*r))||!r->present||!r->revision||
    memcmp(&r->lease,l,sizeof(*l))||r->created!=o->now||r->updated!=-1||r->clockSelection||
    r->runtime!=g->runtime||r->catalog!=g->catalog||r->resources!=o->resources||
    !r->value.clip||r->value.clip>=C1GA_COUNT||!C1ASR14_Record(&r->value)||
    r->clipNative!=cod1GenericSourceOrder.order[r->value.clip])return 0;
 return 1;
}
#include "g_cod1_actor_map_attachment.inc"
static int ActorMapStepBegin(C1ControllerAnimationOperation*o){
 C1MapControllerStep*m=&o->map;
 unsigned i=o->lease.actorIndex;
 const cod1ActorRecord_t*a;
 const C1FaceFrame*f;
 if(!cod1GenericMapOwner.program)return 1;
 if(i>=COD1_ACTOR_CAPACITY||m->mapped||cod1MapActorCall||cod1GenericOperation.busy)return 0;
 a=cod1Actors+i;f=cod1FaceFrames+i;
 if(!f->identity||!f->done||f->open||f->count||f->nextNote||!a->dobj.present||
    (o->q.locomotion_source?!ActorLocomotionAnimationScope(a,&o->q):!(m->address=cod1NormalRecords[i])))return 0;
 m->mapped=1;m->owner.lease=o->lease;m->owner.identity=f->identity;
 m->selection=a->scriptedController.selectionSerial;m->aux=a->scriptedAux.revision;
 if(m->address){
  memcpy(&m->record,m->address,sizeof(m->record));
  memcpy(&m->goal,&a->goal,sizeof(m->goal));
  m->goalGraph=a->goalGraphReceipt;m->initialGoal=a->initialGoalAssignment;
 }
 m->frame=G_Cod1MapStepView(&cod1GenericMapOwner,&cod1ControllerHost,o->input,o->borrowed,o->current,o->context,
                            1,&o->lease,m->owner.identity,m->selection);
 return m->frame.generation&&ActorMapStepOwner(o);
}
static int ActorMapStepCallBound(const C1FaceFrameCall*c){
 const C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
 return c&&o->busy&&o->map.mapped&&!cod1MapActorCall&&!o->framePermit&&!o->cancelled&&!o->checking&&
    c->current==ActorControllerAnimationCurrent&&c->ctx==o&&c->now==o->now&&
    o->frameCurrent==c->current&&o->frameContext==c->ctx&&
    ActorRefEqual(&c->owner,&o->frameOwner)&&ActorRefEqual(&c->owner,&o->q.entity)&&
    !memcmp(&c->lease,&o->lease,sizeof(o->lease));
}
static int ActorMapStepFrame(const C1FaceFrameCall*c){
 const C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
 return ActorMapStepCallBound(c)&&cod1FaceFrameOperation==c&&cod1GenericOperation.busy&&
    !cod1GenericOperation.cancelled&&!c->stage.nodes&&c->tree==cod1GenericActors+c->lease.actorIndex&&
    c->treeIdentity==o->map.owner.identity&&ActorMapStepOwner(o)&&
    !memcmp(&o->map.before,&cod1ActorXAnim[c->lease.actorIndex].tree,sizeof(o->map.before));
}
