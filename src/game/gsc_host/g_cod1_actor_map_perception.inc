/* This private caller is available only in the tail of the synchronously
 * held UPDATE that published this very record. It cannot certify INIT, a
 * later frame, a replacement task or a copied request. No global capability. */
struct C1MapPerception {
 C1ControllerOperation *owner;
 C1ControllerOperation seal;
};
static int ActorMapPerceptionSame(const C1MapPerception*p){
 const C1ControllerOperation*o=&cod1ControllerOperation;
 return p&&p->owner==o&&o->busy&&!o->checking&&!o->cancelled&&
  o->kind==C1CTRL_UPDATE&&o->map.bank.program&&o->recordPointerBefore&&
  o->recordBefore.present&&o->recordBefore.updated==o->now&&!o->expected&&
  !cod1SpawnControllerScope.active&&!cod1PlacedControllerScope.active&&!cod1PlacedInitBusy&&
  !cod1FaceFrameOperation&&!cod1GenericOperation.busy&&!cod1NormalUpdate.busy&&
  !cod1ControllerProviderGate.parent&&!cod1ControllerProviderGate.pending&&
  R242ExactATRBytesEqual(o,&p->seal,sizeof(*o))&&ActorControllerScope(o)&&
  R242ExactATRBytesEqual(o->before,o->stage,sizeof(*o->before));
}
static int ActorMapPerceptionCurrent(const C1MapPerception*p){
 return ActorMapPerceptionSame(p)&&ActorControllerCurrent(p->owner)&&ActorMapPerceptionSame(p);
}
/* All callbacks have returned. Mirror only the fields just published by
 * ActorSightStore and its binding. A different actor byte is a failure. */
static void ActorMapSightMirror(const C1MapPerception*p,const cod1ActorRecord_t*a,unsigned j,int goal){
 C1ControllerOperation*o=p->owner;
 cod1ActorRecord_t*b=o->before,*s=o->stage;
 b->observations.row[j]=s->observations.row[j]=a->observations.row[j];
 b->observationTargets[j]=s->observationTargets[j]=a->observationTargets[j];
 if(goal){
  b->rawGoalCell07e4=s->rawGoalCell07e4=a->rawGoalCell07e4;
  memcpy(b->goalObservationTail,a->goalObservationTail,3*sizeof(uint32_t));
  memcpy(s->goalObservationTail,a->goalObservationTail,3*sizeof(uint32_t));
 }
}
static int ActorMapThreatSelect(const C1MapPerception*p,const cod1ActorLease_t*l,
 unsigned team,unsigned opponent){
 C1ControllerOperation*o;
 const cod1ActorRecord_t*a;
 cod1ActorRecord_t*b,*s;
 if(!p||cod1Sight||l!=&cod1ControllerOperation.lease||!ActorMapPerceptionSame(p))return 0;
 o=p->owner;a=cod1Actors+l->actorIndex;b=o->before;s=o->stage;
 /* Callback free. The observer and target Sentients are live and are
  * never restored from actor staging. The timer belongs to the actor. */
 if(!ActorThreatUpdate(l,team,opponent))return 0;
 b->nativeThreatCount7c8=s->nativeThreatCount7c8=a->nativeThreatCount7c8;
 b->scriptedController.timer34=s->scriptedController.timer34=a->scriptedController.timer34;
 b->scriptedController.revision=s->scriptedController.revision=a->scriptedController.revision;
 return ActorMapPerceptionSame(p);
}
static int ActorMapPerceptionRun(C1ControllerOperation*o,char*error,size_t cap){
 C1MapPerception p;
 if(o!=&cod1ControllerOperation||cod1Sight||!o->map.bank.program||o->kind!=C1CTRL_UPDATE)return 0;
 p.owner=o;memcpy(&p.seal,o,sizeof(p.seal));
 return ActorMapPerceptionSame(&p)&&
  ActorVisibilityProcess(&o->lease,error,cap,&p)&&ActorMapPerceptionCurrent(&p)&&
  ActorThreatProcess(&o->lease,error,cap,&p)&&ActorMapPerceptionCurrent(&p);
}
