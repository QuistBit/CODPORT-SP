/* Ordinary motion follows the closed positive-time controller visit.
 * Keep the consumed XAnim interval and the capsule world tied to one owner. */
#include "../bg_cod1_actor_path_step14.h"

extern int G_Cod1GscMapActorGround(const C1MCRequest*,const C1MCPrepared*);
extern int G_Cod1GscMapPathTouch(const C1MCRequest*,const C1MCPrepared*,
 const GscEntityRef*,int(*)(void*),void*);
static int ActorMapPathTouch(void*ctx,const GscEntityRef*brush,int(*world)(void*),void*contact){
 C1MapPoseCall*c=ctx;
 const cod1ActorRecord_t*a;
 if(!ActorMapPublishCurrent(c))return 0;
 a=cod1Actors+c->clock.owner.lease.actorIndex;
 return a->nativeData.entity.cell01b4==1&&ActorMapOrdinaryStack(a)&&!a->towerTouch.frame&&
   a->scriptedController.selectionSerial&&a->mapPath.frame==c->request.generation&&
   G_Cod1GscMapPathTouch(c->clock.q,c->borrowed,brush,world,contact)&&ActorMapPublishCurrent(c);
}
static const c1ar14Root_t*ActorMapMotionRoot(unsigned n){
 C1MapClipRead read;
 return ActorMapClipRead(n,cod1EntityEpoch,&read)?(const c1ar14Root_t*)read.root:NULL;
}

typedef struct {
 C1MapPoseCall*owner;
 C1ActorReserveFields fields;
 uint64_t world,selection,graph,goal,pathGraph;
 unsigned char path[C1PF_BYTES];
 C1PathHeading history;
 unsigned flags,turn[3];
 float gravity,look[2];
 cod1ActorLease_t target;
 float enemy[3];
 uint32_t offset130,overrideMode;
 C1AIRecord immediate;
 int count;
} C1MapMovement;

static int ActorMapMovementCurrent(void*ctx){
 const C1MapMovement*c=ctx;
 const cod1ActorLease_t*l=&c->owner->clock.owner.lease;
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1GARecord*r=cod1GenericActors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 C1ActorReserveFields f={0};
 if(!ActorMapPublishCurrent(c->owner)||!ActorLeaseValid(l)||memcmp(l,&r->lease,sizeof(*l))||
    !a->alive||!g_entities[l->entity.slot].r.linked||a->motion.active||a->pathPlanning||
    m->selectionSerial!=c->selection||!a->goal.assigned||a->goal.assignment!=c->goal||
    a->mapPath.goal!=c->goal||m->lastSelectionFrame!=a->mapPath.frame||
    m->currentSource!=a->mapPath.source||a->pathGraphReceipt!=c->pathGraph||a->goalGraphReceipt!=c->graph||
    !ActorMapSelectedPath(a)||
    a->nativeData.entity.nativeEntityFlags!=c->flags||g_gravity.value!=c->gravity||
    a->nativeData.orientation.lookPitch!=c->look[0]||a->nativeData.orientation.lookYaw!=c->look[1]||
    memcmp(c->turn,a->nativeData.actor.zeroCells+3,sizeof(c->turn))||
    memcmp(c->path,a->defaults.pathWords,sizeof(c->path))||
    c->count!=a->motion.route.turnCount||c->history.next!=(unsigned)a->motion.route.turnNext||
    memcmp(c->history.direction,a->motion.route.turnDirections,sizeof(c->history.direction)))return 0;
 if(c->target.serial){
  cod1ActorLease_t current;
  const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
  if(!a->combat.active||!ActorRefEqual(&a->combat.enemy,&t->enemy)||
     c->overrideMode!=a->defaults.allocation.cell0134||
     (c->overrideMode&&(memcmp(&c->immediate,cod1ActorImmediate+l->actorIndex,sizeof(c->immediate))||
      c->immediate.cell0138!=a->orientAngles138[0]||c->immediate.cell013c!=a->orientAngles138[1]||
      c->immediate.cell0140!=a->orientAngles138[2]))||
     !SentientLeaseForEntity(&t->enemy,&current)||memcmp(&current,&c->target,sizeof(current))||
     memcmp(c->enemy,g_entities[current.entity.slot].r.currentOrigin,12)||c->offset130!=a->orientWord130)return 0;
 }else if(a->combat.active)return 0;
 ActorReserveTransfer(&f,r,0);
 return !memcmp(&f,&c->fields,sizeof(f));
}

static int ActorMapMovementTrace(void*ctx,const float*start,const float*end,const float*lo,
 const float*hi,int pass,unsigned mask,C1APTrace*out){
 C1MapMovement*c=ctx;
 return ActorCapsuleMoveTrace(&c->world,c->owner->clock.owner.lease.entity.slot,ActorPredictionMask(c->fields.image+0x10),
     ActorMapMovementCurrent,c,start,end,lo,hi,pass,mask,out);
}

/* 55560 uses the target origin while visible, for 300 ms from the
 * path stamp, or for 500 ms after the visibility sample. Beyond both
 * windows the native node resolver is required. */
static int ActorMapDirectFacing(int now,const unsigned char*path,const uint32_t*row){
 const int stamp=(int32_t)C1PFWord(path,0x3bc);
 return (row[0]&255u)||(double)now<=(double)stamp+300.0||
    (int32_t)((uint32_t)now-row[2])<=500;
}
static int ActorMapMotionStep(C1MapPoseCall*owner){
 const C1MCRequest*q=owner->clock.q;
 const cod1ActorLease_t*l=&owner->clock.owner.lease;
 const unsigned i=l->actorIndex;
 cod1ActorRecord_t*a=cod1Actors+i;
 C1GARecord*r=cod1GenericActors+i;
 gentity_t*e=g_entities+l->entity.slot;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const c1XAnimTree_t*tree=ActorMapTreeForLease(l);
 C1MapMovement c={0};
 C1PathStep plan={0};
 C1PredictionStep s={0};
 C1PredictionMotion*t=&s.motion;
 c1agr14Projection_t active={0};
 const unsigned char*life=c.fields.image+0x10;
 const float*position=c.fields.origin;
 unsigned hit=2047;
 int ok,stage=0;
 const int stopped=ActorMapStopped(a),combat=a->combat.active;
 if(!tree||memcmp(l,&r->lease,sizeof(*l))||!a->mapPath.frame||!ActorMapSelectedPath(a)||
    !a->mapPath.goal||!m->selectionSerial||
    (combat?m->currentSource!=GSC_MAP_COMBAT:(stopped?m->currentSource!=1:(m->currentSource<2||m->currentSource>3)))||
    a->defaults.allocation.cell025c!=(combat?4:(stopped?7:1))||a->nativeMode264||m->nativeClass268||
    a->defaults.allocation.cell0120!=(combat?3:2)||(!combat&&a->defaults.allocation.cell0134)||
    a->mapPath.contact.serial||a->mapPath.timeout>q->now)goto fail;
 stage=1;
 c.owner=owner;c.gravity=g_gravity.value;c.selection=m->selectionSerial;
 c.graph=a->goalGraphReceipt;c.pathGraph=a->pathGraphReceipt;c.goal=a->goal.assignment;c.flags=a->nativeData.entity.nativeEntityFlags;
 c.look[0]=a->nativeData.orientation.lookPitch;c.look[1]=a->nativeData.orientation.lookYaw;
 memcpy(c.turn,a->nativeData.actor.zeroCells+3,sizeof(c.turn));
 memcpy(c.path,a->defaults.pathWords,sizeof(c.path));c.count=a->motion.route.turnCount;
 c.history.next=a->motion.route.turnNext;
 memcpy(c.history.direction,a->motion.route.turnDirections,sizeof(c.history.direction));
 if(combat){
  const cod1SentientRecord_t*from=cod1Sentients+l->sentientIndex;
  if(!from->enemyKnown||!ActorRefEqual(&a->combat.enemy,&from->enemy)||
     !SentientLeaseForEntity(&from->enemy,&c.target)||!c.target.serial)goto fail;
  c.overrideMode=a->defaults.allocation.cell0134;
  if(c.overrideMode!=1&&!ActorMapDirectFacing(q->now,c.path,a->observations.row[c.target.sentientIndex].word))goto fail;
  if(c.overrideMode){
   const C1AIRecord*p=cod1ActorImmediate+i;
   if((c.overrideMode!=3&&c.overrideMode!=1)||!p->knownAngle||!p->known144||p->cell0144||
      memcmp(l,&p->lease,sizeof(*l))||p->runtime!=r->runtime||p->catalog!=r->catalog||
      p->tick>q->now)goto fail;
   c.immediate=*p;
  }
  c.offset130=a->orientWord130;
  memcpy(c.enemy,g_entities[c.target.entity.slot].r.currentOrigin,12);
 }
 ActorReserveTransfer(&c.fields,r,0);
 if(c.count<0||c.count>10||c.history.next>=10||C1APU(life,0x3c)!=l->entity.slot||
    C1APU(life,0x48)!=50||!ActorPredictionMask(life)||memcmp(e->r.currentOrigin,position,12)||
    !ActorContactCurrent(C1APU(life,0xf0),&c.fields.contacts.hit)||
    !ActorContactCurrent(C1APS(life,0x18),&c.fields.contacts.ground)||!ActorMapMovementCurrent(&c))goto fail;
 stage=2;
 if(!MotionCollectRoots(r->nodes,tree,ActorMapMotionRoot,0,-1,0,0,&active)||
    !C1ARI14_Interval(active.roots,active.leaves,active.nodes,active.count,0,&t->root)||
    !ActorMapMovementCurrent(&c))goto fail;
 stage=3;
 if(combat){
  const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
  C1PredictionFacing f={0};
  f.base[0]=o->pitch;f.base[1]=o->yaw;f.base[2]=o->yawCopy;
  memcpy(f.alternate,a->orientAngles138,12);memcpy(f.look,c.look,8);
  f.body=e->r.currentAngles[YAW];f.disabled=c.turn[0];f.start=c.turn[1];
  f.duration=c.turn[2];f.now=q->now;f.from=position;f.enemy=c.enemy;
  f.useAlternate=c.overrideMode!=0;
  if(c.overrideMode==1)f.enemy=NULL;
  if(!c.overrideMode)memcpy(&f.offset130,&c.offset130,4);
  if(!ActorPredictionCompute(&f,4,&t->root,t)||t->physics!=2)goto fail;
  memcpy(plan.path,c.path,sizeof(plan.path));
  plan.history=c.history;plan.heading=t->desired;
  plan.step=(float)sqrt((double)t->world[0]*t->world[0]+(double)t->world[1]*t->world[1]);
 }else if(stopped){
  /* With no path the pending walk blend contributes no travel. Keep
   * the heading ring intact and still perform physics, link and touch. */
  const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
  memcpy(plan.path,c.path,sizeof(plan.path));
  plan.history=c.history;
  t->base[0]=o->pitch;t->base[1]=o->yaw;t->base[2]=plan.heading=o->yawCopy;
  t->category=7;
 }else{
  if(!C1PathStepPrepare(&plan,c.path,&c.history,position,t->root.translation))goto fail;
  t->base[1]=t->base[2]=plan.heading;t->category=1;
 }
 stage=4;
 if(!combat){
  t->physics=1;t->desired=plan.heading;
  memcpy(t->alternate,a->orientAngles138,12);memcpy(t->world,plan.delta,12);
  /* A retained path owns the heading even when the clip itself turns. */
  if(!isfinite(t->root.q2[0])||!isfinite(t->root.q2[1])||
     !C1ABT14_Apply(e->r.currentAngles[YAW],plan.heading,c.turn[0],c.turn[1],c.turn[2],q->now,&t->body)||
     !C1AO14_Apply(c.look,t->base,1,&t->look))goto fail;
 }
 stage=5;
 ok=ActorPredictionSolve(&s,life,position,c.flags,c.gravity,0,ActorMapMovementTrace,&c,NULL,NULL);
 if(ok){
  hit=C1APU(s.move.physics,0xf0);
  ok=(hit==2047||c.world)&&ActorContactBind(hit,&s.contacts.hit)&&
     (s.ground==2046||c.world)&&ActorContactBind(s.ground,&s.contacts.ground);
 }
 if(c.world)G_Cod1NavigationWorldEnd(c.world);
 if(!ok||!ActorContactCurrent(hit,&s.contacts.hit)||!ActorContactCurrent(s.ground,&s.contacts.ground)||
    !ActorMapMovementCurrent(&c))goto fail;
 stage=6;
 if((s.ground!=2046&&s.ground!=2047)||hit!=2047)goto fail;
 stage=7;
 ActorMovementWrite(r,&s,s.ground==2046?ENTITYNUM_WORLD:ENTITYNUM_NONE,m->nativeClass268);
 memcpy(a->defaults.pathWords,plan.path,sizeof(plan.path));
 memcpy(a->motion.route.turnDirections,plan.history.direction,sizeof(plan.history.direction));
 a->motion.route.turnNext=plan.history.next;
 if(!combat&&!stopped&&c.count<10)a->motion.route.turnCount=c.count+1;
 G_SetOrigin(e,a->nativeData.entity.origin);e->s.pos.trType=TR_INTERPOLATE;
 G_SetAngle(e,a->nativeData.entity.angles);e->s.apos.trType=TR_INTERPOLATE;
 if(s.changed&&(!G_Cod1GscMapActorGround(q,owner->borrowed)||!ActorMapPublishCurrent(owner)||
    !ActorLeaseValid(l)||memcmp(a->defaults.lifeWords,s.move.physics,C1AP_BYTES)))goto fail;
 if(!MotionLink(l)||!ActorMapPublishCurrent(owner)||!ActorLeaseValid(l)||!e->r.linked||
    memcmp(e->r.currentOrigin,s.move.physics,12)||memcmp(e->s.pos.trBase,s.move.physics,12)||
    memcmp(e->r.currentAngles,e->s.apos.trBase,12))goto fail;
 stage=8;
 {
  unsigned team;
  if(!ActorPerceptionTailTeam(l,&team)||
     !G_Cod1MapActorContacts(l,team,ActorMapPublishCurrent,owner,ActorMapPathTouch)||
     !ActorMapPublishCurrent(owner)||!ActorLeaseValid(l)||memcmp(e->r.currentOrigin,s.move.physics,12))goto fail;
 }
 if(g_debugMove.integer>1&&(q->now%250==0||s.changed))
  G_Printf("[map step] owner=%u tick=%d count=%d length=%.2f stride=%.3f goal=%.2f yaw=%.2f at=%.3f %.3f %.3f\n",
    l->entity.slot,q->now,C1PFShort(plan.path,0x380),C1PFFloat(plan.path,0x3ac),plan.step,plan.heading,
    e->r.currentAngles[1],e->r.currentOrigin[0],e->r.currentOrigin[1],e->r.currentOrigin[2]);
 return 1;
fail:
 G_Printf("[map step] refused owner=%u tick=%d stage=%d lease=%d source=%d class=%d category=%d mode=%d orient=%d/%d slot=%u ms=%u mask=%x life=%d same=%d ground=%d/%d hit=%u root=%.6f %.6f stride=%.4f length=%.3f\n",
  l->entity.slot,q->now,stage,!memcmp(l,&r->lease,sizeof(*l)),m->currentSource,m->nativeClass268,
  a->defaults.allocation.cell025c,a->nativeMode264,a->defaults.allocation.cell0120,a->defaults.allocation.cell0134,
  C1APU(life,0x3c),C1APU(life,0x48),ActorPredictionMask(life),
  !memcmp(e->r.currentOrigin,position,12),stage?ActorMapMovementCurrent(&c):0,
  C1APS(life,0x18),s.ground,hit,t->root.q2[0],t->root.q2[1],plan.step,C1PFFloat(c.path,0x3ac));
 return 0;
}
