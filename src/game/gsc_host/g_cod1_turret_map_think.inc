/* The native type-10 due handler belongs to the entity visit, after VM
 * advancement. A budget break resumes at the next owner in g_main. */
#include "../bg_cod1_turret_initial_pose14.h"
#include "../bg_cod1_turret_unoccupied14.h"
extern int G_Cod1GscPlacedGunEvent(const cod1ActorBankOwner_t*,const GscEntityRef*,int,int);
extern int G_Cod1GscScriptedGunCurrent(const cod1ActorBankOwner_t *);
static int TurretScriptedMapSelected(void){
    return ActorGenericMapMatches(&cod1GenericMapOwner)&&
        G_Cod1GscScriptedGunCurrent(&cod1GenericMapOwner);
}
typedef struct C1TGunTurn_s C1TGunTurn;
static int TurretGunnerCurrent(const C1TGunTurn*);
extern uint64_t G_Cod1MapBodyPhysical(const GscEntityRef*);
typedef struct {
 cod1ActorLease_t target;
 uint64_t body;
} C1TDetached;
typedef struct {
 C1TGunTurn*gunner;
 C1TRecord *live,gun;
 GscEntityRef request;
 unsigned detached;
 C1TDetached skipped[3];
 C1TARecord animation;
 gentity_t body;
 uint64_t program,bank,epoch;
 int now,frame,previous,scan;
 int(*scriptCurrent)(void*);
 void*scriptContext;
 const c1mrResource_t*model;
} C1TMapTurn;
static int TurretTurnScope(const C1TMapTurn*t){
 return t->epoch&&cod1TurretFrameBusyEpoch==t->epoch&&t->epoch==cod1EntityEpoch&&
   cod1EntityReady&&!level.spawning&&!level.restarted&&level.framenum==t->frame&&
   t->now==level.time&&t->previous==level.previousTime&&t->program==cod1GenericMapOwner.program&&
   t->bank==cod1GenericMapPeer&&
   (t->scriptCurrent?TurretScriptedMapSelected():TurretMapGunSelected())&&
   !cod1TurretBusy&&!cod1TurretAnimationOperation.busy&&
   (t->scriptCurrent ?
    t->model&&!t->gunner&&!TurretFind(&t->gun.owner)&&t->scriptCurrent(t->scriptContext)==1 :
    cod1TurretResourceEpoch==t->epoch&&TurretFind(&t->gun.owner)==t->live);
}
static void TurretTurnRead(C1TMapTurn*t){
 t->gun=*t->live;
 t->body=g_entities[t->gun.owner.slot];
 if(!t->scriptCurrent)t->animation=cod1TurretAnimations[t->live-cod1Turrets];
}
/* 72F60 clears the relations and team, not the physical slot. After
 * 4D66D the same allocation belongs to a body, not a point target.
 * Neither an unconfirmed death nor a stale body index grants a skip. */
static int TurretDetachedRead(const GscEntityRef*ref,C1TDetached*v){
 unsigned k;
 const cod1ActorRecord_t*a;
 cod1ActorLease_t live;
 if(!G_Cod1EntitySameAllocation(ref))return 0;
 k=cod1SentientByEntity[ref->slot];
 if(BodyAllocationHeld(ref)){
  if(k||!(v->body=G_Cod1MapBodyPhysical(ref)))return -1;
  v->target.entity=*ref;
  return 1;
 }
 if(!k||k>COD1_SENTIENT_CAPACITY||cod1Sentients[k-1].defaults.team!=4)return 0;
 if(!SentientLeaseForEntity(ref,&v->target))return -1;
 if(v->target.kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
 a=cod1Actors+v->target.actorIndex;
 if(a->alive)return 0;
 return a->spatial.linked&&a->scriptedController.timer28==401&&
   ActorClockLease(ref,&live)&&!memcmp(&live,&v->target,sizeof(live))&&ActorMapDeathSource(a)?1:-1;
}
static int TurretTurnDetached(C1TMapTurn*t,const GscEntityRef*ref){
 C1TDetached v={0};
 int result=TurretDetachedRead(ref,&v);
 if(result!=1)return result;
 /* At most the active target, the script request and the prior attacker. */
 if(t->detached>=sizeof(t->skipped)/sizeof(*t->skipped))return -1;
 t->skipped[t->detached++]=v;
 return 1;
}
static int TurretDetachedCurrent(const C1TMapTurn*t){
 for(unsigned i=0;i<t->detached;i++){
  const C1TDetached*saved=t->skipped+i;
  C1TDetached v={0};
  if(TurretDetachedRead(&saved->target.entity,&v)!=1||saved->body!=v.body||
     (!v.body&&memcmp(&saved->target,&v.target,sizeof(v.target))))return 0;
 }
 return 1;
}
static int TurretTurnCurrent(void*ctx){
 const C1TMapTurn*t=ctx;
 return TurretTurnScope(t)&&(!t->detached||TurretDetachedCurrent(t))&&
   (!t->gunner||TurretGunnerCurrent(t->gunner))&&
   !memcmp(t->live,&t->gun,sizeof(t->gun))&&
   !memcmp(g_entities+t->gun.owner.slot,&t->body,sizeof(t->body))&&
   (t->scriptCurrent||!memcmp(cod1TurretAnimations+(t->live-cod1Turrets),&t->animation,sizeof(t->animation)));
}
/* GAME22630 sees tag_aim first, then tag_butt, on the same prepared
 * local skeleton. Missing tags end the scheduled turn before tracing. */
static int TurretTurnRestPlan(const C1TMapTurn*t,C1TI14Plan*plan){
 const c1tpStaticPose_t*p=&t->gun.pose;
 int pair[2]={-1,-1};
 if(t->gun.poseTick!=t->now||!p->bones||p->bones>=C1MR_BONES_MAX||
    p->bones!=t->model->skeleton.boneCount||(!t->scriptCurrent&&p->bones!=13))return -1;
 for(unsigned j=0;j<2;j++){
  const char*name=j?"tag_butt":"tag_aim";
  for(unsigned i=0;i<p->bones;i++)if(!strcmp(t->model->skeleton.boneName[i],name)){
   if(pair[j]>=0)return -1;
   pair[j]=(int)i;
  }
  if(pair[j]<0)return 0;
 }
 return C1TI14_Prepare(t->body.r.currentOrigin,t->body.r.currentAngles,
          p->p[pair[0]],p->p[pair[1]],plan)?1:-1;
}
static int TurretTurnFirst(C1TMapTurn*t){
 C1TI14Plan plan;
 cod1SpatialTraceQuery_t q={0},sent;
 trace_t hit;
 int state=TurretTurnRestPlan(t,&plan);
 if(state<=0)return !state&&TurretTurnCurrent(t);
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.contentsMask=0x11;q.passEntity[0]=(int)t->gun.owner.slot;q.passEntity[1]=ENTITYNUM_NONE;
 memcpy(q.start,plan.start,12);
 for(int i=0;i<31;i++){
  if(!TurretTurnCurrent(t))return 0;
  memcpy(q.end,plan.end[i],12);sent=q;
  memset(&hit,0xff,sizeof(hit));
  if(trap_Cod1SpatialPointTrace(&sent,&hit)!=COD1_SPATIAL_OK||
     !TurretTurnCurrent(t)||memcmp(&sent,&q,sizeof(q))||
     !(hit.fraction>=0&&hit.fraction<=1))return 0;
  if(hit.fraction<1){
   t->live->restPitch=plan.pitch[i]; /* Includes the negative zero at i=0. */
   return 1;
  }
 }
 return 1;
}
/* GAME20ED0 clears the active reference. The GSC request at +10,
 * last target point and change time remain independent. */
static void TurretTurnClear(c1ttState_t*s){
 s->trackingState=0;s->targetIdentity=0;s->hasTarget=0;s->flags&=~0x48u;
}
static int TurretTurnSteer(const C1TRecord*r,c1ttState_t*s,float pitch,float yaw,int weapon){
 float p[3]={s->pitch,s->yaw,s->pitchCorrection};
 if(!C1TU14_Steer(p,&s->flags,s->pitchLimit,pitch,yaw,
         weapon?r->config.pitchRate:200.f,weapon?r->config.yawRate:200.f))return 0;
 s->pitch=p[0];s->yaw=p[1];s->pitchCorrection=p[2];
 return 1;
}
static double TurretTurnDistance(const float*a,const float*b){
 float v[3];
 if(!C1TI14_Vector(a,0x49742400)||!C1TI14_Vector(b,0x49742400))return -1;
 for(int k=0;k<3;++k)v[k]=a[k]-b[k];
 return ((double)v[2]*v[2]+(double)v[1]*v[1])+(double)v[0]*v[0];
}
static int TurretTurnRange(const float*a,const float*b,float limit){
 double d=TurretTurnDistance(a,b);
 if(d<0||!(limit>=0&&limit<=FLT_MAX))return -1;
 return d<limit;
}
/* 224DC checks range before looking for a Sentient. 21940 changes
 * the active identity before the angle test, even when aim fails. */
static int TurretTurnPoint(const C1TMapTurn*t,c1ttState_t*s,const GscEntityRef*target,
                           const float*point,int fire){
 float aim[2];
 c1ttTransition_t edge;
 uint64_t identity=((uint64_t)target->generation<<32)|((uint64_t)target->slot+1);
 if(!C1TT_BeginTarget(s,identity,t->now))return 0;
 if(!C1TT_Aim(&t->gun.config,t->gun.flash.position,point,t->body.r.currentAngles,aim))
  return C1TT_RejectTarget(s);
 return C1TT_Tick(&t->gun.config,s,aim,point,fire,t->now,&edge);
}
/* Borrowing a current head must not turn a replacement in the same
 * slot into this turn's target. Keep the Sentient and base position. */
typedef struct {
 C1TMapTurn *turn;
 cod1ActorLease_t lease;
 float origin[3];
 GscSpatialNativeRequest eye;
 int falling;
} C1TTargetRead;
static int TurretTurnAttached(const C1TTargetRead*v,cod1ActorLease_t*l){
 return ActorMapDeathSightLease(&v->lease.entity,l)&&!memcmp(l,&v->lease,sizeof(*l));
}
static int TurretTurnTargetCurrent(void*ctx){
 const C1TTargetRead*v=ctx;
 cod1ActorLease_t l;
 return TurretTurnCurrent(v->turn)&&ActorLeaseValid(&v->lease)&&
   (v->falling?TurretTurnAttached(v,&l):
      v->lease.kind!=COD1_ACTOR_LEASE_ACTOR||cod1Actors[v->lease.actorIndex].alive)&&
   !memcmp(g_entities[v->lease.entity.slot].r.currentOrigin,v->origin,sizeof(v->origin));
}
/* The borrowed GET_EYE is private to this target on this turn. A
 * copied request, another receiver, a gunner's own head or a use
 * probe cannot borrow the opponent's attached death pose. */
static int TurretTurnEyeReceiver(const GscSpatialNativeRequest*q,int now,
 int(*current)(void*),void*ctx,cod1ActorLease_t*l){
 const C1TTargetRead*v=ctx;
 return current==TurretTurnTargetCurrent&&v&&v->falling&&q==&v->eye&&v->turn&&
   v->turn->now==now&&q->now_ms==now&&q->kind==GSC_SPATIAL_GET_EYE&&
   ActorRefEqual(&q->receiver,&v->lease.entity)&&TurretTurnAttached(v,l);
}
static int TurretTurnTargetEye(C1TTargetRead*v,float eye[3]){
 const int now=v->turn->now;
 v->falling=v->lease.kind==COD1_ACTOR_LEASE_ACTOR&&v->lease.actorIndex<COD1_ACTOR_CAPACITY&&
   !cod1Actors[v->lease.actorIndex].alive;
 if(!TurretTurnTargetCurrent(v))return 0;
 if(v->falling){
  GscSpatialNativeResult result={0};
  int ok;
  memset(&v->eye,0,sizeof(v->eye));
  v->eye.kind=GSC_SPATIAL_GET_EYE;v->eye.receiver=v->lease.entity;v->eye.now_ms=now;
  ok=ActorEyeInvoke(NULL,&v->eye,&result,NULL,0,TurretTurnTargetCurrent,v);
  v->eye.kind=0;
  if(!ok||result.kind!=GSC_SPATIAL_RESULT_VECTOR)return 0;
  memcpy(eye,result.vector,12);
 }else if(!TurretTargetEye(&v->lease,now,TurretTurnTargetCurrent,v,eye))return 0;
 return TurretTurnTargetCurrent(v)&&TurretTargetEyeCurrent(&v->lease,now,eye);
}
static int TurretTurnAxis(const C1TMapTurn*t,float pivot[3],float forward[3]){
 const c1tpStaticPose_t*p=&t->gun.pose;
 const float zero[3]={0};
 float axis[3][3];
 int bone=-1;
 if(t->gun.poseTick!=t->now||!p->bones||p->bones>=C1MR_BONES_MAX||
    p->bones!=t->model->skeleton.boneCount||(!t->scriptCurrent&&p->bones!=13))return 0;
 for(unsigned i=0;i<p->bones;i++)if(!strcmp(t->model->skeleton.boneName[i],"tag_aim")){
  if(bone>=0)return 0;
  bone=(int)i;
 }
 return bone>=0&&C1TP_Axis(p->q[bone],axis)&&
   C1NSO_Transform(t->body.r.currentOrigin,t->body.r.currentAngles,p->p[bone],pivot)&&
   C1NSO_Transform(zero,t->body.r.currentAngles,axis[0],forward);
}
static int TurretTurnSentient(C1TMapTurn*t,c1ttState_t*s,const GscEntityRef*target,
                              int fire,int convergence){
 C1TTargetRead read;
 float eye[3],pivot[3],forward[3];
 uint64_t id=((uint64_t)target->generation<<32)|((uint64_t)target->slot+1);
 read.turn=t;
 if(!SentientLeaseForEntity(target,&read.lease))return -1;
 memcpy(read.origin,g_entities[target->slot].r.currentOrigin,12);
 if(!TurretTurnTargetEye(&read,eye))return -1;
 if(convergence&&(!s->hasTarget||id!=s->targetIdentity||!(s->flags&8u))&&
    !TurretTurnAxis(t,pivot,forward))return -1;
 return C1TT_TrackSentient(&t->gun.config,s,id,t->now,fire,convergence,t->gun.flash.position,
          read.origin,eye,t->body.r.currentAngles,pivot,forward);
}
static int TurretTurnManual(C1TMapTurn*t,c1ttState_t*s){
 const C1TRecord*r=&t->gun;
 const GscEntityRef*target=&t->request;
 int inRange=0;
 if(target->epoch){
  if(target->epoch!=t->epoch||!target->generation||target->slot>=ENTITYNUM_WORLD)return 0;
  if(G_Cod1EntitySameAllocation(target)){
   const float*point=g_entities[target->slot].r.currentOrigin;
   inRange=TurretTurnRange(point,t->body.r.currentOrigin,r->placed.rangeSquared);
   if(inRange<0)return 0;
   if(inRange){
    if(!cod1SentientByEntity[target->slot])
     return TurretTurnPoint(t,s,target,point,!!(s->flags&4u));
    /* 225CF forces zero convergence for a manually designated Sentient. */
    int result=TurretTurnSentient(t,s,target,!!(s->flags&4u),0);
    if(result)return result>0;
   }
  }
 }
 if(r->actor.epoch&&target->epoch&&G_Cod1EntitySameAllocation(target))
  return TurretTurnSteer(r,s,0,0,1);
 TurretTurnClear(s);
 return 1;
}
#include "g_cod1_turret_map_auto.inc"
#include "g_cod1_turret_map_gunner.inc"
static int TurretTurnDecide(C1TMapTurn*t,c1ttState_t*s,C1TGunTurn*g){
 const C1TRecord*r=&t->gun;
 if(!C1TT_State(s)||!C1TT_Config(&r->config)||s->lastTickMs>t->now-50||
    s->pitch!=r->controls[0]||s->yaw!=r->controls[1]||s->pitchCorrection!=r->controls[2])return 0;
 t->scan=r->scan78;
 /* Filter only the current decision. Keep +10 in the gun, and let
  * the regular commit deliver any transition after the decision. */
 t->request=r->target;
 if(t->request.epoch&&t->request.epoch==t->epoch&&t->request.generation&&
    t->request.slot<ENTITYNUM_WORLD){
  int lost=TurretTurnDetached(t,&t->request);
  if(lost<0)return 0;
  if(lost)t->request=(GscEntityRef){0};
 }
 if(s->hasTarget){
  GscEntityRef active;
  if(TurretTurnActive(t,s,&active,0)>0){
   int lost=TurretTurnDetached(t,&active);
   if(lost<0||(lost&&s->targetChangedMs>t->now))return 0;
   if(lost)TurretTurnClear(s);
  }
 }
#ifdef COD1_TURRET_WEAPON
 if((!t->scriptCurrent||r->playerSerial)&&r->actor.epoch&&!r->actor.slot){
  TurretTurnClear(s);
  return TurretPlayerAim(t->live,s);
 }
#endif
 if((s->flags&3u)==2u)return TurretTurnAutomatic(t,s);
 if(r->actor.epoch)return TurretGunnerDecide(t,s,g);
 if(s->flags&1u)return TurretTurnSteer(r,s,r->restPitch,0,0);
 return TurretTurnManual(t,s);
}
/* A spawned gun has its own allocation lease and no bipod AnimationTree.
 * Capture a read-only turn under the factory's callback. Feed the same
 * rest trace, opposing-team scan, sight and steering code as a placed gun.
 * The caller alone publishes the schedule, controls and state change. */
static int TurretScriptedDue(C1TRecord *record,const c1mrResource_t *model,
 int first,int(*current)(void*),void*ctx){
 C1TMapTurn t={0};
 C1TRecord r;
 C1TGunTurn gunner={0};
 c1ttState_t step;
 int ok=0;
 if(!record||!model||!current||cod1TurretFrameBusyEpoch||!record->used||
    !record->owner.epoch||!G_Cod1EntitySameAllocation(&record->owner)||
    (unsigned)first>1||current(ctx)!=1)return 0;
#ifdef COD1_TURRET_WEAPON
 if(record->actor.epoch&&(first||!record->playerSerial||!TurretPlayerAttached(record)))return 0;
#else
 if(record->actor.epoch)return 0;
#endif
 r=*record;
 t.live=&r;t.epoch=r.owner.epoch;t.now=level.time;
 t.previous=level.previousTime;t.frame=level.framenum;
 t.program=cod1GenericMapOwner.program;t.bank=cod1GenericMapPeer;
 t.scriptCurrent=current;t.scriptContext=ctx;t.model=model;
 cod1TurretFrameBusyEpoch=t.epoch;
 r.poseTick=t.now;
 if(!C1TP_BuildPose(model,r.controls,0,&r.pose))goto done;
 TurretTurnRead(&t);
 if(!TurretTurnCurrent(&t))goto done;
 if(first){
  if(!TurretTurnFirst(&t))goto done;
 }else{
  if(!C1TP_WorldMuzzle(&r.pose,t.body.r.currentOrigin,t.body.r.currentAngles,&r.flash))goto done;
  t.gun.flash=r.flash;
  step=r.tracking;
  if(!TurretTurnDecide(&t,&step,&gunner)||t.gunner||!TurretTurnCurrent(&t))goto done;
  step.lastTickMs=t.now;
  r.tracking=step;r.scan78=t.scan;
  r.controls[0]=step.pitch;r.controls[1]=step.yaw;r.controls[2]=step.pitchCorrection;
  if(!C1TP_BuildPose(model,r.controls,0,&r.pose)||
     !C1TP_WorldMuzzle(&r.pose,t.body.r.currentOrigin,t.body.r.currentAngles,&r.flash))goto done;
 }
 if(TurretTurnScope(&t)&&!memcmp(g_entities+r.owner.slot,&t.body,sizeof(t.body))){
  *record=r;ok=1;
 }
done:
 if(cod1TurretFrameBusyEpoch==t.epoch)cod1TurretFrameBusyEpoch=0;
 return ok;
}
static int TurretTurnRegular(C1TMapTurn*t){
 C1TRecord*r=t->live;
 c1ttState_t step=r->tracking;
 C1TGunTurn g={0};
 int change;
 if(!TurretShotDue(r,t->now,TurretTurnCurrent,t))return 0;
 /* The tail may only change the loop field of this entity. */
 t->body.s.loopSound=g_entities[t->gun.owner.slot].s.loopSound;
 if(!TurretTurnCurrent(t)||!TurretTurnDecide(t,&step,&g)||!TurretTurnCurrent(t))return 0;
 if(t->gunner&&!TurretGunnerCommit(t,&g))return 0;
 change=(step.trackingState==0)!=(r->tracking.trackingState==0);
 step.lastTickMs=t->now;r->tracking=step;r->scan78=t->scan;
 r->controls[0]=step.pitch;r->controls[1]=step.yaw;r->controls[2]=step.pitchCorrection;
 if(memcmp(r->controls,t->gun.controls,sizeof(r->controls))&&!TurretPrepare(r,t->now))return 0;
 if(g.release){
  GscTurretReply reply={0};
  if(change||!TurretActorStop(&g.owner,t->now,&reply)||
     reply.kind!=GSC_TURRET_RESULT_OWNER_RELEASED||!ActorRefEqual(&reply.entity,&r->owner))return 0;
 }
 TurretTurnRead(t);
 if(!TurretTurnCurrent(t))return 0;
 if(g.release)return G_Cod1GscPlacedGunEvent(&cod1GenericMapOwner,&t->gun.owner,t->now,1)&&
                    TurretTurnCurrent(t);
 return !change||(G_Cod1GscPlacedGunEvent(&cod1GenericMapOwner,&t->gun.owner,t->now,0)&&
                   TurretTurnCurrent(t));
}
static int TurretPlacedDue(C1TRecord*r,int next,int handler){
 C1TMapTurn turn={0};
 int ok,first=r->handler==13;
 turn.model=&cod1TurretModel;turn.live=r;turn.epoch=r->owner.epoch;turn.now=level.time;
 turn.previous=level.previousTime;turn.frame=level.framenum;
 turn.program=cod1GenericMapOwner.program;turn.bank=cod1GenericMapPeer;
 cod1TurretFrameBusyEpoch=turn.epoch;
 r->due=next;r->handler=handler;
 ok=TurretPrepare(r,turn.now);
 if(ok){
  TurretTurnRead(&turn);
  ok=TurretTurnCurrent(&turn)&&(first?TurretTurnFirst(&turn):TurretTurnRegular(&turn))&&
     TurretTurnScope(&turn);
 }
 if(cod1TurretFrameBusyEpoch==turn.epoch)cod1TurretFrameBusyEpoch=0;
 return ok;
}
/* A placed gun may run its initial cast and settle before the navigation
 * graph snapshots the map. Carry only the outputs of that idle transition.
 * A script, mount or failed turn must never enroll a gun again. */
static void TurretIdleAdvance(C1TMaskRecord*m,const C1TRecord*r,const GscEntityRef*ref,
                              int first,int ok){
 C1TRecord*saved=&m->owner;
 if(!m->valid||memcmp(&saved->owner,ref,sizeof(*ref)))return;
 if(!ok||r!=TurretFind(ref)||r->actor.epoch||r->target.epoch||r->animated||
    r->tracking.flags!=0x1003u||r->handler!=12||r->due!=level.time+50||
    r->poseTick!=level.time){
  m->valid=0;
  return;
 }
 saved->due=r->due;saved->handler=r->handler;
 saved->poseTick=m->body.s.cod1TurretTick=r->poseTick;
 if(first)saved->restPitch=r->restPitch;
 else{
  saved->tracking.lastTickMs=r->tracking.lastTickMs;
  saved->tracking.pitch=r->tracking.pitch;
  saved->tracking.yaw=r->tracking.yaw;
  saved->tracking.pitchCorrection=r->tracking.pitchCorrection;
  memcpy(saved->controls,r->controls,sizeof(r->controls));
  memcpy(m->body.s.cod1TurretAngles,r->controls,sizeof(r->controls));
  saved->pose=r->pose;saved->flash=r->flash;
 }
 if(!G_Cod1TurretInitialMaskCurrent(ref))m->valid=0;
}
int G_Cod1TurretPlacedTurn(gentity_t*e){
 C1TRecord*r;
 GscEntityRef ref;
 unsigned contents;
 C1TMaskRecord*m;
 int next,handler,ready,first,ok;
 if(!e||!e->classname||e->s.eType!=ET_GENERAL||
    (Q_stricmp(e->classname,"misc_mg42")&&Q_stricmp(e->classname,"misc_turret")))return 1;
 if(!G_Cod1EntityCapture(e,&ref))return !TurretMapGunSelected();
 if(!TurretMapGunSelected()&&!G_Cod1TurretFactoryOwns(&ref))return 1;
 r=TurretFind(&ref);
 if(!r){
  int changed;
#ifdef COD1_TURRET_WEAPON
  if(!TurretRifleKey(&ref))return 0;
#endif
  if(!G_Cod1TurretFactoryTurn(&ref,&changed))return 0;
#ifdef COD1_TURRET_WEAPON
  if(!TurretRifleFire(&ref))return 0;
#endif
  if(!changed)return 1;
  return G_Cod1TurretFactoryOwns(&ref)&&
    G_Cod1GscPlacedGunEvent(&cod1GenericMapOwner,&ref,level.time,0)&&
    G_Cod1EntitySameAllocation(&ref)&&G_Cod1TurretFactoryOwns(&ref);
 }
 ready=C1TI14_Schedule(level.time,r->due,r->handler,&next,&handler);
 if(ready<=0)return !ready;
 if(cod1TurretFrameBusyEpoch||!G_Cod1TurretNavigationMask(&ref,&contents)||contents!=0x200004u||
    !TurretMapGunSelected()||r!=TurretFind(&ref))return 0;
 m=cod1TurretMasks+(r-cod1Turrets);
 if(m->valid&&!G_Cod1TurretInitialMaskCurrent(&ref))m->valid=0;
 first=r->handler==13;
#ifdef COD1_TURRET_WEAPON
 if(!first&&!TurretPlayerKey(r))return 0;
#endif
 ok=TurretPlacedDue(r,next,handler);
 TurretIdleAdvance(m,r,&ref,first,ok);
#ifdef COD1_TURRET_WEAPON
 if(ok&&!first&&r->actor.epoch&&!r->actor.slot)ok=TurretPlayerFire(r);
#endif
 return ok;
}
