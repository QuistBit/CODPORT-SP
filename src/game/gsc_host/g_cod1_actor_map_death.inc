/* GAME 59450. Stage the six terrain words. Only a new transition
 * samples the ground immediately. A positive duration which just
 * expired is cleared by the same prone test as the living controller. */
static int ActorDeathTerrain(c1apr14State_t*pose,int now,int category,int attached){
 if(now<0||now>INT_MAX-550||pose->start<0||pose->start>now||
    pose->duration==INT_MIN||(int64_t)pose->start+pose->duration>INT_MAX||
    (int64_t)pose->start-pose->duration>INT_MAX)return -1;
 if(category==8||attached||C1APR14_Active(pose,now))return 0;
 pose->disabled=1;pose->start=now;pose->duration=500;
 pose->bodyPitch=pose->feetPitch=0;
 return 1;
}
static int ActorDeathGroundCurrent(void*ctx,const Ground6Request*request){
 C1MapPoseCall*c=ctx;
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const gentity_t*e=g_entities+l->entity.slot;
 return ActorMapPublishCurrent(c)&&ActorLeaseValid(l)&&ActorDeathLifetime(a)&&
    request->slot==(int)l->entity.slot&&request->now==level.time&&
    request->mask==a->nativeData.entity.nativeClipMask&&
    !memcmp(request->origin,e->r.currentOrigin,12)&&!memcmp(&request->yaw,e->r.currentAngles+1,4)&&
    a->spatial.linked&&e->r.linked&&!a->pathPlanning&&BodyPoseUnattached(&l->entity);
}
#include "../g_cod1_mesh_contact.h"
/* Ground6Sample only distinguishes a touch from an empty segment.
 * Keep the V59 mesh endpoint (including its inset) and report a touch at
 * the start of this sample, both on world terrain and on inline terrain. */
static int ActorDeathGroundContact(const trace_t*t,unsigned mask,float*sample){
 if(!isfinite(t->fraction)||t->fraction>1)return 0;
 if(t->fraction<0){
  if((t->entityNum!=ENTITYNUM_WORLD&&!G_Cod1InlineMeshContact(t,mask))||t->allsolid||!(t->contents&mask)||
     !isfinite(t->plane.dist)||!C1WorldMeshInset(t->fraction,t->plane.normal))return 0;
  for(int j=0;j<3;j++)
   if(!isfinite(t->endpos[j])||!isfinite(t->plane.normal[j]))return 0;
  *sample=0;
 }else *sample=t->fraction;
 return 1;
}
static int ActorDeathGroundTrace(void*ctx,const Ground6Capsule*in,c1ap14Trace_t*out){
 C1MapPoseCall*c=ctx;
 cod1SpatialTraceQuery_t q={0},before;
 trace_t tr={0};
 if(in->slot!=(int)c->clock.owner.lease.entity.slot||!in->mask)return 0;
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 memcpy(q.start,in->start,12);memcpy(q.end,in->end,12);
 memcpy(q.mins,in->mins,12);memcpy(q.maxs,in->maxs,12);
 q.passEntity[0]=in->slot;q.passEntity[1]=ENTITYNUM_NONE;q.contentsMask=in->mask;before=q;
 if(trap_Cod1SpatialCapsuleTrace(&q,&tr)!=COD1_SPATIAL_OK||memcmp(&q,&before,sizeof(q))||
    (tr.startsolid!=0&&tr.startsolid!=1)||(tr.allsolid!=0&&tr.allsolid!=1))return 0;
 memset(out,0,sizeof(*out));
 if(!ActorDeathGroundContact(&tr,q.contentsMask,&out->fraction))return 0;
 memcpy(out->end,tr.endpos,12);
 out->startsolid=(unsigned char)tr.startsolid;out->allsolid=(unsigned char)tr.allsolid;
 return 1;
}
static __declspec(noinline) int ActorDeathGround(C1MapPoseCall*c,c1apr14State_t*pose,int entry){
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 const gentity_t*e=g_entities+l->entity.slot;
 Ground6Borrow b={0};Ground6Request q={0};
 unsigned char fp[108];uint32_t mx;
 int ok;
 q.pose=*pose;q.now=c->request.now;q.slot=(int)l->entity.slot;q.entry=entry;
 q.mask=cod1Actors[l->actorIndex].nativeData.entity.nativeClipMask;
 memcpy(q.origin,e->r.currentOrigin,12);q.yaw=e->r.currentAngles[1];
 b.live=&q;b.in=q;b.api.owner=c;b.api.current=ActorDeathGroundCurrent;b.api.trace=ActorDeathGroundTrace;
 __asm fnsave fp
 __asm stmxcsr mx
 Ground6FP();
 ok=Ground6Point(q.origin)&&q.yaw>=-65536&&q.yaw<=65536&&
    Ground6Current(&b)&&Ground6Sample(&b,pose)&&Ground6Current(&b);
 __asm ldmxcsr mx
 __asm frstor fp
 return ok;
}
/* GAME 59790 dispatches team events 5 and 6. Both run 6B5D0 before
 * refreshing a row. Event 5 has a shorter radius and also stamps
 * +80C in 59B70 before publishing the attacker's position. */
static int ActorImpactRefresh(const uint32_t*row,int now){
 const int stamp=ActorThreatSigned(row[6]);
 return ActorThreatSigned(row[7])>now||stamp<=0||ActorThreatSigned((uint32_t)now-row[6])>=2000;
}
static int ActorImpactInRange(const float*source,const float*peer,int pain){
 double x=(double)source[0]-peer[0],y=(double)source[1]-peer[1],z=(double)source[2]-peer[2];
 double d=(z*z+y*y)+x*x;
 return isfinite(d)?d<=(pain?262144.0:1048576.0):-1;
}
typedef struct {
 cod1ActorLease_t target;
 int pain;
 unsigned count,peer[COD1_ACTOR_CAPACITY];
 c1per14Observation_t stamp[COD1_ACTOR_CAPACITY];
} C1ImpactNotice;
static int ActorImpactAudience(const cod1ActorLease_t*l,int now,int pain,C1ImpactNotice*plan){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const float*source=g_entities[l->entity.slot].r.currentOrigin;
 unsigned i,j=0;
 uint32_t target[3];
 plan->pain=pain;
 if(!s->enemyKnown||(!pain&&(s->rawGoal.node0040||s->claimGraph||a->turretMount.claimedNode40))||
    s->defaults.team<1||s->defaults.team>3||a->grenadePreparation.busy)return 0;
 if(a->damageAttacker.serial){
  if(!SentientLeaseForEntity(&a->damageAttacker.owner,&plan->target)||
     plan->target.serial!=a->damageAttacker.serial||
     !ActorObservationCurrentPose(&plan->target.entity,target))return 0;
  j=plan->target.sentientIndex;
 }else if(a->damageAttacker.owner.epoch){
  /* A vehicle or a retired attacker identifies the hit without
   * supplying a live Sentient to the squad. */
  if(a->damageAttacker.owner.epoch!=l->entity.epoch||a->damageWorldEpoch||
     !a->damageAttacker.owner.slot||a->damageAttacker.owner.slot>=ENTITYNUM_WORLD||
     !a->damageAttacker.owner.generation)return 0;
 }else if(a->damageWorldEpoch!=l->entity.epoch)return 0;
 if(!pain&&s->enemy.epoch){
  cod1ActorLease_t prior;
  if(!SentientLeaseForEntity(&s->enemy,&prior)||prior.sentientIndex==l->sentientIndex||
     !cod1Sentients[prior.sentientIndex].nativeAttackers3c)return 0;
 }
 for(i=0;i<COD1_SENTIENT_CAPACITY;i++){
  const cod1SentientRecord_t*t=cod1Sentients+i;
  const cod1ActorRecord_t*b;
  cod1ActorLease_t peer;
  int within;
  c1per14Observation_t*w;
  if(t->activation<0)continue;
  if(!ActorPerceptionMemberLease(t,&peer)||peer.sentientIndex!=i)return 0;
  if(peer.kind!=COD1_ACTOR_LEASE_ACTOR)continue;
  b=cod1Actors+peer.actorIndex;
  if(!pain&&i!=l->sentientIndex&&t->defaults.team==2&&ActorRefEqual(&t->enemy,&s->owner)&&
     !ActorThreatTimerReady(&b->scriptedController))return 0;
  if(!plan->target.serial||t->defaults.team!=s->defaults.team)continue;
  within=ActorImpactInRange(source,g_entities[peer.entity.slot].r.currentOrigin,pain);
  if(within<0)return 0;
  if(!within)continue;
  if(!ActorVisibilityBinding(b,&plan->target))return 0;
  if(!ActorImpactRefresh(b->observations.row[j].word,now))continue;
  if(peer.actorIndex>=COD1_ACTOR_CAPACITY||plan->peer[peer.actorIndex])return 0;
  plan->peer[peer.actorIndex]=1;++plan->count;
  w=plan->stamp+peer.actorIndex;
  w->time=(uint32_t)now;
  memcpy(w->targetOrigin,target,12);
  w->sentient54=cod1Sentients[j].observation54;w->sentient58=cod1Sentients[j].observation58;
  if(!ActorObservationCurrentPose(&peer.entity,w->observerOrigin))return 0;
 }
 return 1;
}
static void ActorImpactRelay(const C1ImpactNotice*plan){
 unsigned i,j=plan->target.sentientIndex;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++)if(plan->peer[i]){
  cod1ActorRecord_t*b=cod1Actors+i;
  if(plan->pain)b->observations.row[j].word[0x14/4]=plan->stamp[i].time;
  C1PER14_Observe(b->observations.row+j,plan->stamp+i);
  b->observationTargets[j].owner=plan->target.entity;
  b->observationTargets[j].serial=plan->target.serial;
 }
}
/* 65720 / 65824. EXIT or the first 500 ms visit, whichever
 * comes first, owns this one report. A world hit has no Sentient. */
static int ActorPainRelay(const cod1ActorLease_t*l,int now){
 cod1ActorRecord_t*a;
 C1ImpactNotice plan={0};
 if(!l||!ActorLeaseValid(l)||l->actorIndex>=COD1_ACTOR_CAPACITY||now!=level.time)return 0;
 a=cod1Actors+l->actorIndex;
 if(!a->damageAttacker.serial&&!a->damageAttacker.owner.epoch&&!a->damageWorldEpoch)return 1;
 if(!ActorImpactAudience(l,now,1,&plan))return 0;
 ActorImpactRelay(&plan);
 memset(&a->damageAttacker,0,sizeof(a->damageAttacker));
 a->damageWorldEpoch=0;
 a->damageReportedEpoch=l->entity.epoch;
 if(g_debugMove.integer>1)
  G_Printf("[pain notice] owner=%u tick=%d audience=%u\n",l->entity.slot,now,plan.count);
 return 1;
}
/* GAME 59510. Finish observation, missile, relation and path work
 * once. The owner remains allocated for the rest of the death script. */
static int ActorDeathDetach(C1MapPoseCall*c){
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 C1ImpactNotice notice={0};
 unsigned char path[C1PF_BYTES];
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const float*origin=g_entities[l->entity.slot].r.currentOrigin;
 if(!ActorLeaseValid(l)||!ActorMapDeathSource(a)||a->scriptedController.timer28!=400||
    !ActorImpactAudience(l,c->request.now,0,&notice))return 0;
 if(a->grenade1164.epoch){
  GscEntityRef live;
  if(!G_Cod1EntitySameAllocation(&a->grenade1164)||
     !G_Cod1NativeGrenadeFrameRef(g_entities+a->grenade1164.slot,&live)||
     !ActorRefEqual(&live,&a->grenade1164)||cod1EntityLinks[live.slot].parent.epoch)return 0;
 }
 if(C1PFShort(p,0x380)-1<=C1PFShort(p,0x386))memcpy(path,p,sizeof(path));
 else if(!C1PFRetire(path,p,origin))return 0;
 C1PFSetWord(path,0x380,0);
 if(!ActorMapPublishCurrent(c)||!ActorLeaseValid(l))return 0;
 ActorImpactRelay(&notice);
 if(a->grenade1164.epoch)G_Cod1NativeGrenadeForgetSecondary(&a->grenade1164,&l->entity);
 ActorDetachSentientRelations(l->sentientIndex,0);
 if(s->enemy.epoch){
  memset(&s->enemy,0,sizeof(s->enemy));s->nativeEnemyDeadline38=0;
  if(s->defaults.team==2)ActorThreatTimer(&a->scriptedController);
 }
 s->defaults.team=4;
 memset(&a->combat.enemy,0,sizeof(a->combat.enemy));
 memcpy(a->defaults.pathWords,path,sizeof(path));
 a->pathGraphReceipt=0;a->defaults.cell0774=0;
 if(g_debugMove.integer>1)
  G_Printf("[death detach] owner=%u tick=%d audience=%u team=%u\n",
    l->entity.slot,c->request.now,notice.count,(unsigned)s->defaults.team);
 return 1;
}
/* Stage EXIT 58C70 / 5A2E0 and ENTER 59450 on the actual state
 * consumer. Release the physical claim only after the terrain read
 * and the closed-frame owner have both been revalidated. */
typedef struct {
 C1MapPoseCall*frame;
 c1apr14State_t pose;
 unsigned claimed;
 int prior,phase,sample;
} C1MapDeathEntry;
static int ActorDeathTransition(void*ctx,int phase,int state,int related,int*out){
 C1MapDeathEntry*d=ctx;
 C1MapPoseCall*c=d->frame;
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 C1AC14Node held;
 if(!out||!ActorMapPublishCurrent(c)||!ActorDeathLifetime(a))return 0;
 *out=0;
 if(phase==COD1_ACTOR_STATE_EXIT&&!d->phase&&related==6&&
    (state==1||state==2||(state==3&&ActorMapGunnerDeath(a)&&!a->turretMount.mounted&&
     !a->turretMount.requestedGun.epoch)||(state==4&&ActorMapBaseDeath(a)))){
  d->claimed=cod1Sentients[l->sentientIndex].rawGoal.node0040;
  if((state==3||state==4)&&d->claimed)return 0;
  if(d->claimed&&!ActorClaimRead(l,c->request.now,&held))return 0;
  d->prior=state;d->phase=1;return 1;
 }
 if(phase!=COD1_ACTOR_STATE_ENTER||d->phase!=1||state!=6||related!=d->prior||
    !BodyPoseUnattached(&l->entity))return 0;
 ActorProneRead(a,&d->pose);
 d->sample=ActorDeathTerrain(&d->pose,c->request.now,a->defaults.allocation.cell025c,0);
 if(d->sample<0||(d->sample&&!ActorDeathGround(c,&d->pose,1)))return 0;
 d->phase=2;return 1;
}
static int ActorMapDeathStep(C1MapPoseCall*c){
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 const int now=c->request.now;
 if(!ActorMapPublishCurrent(c)||!ActorDeathLifetime(a)||m->revision>=UINT64_MAX-3||
    now<0||now>INT_MAX-550||(!a->combat.active&&!ActorMapGunnerDeath(a)&&!ActorMapBaseDeath(a)))return 0;
 if(a->critical.command_count){
  C1MapDeathEntry d={0};
  cod1ActorActualState_t actual;
  cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
  cod1ActorStateCallbacks_t callbacks={&d,ActorDeathTransition};
  d.frame=c;
  ActorControllerActualRead(a,&actual);
  if(!Cod1ActorStateConsume(&actual,&queue,now,&callbacks)||actual.top||actual.stack[0]!=6||
     actual.base_entered_ms!=now||queue.top||queue.command_count||queue.stack[0]!=6||d.phase!=2||
     !ActorMapPublishCurrent(c)||!ActorMapDeathReady(c->borrowed,c->request.generation)||
     d.claimed!=cod1Sentients[l->sentientIndex].rawGoal.node0040||
     (d.claimed&&!ActorClaimChange(l,now,NULL)))return 0;
  if((d.prior==4||((d.prior==1||d.prior==2)&&m->currentSource==4))&&a->goal.assignment){
   if(!ActorMapGoalDeath(a))return 0;
   a->mapPath.deathSelection=m->selectionSerial;
   a->mapPath.deathFrom=m->currentSource;
   a->mapPath.deathGoal=a->mapPath.goal=a->goal.assignment;
  }else if(d.prior==4){
   uint64_t graph;
   if(!ActorMapDeathPosition(l,a,&graph))return 0;
   memcpy(a->goal.position,cod1Sentients[l->sentientIndex].rawGoal.position,12);
   a->mapPath.goal=a->goal.assignment=1;a->goalGraphReceipt=graph;
  }
  ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
  ActorProneWrite(a,&d.pose,m->runtime,m->catalog,now);
  ActorMapCombatTimer(m,now,400);
  ++m->revision;
  if(g_debugMove.integer>1)
   G_Printf("[death enter] owner=%u tick=%d base=%d claimed=%u action=%d ground=%d pose=%.6g %.6g %.6g\n",
    l->entity.slot,now,d.prior,d.claimed,m->timer28,d.sample,d.pose.height,d.pose.bodyPitch,d.pose.feetPitch);
 }
 /* 595B0 selects the death MAIN with default category 4. The
  * controller consumes the current +264 override at selection. */
 if(a->turretMount.currentStack[0]!=6||(m->timer28!=400&&m->timer28!=401))return 0;
 /* Dispatch the stored neighbour after the state change, before
  * 59510 can retire the path. Do not clear the +770 travel timer. */
 if(!ActorMapContactDispatch(l,a,now))return 0;
 if(m->timer28==400&&now-m->timer2c>=750){
  if(!ActorDeathDetach(c))return 0;
  ActorMapCombatTimer(m,now,401);++m->revision;
 }
 a->defaults.allocation.cell0120=1;
 a->mapPath.frame=c->request.generation;
 a->mapPath.source=GSC_MAP_DEATH;a->mapPath.kind=0;
 a->mapPath.category=a->nativeMode264?a->nativeMode264:4;
 return ActorMapDeathSource(a);
}
/* GAME 59693. The corpse contents mask is selected 500 ms after
 * entering state 6, independently of the 400 -> 401 action timer. */
static int ActorDeathRelink(C1MapPoseCall*c){
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const int age=c->request.now-a->scriptedController.base_entered_ms;
 const uint32_t previous=a->nativeData.entity.nativeContents;
 if(age<0||!ActorMapDeathSource(a)||!ActorMapPublishCurrent(c))return 0;
 if(age<500)return previous==COD1_SPATIAL_ACTOR_CONTENTS;
 if((previous!=COD1_SPATIAL_ACTOR_CONTENTS&&previous!=CONTENTS_CORPSE)||
    !a->dobj.present||!a->spatial.linked||!g_entities[l->entity.slot].r.linked)return 0;
 a->nativeData.entity.nativeContents=CONTENTS_CORPSE;
 if(!MotionLink(l)){
  if(ActorLeaseValid(l)&&a->nativeData.entity.nativeContents==CONTENTS_CORPSE)
   a->nativeData.entity.nativeContents=previous;
  return 0;
 }
 if(!ActorLeaseValid(l)||!ActorMapPublishCurrent(c)||!g_entities[l->entity.slot].r.linked||
    a->nativeData.entity.nativeContents!=CONTENTS_CORPSE)return 0;
 if(previous!=CONTENTS_CORPSE&&g_debugMove.integer>1)
  G_Printf("[death link] owner=%u tick=%d age=%d mask=%x\n",
    l->entity.slot,c->request.now,age,(unsigned)CONTENTS_CORPSE);
 return 1;
}
/* 5967D after 530C0. Follow ground only while the +18C cell
 * is set. Apply the rate-limited sample to the same committed pose. */
static int ActorMapDeathGroundFrame(C1MapPoseCall*c){
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 c1apr14State_t pose;
 if(!ActorMapDeathSource(a)||!ActorMapPublishCurrent(c))return 0;
 ActorProneRead(a,&pose);
 if(!pose.disabled)return ActorMapProneFrame(c)&&ActorDeathRelink(c);
 if(!ActorDeathGround(c,&pose,0)||!ActorMapPublishCurrent(c))return 0;
 ActorProneWrite(a,&pose,a->scriptedController.runtime,a->scriptedController.catalog,c->request.now);
 return ActorDeathRelink(c);
}
