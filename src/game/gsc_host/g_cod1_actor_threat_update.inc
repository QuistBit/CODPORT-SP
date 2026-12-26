/* 6BA60 -> 59790 event 4 -> 59C60 -> 59A80. At both call sites
 * the source still owns its prior enemy. Iterate the physical Actor pool
 * in order, and transfer only strictly newer information. This provider
 * is synchronous. Validate the entire recipient set before any stores. */
typedef struct {
 unsigned count,slots[COD1_ACTOR_CAPACITY];
} C1ThreatRelay;

static int ActorThreatAudience(const cod1ActorLease_t*l,const cod1ActorLease_t*prior,
 unsigned team,C1ThreatRelay*plan){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const float*source=g_entities[l->entity.slot].r.currentOrigin;
 unsigned i,j=prior->sentientIndex;
 int32_t stamp=ActorThreatSigned(a->observations.row[j].word[6]);
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*peer=cod1Actors+i;
  const cod1SentientRecord_t*s;
  cod1ActorLease_t member;
  const float*point;
  double x,y,z,d;
  if(peer->activation<0)continue;
  if(peer->sentientIndex>=COD1_SENTIENT_CAPACITY)return 0;
  s=cod1Sentients+peer->sentientIndex;
  if(!ActorPerceptionMemberLease(s,&member)||member.kind!=COD1_ACTOR_LEASE_ACTOR||
     member.actorIndex!=i||member.serial!=peer->serial)return 0;
  if((s->defaults.team&31u)!=team)continue;
  point=g_entities[member.entity.slot].r.currentOrigin;
  x=(double)point[0]-source[0];y=(double)point[1]-source[1];z=(double)point[2]-source[2];
  d=(z*z+y*y)+x*x;
  if(!isfinite(d))return 0;
  if(d>1048576.0)continue;
  if(!ActorVisibilityBinding(peer,prior))return 0;
  if(ActorThreatSigned(peer->observations.row[j].word[6])<stamp)
   plan->slots[plan->count++]=i;
 }
 return 1;
}

static void ActorThreatRelay(const cod1ActorLease_t*l,const cod1ActorLease_t*prior,
 const C1ThreatRelay*plan){
 unsigned i,j=prior->sentientIndex;
 const uint32_t*src=cod1Actors[l->actorIndex].observations.row[j].word;
 for(i=0;i<plan->count;i++){
  cod1ActorRecord_t*peer=cod1Actors+plan->slots[i];
  uint32_t*w=peer->observations.row[j].word;
  w[5]=0;w[7]=0;w[6]=src[6];
  memcpy(w+8,src+8,8*sizeof(*w));
  peer->observationTargets[j].owner=prior->entity;
  peer->observationTargets[j].serial=prior->serial;
 }
}

/* A held normal UPDATE or a returned INIT with an enemy chosen by
 * its issued node. Each caller validates its own execution scope first. */
static int ActorMapThreatNodeSight(const C1MapPerception*,const cod1ActorLease_t*,
 const cod1ActorLease_t*,int*,C1ThreatIssue*);
static int ActorThreatUpdate(const cod1ActorLease_t*l,unsigned team,unsigned opponent,
 const C1MapPerception*update,C1ThreatIssue*d){
 cod1ActorRecord_t*a;
 cod1SentientRecord_t*s,*old,*next=NULL;
 cod1ActorLease_t prior;
 C1ThreatRelay relay={0};
 C1ThreatBest best={0};
 int change,notify;
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||team<1||team>2||opponent!=3-team)
  return ActorThreatReject(d,NULL,"observer lease or team");
 a=cod1Actors+l->actorIndex;s=cod1Sentients+l->sentientIndex;
 if(!a->nativeDataInitialized||s->defaults.team!=team||!s->enemyKnown)
  return ActorThreatReject(d,NULL,"observer state");
 if(!s->enemy.epoch)return ActorThreatFresh(l,team,opponent,d);
 if(!SentientLeaseForEntity(&s->enemy,&prior)||prior.sentientIndex==l->sentientIndex||
    !ActorVisibilityBinding(a,&prior))return ActorThreatReject(d,NULL,"prior enemy lease or observation");
 old=cod1Sentients+prior.sentientIndex;
 if(!old->nativeAttackers3c||old->nativeAttackers3c>COD1_SENTIENT_CAPACITY)
  return ActorThreatReject(d,&prior,"prior attacker count");
 if(!ActorThreatScan(l,opponent,&best,d))return 0;
 /* Only the current enemy of a team-two observer can require a node
  * query. Discard the partial scan before a possible world trace and
  * rank the whole live pool again after validating the pair. */
 if(best.needNodes){
  memset(&best,0,sizeof(best));
  if(team!=2)return ActorThreatReject(d,&prior,"node query team");
  if(!ActorMapThreatNodeSight(update,l,&prior,&best.nodes.visible,d))return 0;
  best.nodes.known=1;
  if(!ActorThreatScan(l,opponent,&best,d))return 0;
  if(best.needNodes)return ActorThreatReject(d,&prior,"unresolved node rescan");
 }
 change=!best.target.serial||!ActorRefEqual(&prior.entity,&best.target.entity);
 notify=s->nativeEnemyDeadline38&&(level.time>=s->nativeEnemyDeadline38||change);
 if(notify&&!ActorThreatAudience(l,&prior,team,&relay))return ActorThreatReject(d,&prior,"event 4 audience");
 if(change&&best.target.serial){
  next=cod1Sentients+best.target.sentientIndex;
  if(next->nativeAttackers3c>=COD1_SENTIENT_CAPACITY)return ActorThreatReject(d,&best.target,"next attacker count");
  /* The active route mirrors the Sentient's one current enemy. A
   * replacement may only advance the same live binding. Keep the
   * physical claim, route, last attempt and aim clocks intact. */
  if(a->combat.active&&(!a->alive||!a->combat.receipt||a->combat.receipt!=a->goalGraphReceipt||
      !ActorRefEqual(&a->combat.enemy,&prior.entity)))return ActorThreatReject(d,&prior,"combat enemy binding");
 }
 if(change&&team==2&&!ActorThreatTimerReady(&a->scriptedController))return ActorThreatReject(d,&prior,"reaction timer");
 /* No calls outside this provider or possible rejection after this point. */
 if(change)a->nativeThreatCount7c8=0;
 if(notify){
  ActorThreatRelay(l,&prior,&relay);
  s->nativeEnemyDeadline38=0;
 }
 if(change){
  --old->nativeAttackers3c;
  if(next){
   ++next->nativeAttackers3c;
   if(a->combat.active)a->combat.enemy=best.target.entity;
   s->nativeEnemyDeadline38=ActorThreatSigned((uint32_t)level.time+1000u);
  }else s->nativeEnemyDeadline38=0;
  s->enemy=best.target.entity;
  if(team==2)ActorThreatTimer(&a->scriptedController);
 }
 return 1;
}
