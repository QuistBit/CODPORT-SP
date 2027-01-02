/* 653C9 -> 4E020. This is the state-4 visit after its actual
 * observation and target selection, with no pending scripted record. */
typedef struct {
 const cod1ActorLease_t *owner;
 cod1ActorRecord_t *actor;
 const cod1SentientRecord_t *member;
 int now;
 C1MapPathOperation*operation;
 GscSession*session;
 uint64_t id;
 C1AC14Node choice;
 int coverRoot;
} C1MapEngagement;
C1EnemyNodeResult G_Cod1CoverNeighborhood(uint64_t,int,int,const C1SentientPosition*,
 const C1AC14Node*,C1NRTrace,void*);
typedef struct {
 C1MapPathOperation *operation;
 cod1ActorLease_t target;
 C1SentientPosition point;
} C1CoverSight;
static int ActorCoverSightCurrent(const C1CoverSight*c){
 C1SentientPosition p={0};
 const C1SentientPosition*old=&c->point;
 return ActorMapPathPlanning(c->operation)&&ActorEnemyEndpoint(&c->target,&p)&&
    p.graph==old->graph&&p.slot==old->slot&&p.valid==old->valid&&
    p.fallback==old->fallback&&!memcmp(p.origin,old->origin,12);
}
static int ActorCoverSightTrace(void*ctx,const float*a,const float*mins,const float*maxs,
 const float*b,unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 return ActorCoverSightCurrent(ctx)&&ActorRouteSight(NULL,a,mins,maxs,b,pass,pass2,mask,blocked)&&
    ActorCoverSightCurrent(ctx);
}
static int ActorCoverNeighborhood(C1MapEngagement*c,const cod1ActorLease_t*target,
 const C1AC14Node*n,int*pass){
 cod1ActorRecord_t*a=c->actor;
 C1CoverSight query={0};
 C1EnemyNodeResult outcome;
 *pass=1;
 /* A still-live row deadline bypasses only this test. */
 if((int32_t)a->observations.row[target->sentientIndex].word[7]>c->now)return 1;
 query.operation=c->operation;query.target=*target;
 if(!ActorEnemyEndpoint(target,&query.point))return 0;
 memcpy(&query.operation->actor,a,sizeof(*a));
 memcpy(&query.operation->sentient,c->member,sizeof(*c->member));
 if(!ActorCoverSightCurrent(&query))return 0;
 outcome=G_Cod1CoverNeighborhood(a->goalGraphReceipt,c->member->defaults.team,c->now,
    &query.point,n,ActorCoverSightTrace,&query);
 if(outcome.receipt!=a->goalGraphReceipt||!ActorCoverSightCurrent(&query))return 0;
 if(outcome.refresh[0]){
  cod1SentientRecord_t*owner=cod1Sentients+target->sentientIndex;
  owner->nearestGraphReceipt=outcome.receipt;
  if(outcome.replace[0])owner->observation54=outcome.slot[0];
  owner->observation59=outcome.fallback[0];owner->observation58=1;
 }
 *pass=outcome.visible;
 if(g_debugMove.integer>1)
  G_Printf("[combat neighbor] owner=%u tick=%d enemy=%u xyz=%.1f %.1f %.1f nearest=%d cover=%u visible=%d refreshed=%u fallback=%u\n",
    c->owner->entity.slot,c->now,target->entity.slot,query.point.origin[0],query.point.origin[1],
    query.point.origin[2],(int)outcome.slot[0]-1,n->index,*pass,outcome.refresh[0],outcome.fallback[0]);
 return 1;
}

/* GAME 6A680. Both combat and script CanSee use the stored fraction.
 * A row belongs to one allocation of the target sentient and expires
 * strictly after stamp + latency. A stale row needs a new sight query. */
static int ActorMapSightFraction(const cod1ActorRecord_t*a,const cod1ActorLease_t*target,
                                 int now,int latency,float*visibility){
 const Cod1ObservationTarget*b;
 const uint32_t*w;
 float f;
 if(target->sentientIndex>=COD1_SENTIENT_CAPACITY||now<0||latency<0)return 0;
 b=a->observationTargets+target->sentientIndex;
 w=a->observations.row[target->sentientIndex].word;
 if(!target->serial||b->serial!=target->serial||!ActorRefEqual(&b->owner,&target->entity)||
    !w[2]||w[2]>(unsigned)now||(int32_t)(w[2]+(uint32_t)latency)<now)return 0;
 memcpy(&f,w+1,4);
 if(!isfinite(f)||f<0||f>1)return 0;
 *visibility=f;
 return 1;
}
/* A follow point (+4c) and an occupied cover node (+40) can coexist.
 * The former still belongs to the allied formation, even after the
 * movement state changes to combat. Never use an enemy as its anchor. */
static int ActorMapCombatOrder(const cod1ActorRecord_t*a,const cod1SentientRecord_t*t){
 const cod1SentientRecord_t*leader;
 const unsigned team=t->defaults.team;
 if(team!=1&&team!=2)return 0;
 if(!t->rawGoal.node004c&&!t->followPending)return !t->rawGoal.entityGoal.epoch;
 if(a->goal.assigned||!a->goal.assignment||!a->goalGraphReceipt||
    t->chainGraph!=a->goalGraphReceipt||!ActorRefEqual(&a->owner,&t->owner)||
    memcmp(a->goal.position,t->rawGoal.position,12))return 0;
 leader=ActorFollowTarget(t);
 /* Direct pursuit tracks an opposing body without a formation point.
  * Perception can independently select another opponent for firing. */
 if(leader&&t->followDirect==1&&leader->defaults.team==3-team) {
  cod1ActorLease_t target;
  return t->enemyKnown&&t->enemy.epoch&&SentientLeaseForEntity(&t->enemy,&target)&&
    target.serial&&target.sentientIndex<COD1_SENTIENT_CAPACITY&&
    ActorRefEqual(&target.entity,&t->enemy)&&cod1Sentients[target.sentientIndex].defaults.team==3-team;
 }
 return team==2&&leader&&leader!=t&&leader->defaults.team==team&&
   !ActorRefEqual(&leader->owner,&t->enemy);
}
static int ActorMapEnemySight(C1MapPathOperation*,const cod1ActorLease_t*,int,int,float*);
static int ActorMapCombatTarget(const C1MapEngagement*c,int latency,cod1ActorLease_t*target,float*visibility){
 const cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*t=c->member;
 if(!ActorLeaseValid(c->owner)||!t->enemyKnown||!t->enemy.epoch||
    !SentientLeaseForEntity(&t->enemy,target)||target->sentientIndex==c->owner->sentientIndex)return 0;
 /* Threat selection uses the opposite live team. The ally's leader
  * can be the player, but the selected opponent must be an Axis actor. */
 if(t->defaults.team==2&&(target->kind!=COD1_ACTOR_LEASE_ACTOR||
    cod1Sentients[target->sentientIndex].defaults.team!=1))return 0;
 if(ActorMapSightFraction(a,target,c->now,latency,visibility))return 1;
 return ActorMapEnemySight(c->operation,target,c->now,latency,visibility);
}
/* 65320. State 4 keeps following its script destination for a team-two
 * observer without sight. Team one requests SET 2 immediately. The
 * current opponent is retained in either case. A missed trace and a
 * refused query have different outcomes. */
static int ActorMapGoalCombat(C1MapEngagement*c,int*enter){
 const cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*t=c->member;
 cod1ActorLease_t target;
 float fraction;
 if(!enter||a->combat.active||!t->enemyKnown||!t->enemy.epoch||
    !ActorMapPathPlanning(c->operation))return 0;
 /* A script may neutralize a newly spawned actor after the goal
  * selected an enemy. The team write preserves the sentient reference
  * and 6BA60 exits before ranking. Keep the assigned destination and
  * the actual target allocation, without starting a new fight. The
  * retained target may be the SP player for a former Axis actor. */
 if(t->defaults.team==3){
  if(!a->alive||!a->goal.assignment||!a->goalGraphReceipt||
     !ActorLeaseValid(c->owner)||t!=cod1Sentients+c->owner->sentientIndex||
     !SentientLeaseForEntity(&t->enemy,&target)||target.sentientIndex==c->owner->sentientIndex||
     !target.serial||!ActorLeaseValid(&target)||target.sentientIndex>=COD1_SENTIENT_CAPACITY||
     (target.kind!=COD1_ACTOR_LEASE_ACTOR&&(target.kind!=COD1_ACTOR_LEASE_PLAYER||target.entity.slot))||
     !ActorRefEqual(&target.entity,&t->enemy)||
     a->observationTargets[target.sentientIndex].serial!=target.serial||
     !ActorRefEqual(&a->observationTargets[target.sentientIndex].owner,&target.entity))return 0;
  *enter=0;return 1;
 }
 if(t->defaults.team==1){*enter=1;return 1;}
 if(t->defaults.team!=2||
    !ActorMapCombatTarget(c,a->defaults.allocation.defaultsightlatency,&target,&fraction))return 0;
 *enter=fraction>0;
 return 1;
}
/* 616E0 measures the lead, the partial segment at +388, then the
 * remaining reversed path records. The projection bounds are inclusive,
 * while an exact brush against the squared radius is allowed. */
static int C1AC14Segment(float x,float y,float nx,float ny,float length,float limit,
 const float*origin,const float*enemy){
 const float cross=(float)((double)y*nx-(double)x*ny);
 float dot;
 if((double)cross*cross>=limit)return 0;
 dot=(float)((double)x*nx+(double)y*ny);
 if(dot>=0){
  if(dot<=length)return 1;
  if(origin){
   x=(float)((double)origin[0]-enemy[0]);
   y=(float)((double)origin[1]-enemy[1]);
  }else{
   x=(float)((double)length*nx+x);
   y=(float)((double)length*ny+y);
  }
 }
 return (double)x*x+(double)y*y<limit;
}
static int C1AC14PathNear(const unsigned char*p,const float*origin,const float*enemy,float limit){
 int i=C1PFShort(p,0x388);
 float d=C1PFFloat(p,0x3ac),nx=C1PFFloat(p,0x398),ny=C1PFFloat(p,0x39c);
 float x=(float)((double)d*nx+origin[0]),y=(float)((double)d*ny+origin[1]);
 if(i<0||i>=32||!isfinite(limit)||limit<0)return -1;
 x=(float)((double)enemy[0]-x);y=(float)((double)enemy[1]-y);
 if(C1AC14Segment(x,y,nx,ny,d,limit,origin,enemy))return 1;
 d=C1PFFloat(p,0x3b4);
 if(!d)--i;
 for(;i>=0;--i){
  const unsigned char*w=p+28*i;
  if(i!=C1PFShort(p,0x388))d=C1PFFloat(w,20);
  x=(float)((double)enemy[0]-C1PFFloat(w,0));
  y=(float)((double)enemy[1]-C1PFFloat(w,4));
  if(C1AC14Segment(x,y,C1PFFloat(w,12),C1PFFloat(w,16),d,limit,NULL,NULL))return 1;
 }
 return 0;
}
/* 58443..586B6. Test a route to the selected node without altering
 * the script goal. On a miss 52270 preserves the previous path. */
extern int MapSessionInterruptGraphBegin(GscSession*,uint64_t,uint64_t,
 const GscActorAnimationRequest*,int(*)(void*),void*);
extern int MapSessionCoverGraphBegin(GscSession*,uint64_t,uint64_t,const GscActorMethodRequest*);
extern int MapSessionInterruptGraphEnd(GscSession*,uint64_t,uint64_t,const GscEntityRef*);
static int ActorCoverRoute(C1MapEngagement*c,const cod1ActorRouteRequest_t*request,
 C1PNActorRouteResult*result){
 C1MapPathOperation*operation=c->operation;
 C1ActorMapCommand*m=operation->interrupt;
 const uint64_t graph=c->actor->goalGraphReceipt;
 int ok;
 if(operation->cover&&(m||!ActorRefEqual(&request->actor,&operation->cover->entity)||
    !MapSessionCoverGraphBegin(c->session,c->id,graph,operation->cover)))return 0;
 if(m&&(!ActorRefEqual(&request->actor,&m->lease.entity)||
    !MapSessionInterruptGraphBegin(c->session,c->id,graph,m->q,m->current,m->ctx)))return 0;
 ok=G_Cod1ActorRoutePublish(c->session,c->id,request,ActorMapPathPlanning,operation,result);
 if((m||operation->cover)&&!MapSessionInterruptGraphEnd(c->session,c->id,graph,&c->owner->entity))return 0;
 return ok;
}
static int ActorCoverReplacement(const C1MapPathOperation*operation,const cod1ActorRecord_t*a){
 return operation&&((operation->interrupt&&ActorMapCoverClaimQueued(a))||
   ((operation->cover||operation->coverRefresh)&&a->turretMount.currentStack[0]==1&&a->critical.stack[0]==1&&ActorCoverBinding(a)));
}
/* +40 can also be the temporary observation point chosen by 5A520.
 * It has physical ownership, with no directional cover animation and
 * no change to the scripted goal or the formation's +4C. */
static int ActorMapSearchClaim(const C1MapEngagement*c){
 const cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*s=c->member;
 C1AC14Node n;
 if(!s->rawGoal.node0040)return !s->claimGraph&&!a->turretMount.claimedNode40;
 return a->combat.active&&a->turretMount.currentStack[0]==2&&!a->combat.coverRoot&&
   a->combat.receipt==a->goalGraphReceipt&&ActorClaimRead(c->owner,c->now,&n)&&C1AC14ReacquireNode(&n);
}
static int ActorMapLeaveSearchPoint(C1MapEngagement*c){
 return ActorMapSearchClaim(c)&&(!c->member->rawGoal.node0040||ActorClaimChange(c->owner,c->now,NULL));
}
static int ActorMapNodeRoute(C1MapEngagement*c,const cod1ActorLease_t*target,
 const C1AC14Node*n,int*pass){
 cod1ActorRecord_t*a=c->actor;
 const int linked=a->scriptedAux.link==FRESH_LINK_ATTACHED;
 C1MapPathOperation*operation=c->operation;
 const cod1ActorLease_t*l=c->owner;
 const float*from=g_entities[l->entity.slot].r.currentOrigin;
 unsigned char*p=(unsigned char*)a->defaults.pathWords;
 const double x=(double)from[0]-n->position[0],y=(double)from[1]-n->position[1];
 const double z=(double)from[2]-n->position[2];
 const float z2=(float)(z*z);
 C1PNActorRouteResult result={0};
 cod1ActorRouteRequest_t request={0};
 if(!C1AC14Position(from))return 0;
 /* A passenger can see a candidate from the moving parent. Its world
  * position cannot establish arrival or a claim, even inside one unit.
  * Use the same linked path clear as pursuit, without a 52270 endpoint. */
 if(linked&&(!ActorLinkedBaseCurrent(a)||c->member->rawGoal.node0040||c->member->claimGraph||
    a->turretMount.claimedNode40||!a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
    (!C1AC14Valid(n)&&!C1AC14ReacquireNode(n))))return 0;
 if(c->member->rawGoal.node0040){
  C1AC14Node owned;
  if(!ActorClaimRead(l,c->now,&owned))return 0;
  /* During another interrupt, 586D0 may evaluate a replacement while
   * the previous reservation still protects its path. */
  if(memcmp(n,&owned,sizeof(owned))&&
     !(a->turretMount.currentStack[0]==2&&a->scriptedController.timer28==205&&
       C1AC14ReacquireNode(n)&&C1AC14ReacquireNode(&owned))&&
     !(ActorCoverReplacement(operation,a)&&C1AC14Valid(&owned)))return 0;
 }
 *pass=1;
 if(!linked&&x*x+y*y+z2<=1){
  if(!C1PFRetire(p,p,from))return 0;
  C1PFSetWord(p,0x380,0);a->pathGraphReceipt=0;a->defaults.cell0774=0;
  return 1;
 }
 memcpy(&operation->actor,a,sizeof(*a));memcpy(&operation->sentient,c->member,sizeof(*c->member));
 operation->actor.pathPlanning=1;
 request.actor=l->entity;request.time=c->now;request.allowTraverse=1;
 if(!linked)request.nodeSlot=n->index+1;
 memcpy(request.goal,n->position,12);
 if(!ActorCoverRoute(c,&request,&result)||
    !ActorMapPathOwner(operation)||!ActorMapRouteGoal(l,a)||!ActorLeaseValid(target)||
    !ActorRefEqual(&target->entity,&c->member->enemy))return 0;
 if(g_debugMove.integer>1)
  G_Printf("[combat travel] owner=%u tick=%d node=%u action=%d start=%d end=%d count=%d length=%.2f\n",
   l->entity.slot,c->now,n->index,result.action,result.start.node,result.goal.node,C1PFShort(p,0x380),C1PFFloat(p,0x3ac));
 if(linked){
  if(result.action!=C1PN_ACTOR_ROUTE_LINKED_CLEAR||result.startQueries||result.goalQueries||
     a->pathPlanning||a->pathGraphReceipt||a->defaults.cell0774||C1PFWord(p,0x380)||
     !ActorLinkedBaseCurrent(a))return 0;
  *pass=0;return 1;
 }
 if(result.action==C1PN_ACTOR_ROUTE_EMPTY){*pass=0;return 1;}
 if((result.action!=C1PN_ACTOR_ROUTE_RETAINED&&result.action!=C1PN_ACTOR_ROUTE_BUILT)||
    a->pathGraphReceipt!=a->goalGraphReceipt||!C1PFData(p,from)||
    C1PFShort(p,0x388)>=C1PFShort(p,0x382))return 0;
 return 1;
}
static int ActorCoverTravel(C1MapEngagement*c,const cod1ActorLease_t*target,
 const C1AC14Node*n,int*pass){
 cod1ActorRecord_t*a=c->actor;
 const cod1ActorLease_t*l=c->owner;
 const float*from=g_entities[l->entity.slot].r.currentOrigin;
 unsigned char*p=(unsigned char*)a->defaults.pathWords;
 const double z=(double)from[2]-n->position[2];
 const float z2=(float)(z*z);
 unsigned i;
 if(!ActorMapNodeRoute(c,target,n,pass))return 0;
 if(!*pass||!C1PFShort(p,0x380))return 1;
 if((c->member->rawGoal.node004c||c->member->followPending)&&!ActorMapCombatOrder(a,c->member))return 0;
 for(i=0;i<COD1_SENTIENT_CAPACITY;i++){
  const cod1SentientRecord_t*s=cod1Sentients+i;
  const float*enemy;
  cod1ActorLease_t lease;
  double dx,dy,distance;
  float limit;
  int nearPath;
  if(s->activation<0||(s->defaults.team&31u)!=(3u-c->member->defaults.team))continue;
  if(i!=target->sentientIndex&&(int32_t)((uint32_t)c->now-a->observations.row[i].word[6])>5000)continue;
  if(!SentientLeaseForEntity(&s->owner,&lease)||lease.sentientIndex!=i)return 0;
  if(i!=target->sentientIndex&&a->observations.row[i].word[6]&&
     !ActorVisibilityBinding(a,&lease))return 0;
  enemy=g_entities[lease.entity.slot].r.currentOrigin;
  if(!C1AC14Position(enemy))return 0;
  dx=(double)from[0]-enemy[0];dy=(double)from[1]-enemy[1];
  /* Retail reuses the saved vertical square from the node distance. */
  distance=(dx*dx+dy*dy+z2)*0.5;
  limit=distance>32400?(float)distance:32400.0f;
  nearPath=C1AC14PathNear(p,from,enemy,limit);
  if(g_debugMove.integer>1)G_Printf("[combat travel] owner=%u tick=%d enemy=%u limit=%.1f near=%d\n",
   l->entity.slot,c->now,s->owner.slot,limit,nearPath);
  if(nearPath<0)return 0;
  if(nearPath){
   if(!C1PFRetire(p,p,from))return 0;
   C1PFSetWord(p,0x380,0);a->pathGraphReceipt=0;a->defaults.cell0774=0;
   *pass=0;break;
  }
 }
 return 1;
}
/* 586D0 consumes one node per call. Reuse the remaining nodes even
 * after the exposed action has retired the travel path. */
/* 58370 applies the same sight and route tests to a new candidate
 * and to the current claim during a long approach. */
static int ActorMapCoverSearch(C1MapEngagement*c,unsigned retrySlot){
 cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*t=c->member;
 const unsigned team=t->defaults.team;
 C1AC14Score weight={0};
 C1AC14List list;
 unsigned i;
 weight.retrySlot=retrySlot;
 weight.lastSlot=t->rawGoal.node004c;
 if(weight.lastSlot&&t->chainGraph!=a->goalGraphReceipt)return 0;
 memcpy(weight.origin,g_entities[c->owner->entity.slot].r.currentOrigin,12);
 for(i=0;i<4;i++){
  const Cod1ActorSuppressionPlane*p=a->suppressionPlanes+i;
  if((int32_t)p->since>0){
   float*r=weight.plane[weight.planes++];
   r[0]=p->normal[0];r[1]=p->normal[1];r[2]=p->limit;
  }
 }
 if(!G_Cod1CoverSearch(a->goalGraphReceipt,team,c->now,c->owner->serial,t->rawGoal.position,t->defaults.goalradius,&weight,&list))return 0;
 memcpy(a->combat.candidates,list.nodes,sizeof(list.nodes));
 a->nativeThreatCount7c8=list.count;a->combat.receipt=a->goalGraphReceipt;
 return 1;
}
static int ActorMapCoverTest(C1MapEngagement*c,const cod1ActorLease_t*target,
                              const C1AC14Node*n,int*root){
 cod1ActorRecord_t*a=c->actor;
 const float*enemy=g_entities[target->entity.slot].r.currentOrigin;
 int arc;
 *root=0;
 arc=C1AC14Arc(n,enemy);
 if(g_debugMove.integer>1)
  G_Printf("[combat cover] owner=%u tick=%d physical=%u kind=%u arc=%d count=%u\n",
     c->owner->entity.slot,c->now,n->index,n->kind,arc,a->nativeThreatCount7c8);
 if(arc<0||n->kind==12)return 0;
 if(arc){
  int pass;
  if(!ActorCoverNeighborhood(c,target,n,&pass))return 0;
  if(pass&&!ActorCoverTravel(c,target,n,&pass))return 0;
  if(pass)*root=arc;
 }
 return 1;
}
static int ActorMapCoverAttempt(C1MapEngagement*c,const cod1ActorLease_t*target,int search){
 cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*t=c->member;
 const unsigned team=t->defaults.team;
 const float*enemy=g_entities[target->entity.slot].r.currentOrigin;
 const C1AC14Node*n;
 int arc,available;
 /* 5B600 can run twice before the state dispatcher. Recheck the
  * current graph and owner, then repeat the normal candidate search. */
 if(t->rawGoal.node0040){
  C1AC14Node held;
  if(!search&&!a->nativeThreatCount7c8&&a->turretMount.currentStack[0]==2)
   return ActorMapSearchClaim(c);
  if(!ActorCoverReplacement(c->operation,a)||
     !ActorClaimRead(c->owner,c->now,&held)||!C1AC14Valid(&held))return 0;
 }
 if(a->nativeThreatCount7c8>C1AC14_MAX||
    !a->goalGraphReceipt||(!a->goal.assigned&&!ActorMapRouteGoal(c->owner,a))||!C1AC14Position(enemy))return 0;
 if(!a->nativeThreatCount7c8){
  if(!search)return 1;
  if(!ActorMapCoverSearch(c,0))return 0;
 }
 if(a->combat.receipt!=a->goalGraphReceipt)return 0;
 a->combat.attempt=c->now;
 if(!a->nativeThreatCount7c8)return 1;
 n=a->combat.candidates+a->nativeThreatCount7c8-1;
 /* 58370 rechecks the owner even when this node was previously free. */
 if(!G_Cod1CoverAvailable(a->goalGraphReceipt,team,c->now,c->owner->serial,n,&available))return 0;
 if(!available){--a->nativeThreatCount7c8;return 1;}
 if(!ActorMapCoverTest(c,target,n,&arc))return 0;
 if(arc){c->choice=*n;c->coverRoot=arc;return 1;}
 /* 587EE releases only a rejected candidate that we actually own. */
 if(t->rawGoal.node0040==n->index+1&&!ActorClaimChange(c->owner,c->now,NULL))return 0;
 if(!G_Cod1CoverInvalid(a->goalGraphReceipt,team,c->now,c->owner->serial,n))return 0;
 --a->nativeThreatCount7c8;
 return 1;
}
/* 58A40 uses the full displacement and a strict three-unit radius. */
static int ActorMapAtCover(const float*origin,const C1AC14Node*n){
 const double x=(double)origin[0]-n->position[0],y=(double)origin[1]-n->position[1];
 const double z=(double)origin[2]-n->position[2];
 return ((z*z+y*y)+x*x)<9;
}
static int ActorMapCoverPath(const cod1ActorRecord_t*a,const float*origin,const C1AC14Node*n){
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 return a->pathGraphReceipt==a->goalGraphReceipt&&C1PFData(p,origin)&&
   C1PFFloat(p,0x38c)==n->position[0]&&C1PFFloat(p,0x390)==n->position[1]&&
   C1PFFloat(p,0x394)==n->position[2];
}
static int ActorMapTakeCover(C1MapEngagement*c,int queueChange){
 cod1ActorRecord_t*a=c->actor;
 const C1AC14Node*n=&c->choice;
 const float*origin=g_entities[c->owner->entity.slot].r.currentOrigin;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 if(!C1AC14Valid(n)||!C1AC14Position(origin)||c->now>INT_MAX-550||
    (!ActorMapAtCover(origin,n)&&!ActorMapCoverPath(a,origin,n)))return 0;
 if(queueChange){
  if(!a->combat.active||a->turretMount.currentTop||a->turretMount.currentStack[0]!=2||
     queue.top||(queue.command_count?!ActorMapCoverClaimQueued(a):queue.stack[0]!=2)||
     !Cod1ActorCriticalAppend(&queue,1,1)||queue.command_count!=1||
     queue.commands[0].operation!=1||queue.commands[0].state!=1)return 0;
  queue.stack[0]=1;
 }
 if(!GscMapCoverSource(c->coverRoot)||!ActorClaimChange(c->owner,c->now,n))return 0;
 a->combat.coverRoot=c->coverRoot;
 a->nativeThreatCount7c8=0;
 if(queueChange)ActorStateQueueCommit(a,&queue);
#ifdef C1_ACTOR_BENCH_EVENTS
 if(c1ab.active)C1AB_Cover(a,n->index,C1AB_CLAIM);
#endif
 if(g_debugMove.integer>1)
  G_Printf("[combat claim] owner=%u tick=%d node=%u queued=%d path=%d\n",
   c->owner->entity.slot,c->now,n->index,queueChange,C1PFShort((const unsigned char*)a->defaults.pathWords,0x380));
 return 1;
}
static void ActorMapCombatTimer(cod1ActorScriptedController_t*,int,int);
/* 5A2E0 keeps a physical cover claim when leaving 2 for 1. 58A90
 * reuses the current route only if its exact endpoint is that node. */
/* 58A90 and 58F00 use the same arrival timers. The latter also
 * asks 58CA0 for a fresh cover angle during this very visit. */
static int ActorMapCoverArrive(cod1ActorRecord_t*a,const C1AC14Node*n,int now){
 float yaw;
 if(now<0||now>INT_MAX-550||!ActorQuantizeAngle(n->yaw,&yaw))return 0;
 ActorMapCombatTimer(&a->scriptedController,now,101);
 a->defaults.allocation.cell0120=1;
 a->nativeData.orientation.pitch=0;
 a->nativeData.orientation.yaw=a->nativeData.orientation.yawCopy=yaw;
#ifdef C1_ACTOR_BENCH_EVENTS
 if(c1ab.active)C1AB_Cover(a,n->index,C1AB_ARRIVE);
#endif
 return 1;
}
enum { C1_COVER_REENTER=2, C1_COVER_SEARCH=3, C1_COVER_EXPOSED=4 };
static int ActorMapCoverHold(C1MapEngagement*c,const C1AC14Node*n,const float*enemy,
                             int arrived,uint64_t frame){
 cod1ActorRecord_t*a=c->actor;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1SentientRecord_t*s=c->member;
 const int refresh=arrived||c->now-m->base_entered_ms>=250;
 int root=a->combat.coverRoot,source;
 if(!frame||!ActorCoverBinding(a)||n->index+1!=s->rawGoal.node0040||
    c->now<m->base_entered_ms||m->timer28!=(arrived?100:101))return 0;
 if(refresh){
  if(!C1AC14Position(s->rawGoal.position)||!isfinite(s->defaults.goalradiusSquared)||
     s->defaults.goalradiusSquared<0||!C1AC14Valid(n))return 0;
  /* 58F00 enters action 101 before 58CA0 tests the claimed node,
   * not the Actor origin. An out-of-goal claim requests SET 1 via
   * 4DEA0 before the arc test. EXIT1 owns the release and ENTER1
   * starts a fresh search. This is not a failed shot at this node. */
  if(!C1MMP14_RangeInner(s->rawGoal.position,s->defaults.goalradiusSquared,n->position)){
   if(arrived&&!ActorMapCoverArrive(a,n,c->now))return 0;
   return C1_COVER_REENTER;
  }
  root=C1AC14Arc(n,enemy);
 }
 if(root<0||(arrived&&!ActorMapCoverArrive(a,n,c->now)))return 0;
 if(!root){
  a->combat.coverRoot=0;
  if(refresh)m->base_entered_ms=c->now;
  return C1_COVER_SEARCH;
 }
 source=GscMapCoverSource(root);
 if(!source)return 0;
 if(refresh){a->combat.coverRoot=root;m->base_entered_ms=c->now;}
 a->mapPath.frame=frame;a->mapPath.goal=a->goal.assignment;
 a->mapPath.category=a->nativeMode264?a->nativeMode264:3;
 a->mapPath.source=source;a->mapPath.kind=1;
 a->defaults.allocation.cell0120=1;
#ifdef C1_ACTOR_BENCH_EVENTS
 if(c1ab.active)C1AB_Cover(a,n->index,C1AB_HOLD);
#endif
 return 1;
}
static int ActorMapCoverEnter(void*ctx,int phase,int state,int related,int*out){
 C1MapEngagement*c=ctx;
 cod1ActorRecord_t*a=c->actor;
 const float*origin=g_entities[c->owner->entity.slot].r.currentOrigin;
 C1AC14Node n;
 if(!out||!a->combat.active||!ActorClaimRead(c->owner,c->now,&n)||!C1AC14Valid(&n)||
    !ActorRefEqual(&c->member->enemy,&a->combat.enemy))return 0;
 *out=0;
 /* Both a critical PUSH and an injury PUSH can follow SET 1 in the
  * same queue. Validate the retained endpoint before either ENTER can
  * mutate the controller, including when already within arrival range. */
 if(phase==COD1_ACTOR_STATE_EXIT&&state==2&&related==1)
  return !a->critical.top||(c->now==level.time&&
    (a->pathGraphReceipt?ActorMapCoverPath(a,origin,&n):ActorMapAtCover(origin,&n)));
 if(phase!=COD1_ACTOR_STATE_ENTER||state!=1||(related!=1&&related!=2)||c->now>INT_MAX-550)return 0;
 if(ActorMapAtCover(origin,&n))return ActorMapCoverArrive(a,&n,c->now);
 if(!ActorMapCoverPath(a,origin,&n))return 0;
 ActorMapCombatTimer(&a->scriptedController,c->now,100);
 return 1;
}
/* One real state-consumer visit: EXIT 2, ENTER 1, SUSPEND 1, ENTER 8.
 * The previous contents of the unused actual stack slot are not a state
 * owner. ENTER 8 receives that old value as related. */
static int ActorMapCoverCriticalEnter(void*ctx,int phase,int state,int related,int*out){
 C1MapEngagement*c=ctx;
 if((phase==COD1_ACTOR_STATE_EXIT&&state==2)||(phase==COD1_ACTOR_STATE_ENTER&&state==1))
  return ActorMapCoverEnter(ctx,phase,state,related,out);
 return ((phase==COD1_ACTOR_STATE_SUSPEND&&state==1&&related==COD1_CRITICAL_STATE)||
         (phase==COD1_ACTOR_STATE_ENTER&&state==COD1_CRITICAL_STATE))&&
         (c->actor->scriptedController.timer28==100||
          (c->actor->scriptedController.timer28==101&&c->actor->defaults.allocation.cell0120==1))&&
        ActorLocomotionState(c->actor,phase,state,related,out);
}
static int ActorMapConsumeCover(const cod1ActorLease_t*l,int now){
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 C1MapEngagement c={l,a,cod1Sentients+l->sentientIndex,now};
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t callbacks={&c,ActorMapCoverEnter};
 const int push=queue.top==1;
 if(!ActorMapCoverQueued(a)||a->scriptedController.revision==UINT64_MAX)return 0;
 if(push)callbacks.invoke=ActorMapCoverCriticalEnter;
 ActorControllerActualRead(a,&actual);
 if(!Cod1ActorStateConsume(&actual,&queue,now,&callbacks)||actual.top!=push||actual.stack[0]!=1||
    queue.top!=push||queue.command_count||queue.stack[0]!=1||
    (push&&(actual.stack[1]!=COD1_CRITICAL_STATE||queue.stack[1]!=COD1_CRITICAL_STATE)))return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 ++a->scriptedController.revision;
 return 1;
}
static int ActorMapClearPath(cod1ActorRecord_t*,const float*);
static void ActorMapResumeGoal(cod1ActorRecord_t*,int);
/* 59EA0 tests a signed, strictly future deadline on the selected row.
 * 58A90 tests the same row for team two if every candidate failed. */
static int ActorMapCoverOrder(const C1MapEngagement*c,const cod1ActorLease_t*target){
 const cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*s=c->member;
 if(!a->combat.active||!ActorLeaseValid(target)||target->sentientIndex==c->owner->sentientIndex||
    !ActorRefEqual(&target->entity,&s->enemy)||!ActorRefEqual(&a->combat.enemy,&s->enemy)||
    !ActorVisibilityBinding(a,target))return -1;
 return (int32_t)a->observations.row[target->sentientIndex].word[7]>c->now;
}
/* 58C70 releases a state-one claim. 5A2E0 may arrive without any
 * claim after a hidden-target order. Both use the same ENTER1 search.
 * If it exhausts the list, complete ENTER2 or ENTER4 on this dispatch. */
static int ActorMapCoverReplace(void*ctx,int phase,int state,int related,int*out){
 C1MapEngagement*c=ctx;
 cod1ActorRecord_t*a=c->actor;
 const cod1ActorLease_t*l=c->owner;
 const cod1SentientRecord_t*s=c->member;
 cod1ActorLease_t target;
 C1AC14Node n;
 if(!out||!a->combat.active||c->now>INT_MAX-550||
    !ActorRefEqual(&a->combat.enemy,&s->enemy))return 0;
 *out=0;
 if(phase==COD1_ACTOR_STATE_EXIT&&state==1&&(related==1||related==2))
  return ActorClaimRead(l,c->now,&n)&&ActorClaimChange(l,c->now,NULL);
 if(!a->turretMount.claimedNode40Known||(s->defaults.team!=1&&s->defaults.team!=2))return 0;
 if(phase==COD1_ACTOR_STATE_EXIT&&state==2&&related==1)
  return a->scriptedController.timer28==202&&SentientLeaseForEntity(&s->enemy,&target)&&
   ActorMapCoverOrder(c,&target)==1&&ActorMapLeaveSearchPoint(c);
 if(s->rawGoal.node0040||s->claimGraph||a->turretMount.claimedNode40)return 0;
 if(phase!=COD1_ACTOR_STATE_ENTER||(related!=1&&(related!=2||state!=1)))return 0;
 if(state==2)return 1;
 if(!SentientLeaseForEntity(&s->enemy,&target)||target.sentientIndex==l->sentientIndex)return 0;
 if(state==4)return s->defaults.team==2&&c->now<=INT_MAX-2000&&ActorMapCoverOrder(c,&target)==1;
 if(state!=1)return 0;
 memset(&c->choice,0,sizeof(c->choice));c->coverRoot=0;
 do{
  if(!ActorMapCoverAttempt(c,&target,1))return 0;
  if(c->choice.kind){
   if(!ActorMapTakeCover(c,0))return 0;
   return ActorMapCoverEnter(c,phase,state,1,out);
  }
 }while(a->nativeThreatCount7c8);
 *out=2;
 if(s->defaults.team==2){
  const int order=ActorMapCoverOrder(c,&target);
  if(order<0)return 0;
  if(order)*out=4;
 }
 return 1;
}
static int ActorMapPlanCoverChange(const cod1ActorRecord_t*a,cod1ActorCriticalState_t*q,int next){
 if((next!=1&&next!=2)||q->top)return 0;
 if(q->command_count)return next==2&&ActorMapCoverExitQueued(a);
 if((q->stack[0]!=1&&(q->stack[0]!=2||next!=1))||
    q->stack[0]!=a->turretMount.currentStack[0]||!Cod1ActorCriticalAppend(q,1,next))return 0;
 q->stack[0]=next;
 return 1;
}
/* Neither the old cover claim nor a suspended pain frame can authorize
 * the visibility query on return to open combat. Bind the actual stacks
 * first, then resolve 5A210 on the same tick before the next think. */
static int ActorMapOpenCombat(C1MapEngagement*c){
 cod1ActorRecord_t*a=c->actor;
 C1MapPathOperation*op=c->operation;
 cod1ActorLease_t target;
 float visible;
 if(!op||!a->combat.active||c->now<0||c->now>INT_MAX-550||
    a->turretMount.currentTop||a->turretMount.currentStack[0]!=2||
    a->critical.top||a->critical.stack[0]!=2||a->critical.command_count||
    a->turretMount.claimedNode40||c->member->rawGoal.node0040||c->member->claimGraph||
    !ActorRefEqual(&c->member->enemy,&a->combat.enemy))return 0;
 op->actor=*a;op->sentient=*c->member;
 if(!ActorMapCombatTarget(c,a->defaults.allocation.defaultsightlatency,&target,&visible))return 0;
 a->combat.attempt=c->now;
 ActorMapCombatTimer(&a->scriptedController,c->now,visible>0?200:202);
 return 1;
}
static int ActorMapChangeCover(C1MapEngagement*c,int next){
 cod1ActorRecord_t*a=c->actor;
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t callbacks={c,ActorMapCoverReplace};
 C1MapPathOperation*op=c->operation;
 if(!op||op->frame.request.now!=c->now||c->now!=level.time||
    memcmp(c->owner,&op->frame.clock.owner.lease,sizeof(*c->owner))||
    !ActorLeaseValid(c->owner)||a!=cod1Actors+c->owner->actorIndex||
    c->member!=cod1Sentients+c->owner->sentientIndex)return 0;
 ActorControllerActualRead(a,&actual);
 if(a->scriptedController.revision==UINT64_MAX||actual.top||
    (actual.stack[0]!=1&&(actual.stack[0]!=2||next!=1||queue.command_count))||
    !ActorMapPlanCoverChange(a,&queue,next))return 0;
 if(!Cod1ActorStateConsume(&actual,&queue,c->now,&callbacks)||actual.top||queue.top||
    queue.command_count||queue.stack[0]!=actual.stack[0]||
    (actual.stack[0]==1?!ActorCoverBinding(a):
     (actual.stack[0]!=2&&actual.stack[0]!=4)||c->member->rawGoal.node0040))return 0;
 if(actual.stack[0]==4&&!ActorMapClearPath(a,g_entities[c->owner->entity.slot].r.currentOrigin))return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 if(actual.stack[0]==4)ActorMapResumeGoal(a,c->now);
 else if(actual.stack[0]==2&&!ActorMapOpenCombat(c))return 0;
 ++a->scriptedController.revision;
 if(g_debugMove.integer>1)
  G_Printf("[cover change] owner=%u tick=%d request=%d state=%d node=%u action=%d\n",
   c->owner->entity.slot,c->now,next,actual.stack[0],c->member->rawGoal.node0040,a->scriptedController.timer28);
 return 1;
}
static int ActorMapEnterCombat(void*ctx,int phase,int state,int related,int*out){
 C1MapEngagement*c=ctx;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1ActorLease_t enemy;
 float value;
 if(state==1)return ActorMapCoverEnter(ctx,phase,state,related,out);
 if(!out||c->member->rawGoal.node0040)return 0;
 *out=0;
 if(phase==COD1_ACTOR_STATE_EXIT&&state==4&&related==2)return 1;
 if(phase!=COD1_ACTOR_STATE_ENTER||state!=2||a->combat.active||
    (related!=4&&(related!=3||!ActorMapPreviousTurret(c->operation,a)))||
    !ActorMapCombatTarget(c,a->defaults.allocation.defaultsightlatency,&enemy,&value)||
    !ActorMapCoverAttempt(c,&enemy,1)||c->now>INT_MAX-550)return 0;
 if(c->choice.kind){
  if(!ActorMapTakeCover(c,0))return 0;
  *out=1;
 }else ActorMapCombatTimer(m,c->now,value>0?200:202);
 a->combat.active=1;a->combat.enemy=enemy.entity;
 return 1;
}
/* The short-latency sight query in 5A670 can follow 5A42F in the
 * same visit. Its owner is still the path observation, including the
 * rearmed deadline when the actor already reached its goal. */
static int ActorMapCombatNextPath(const C1MapEngagement*c,int count){
 cod1ActorRecord_t*a=c->actor;
 const int now=c->now;
 if(now<0||now>INT_MAX-2999||count<0)return -1;
 if(count||now<=a->combat.nextPath)return 0;
 if(!ActorMapPathPlanning(c->operation))return -1;
 a->combat.nextPath=now+(now==a->activation?50:2999);
 c->operation->actor.combat.nextPath=a->combat.nextPath;
 return 1;
}
/* ActorRoutePublish has checked the whole planning snapshot at the last
 * callback. Reconcile only the outputs of the script destination query.
 * In particular, a miss can retire the path and update the nearest node
 * without selecting a new action. Other actor or target edits must fail. */
static int ActorMapCombatPathDone(const C1MapEngagement*c,const C1PNActorRouteResult*r){
 C1MapPathOperation*op=c->operation;
 const cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*s=c->member;
 if(!op->actor.pathPlanning||a->pathPlanning)return 0;
 op->actor.pathPlanning=0;
 if(r->action!=C1PN_ACTOR_ROUTE_RETAINED){
  memcpy(op->actor.defaults.pathWords,a->defaults.pathWords,sizeof(a->defaults.pathWords));
  op->actor.defaults.cell0774=a->defaults.cell0774;
  op->actor.pathGraphReceipt=a->pathGraphReceipt;
 }
 if(r->startQueries){
  op->sentient.nearestGraphReceipt=s->nearestGraphReceipt;
  op->sentient.observation54=s->observation54;
  op->sentient.observation58=s->observation58;
  op->sentient.observation59=s->observation59;
 }
 return ActorMapPathPlanning(op);
}
/* The route decision can reuse two seconds of sight. Allied heading
 * (55700) needs a one-second sample. Refresh the same enemy while the
 * path still owns the perception pass, before publishing a new gait. */
static int ActorMapCombatTravelSight(const C1MapEngagement*c,const cod1ActorLease_t*enemy){
 cod1ActorLease_t current;
 float fraction;
 if(c->member->defaults.team!=2||c->actor->defaults.allocation.cell0134)return 1;
 return ActorLeaseValid(enemy)&&ActorRefEqual(&c->member->enemy,&enemy->entity)&&
    ActorMapCombatTarget(c,1000,&current,&fraction)&&
    current.serial==enemy->serial&&current.sentientIndex==enemy->sentientIndex&&
    current.actorIndex==enemy->actorIndex&&ActorRefEqual(&current.entity,&enemy->entity);
}
/* State 8 retains the previous gait without visiting 214/215. Its
 * movement still reads the same one-second observation. A released
 * target and the 211 sidestep have separate heading rules. */
static int ActorMapRetainedHeadingSight(const C1MapEngagement*c){
 const cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*s=c->member;
 cod1ActorLease_t target;
 if(!a->combat.active||s->defaults.team!=2||!s->enemy.epoch||
    a->defaults.allocation.cell0120!=4||a->defaults.allocation.cell0134||
    a->scriptedController.timer28==211)return 1;
 return s->enemyKnown&&ActorRefEqual(&a->combat.enemy,&s->enemy)&&
    SentientLeaseForEntity(&s->enemy,&target)&&ActorMapCombatTravelSight(c,&target);
}
/* 5A42F and 5B12E ask 51F90 for the script destination, not a
 * cover candidate. The original zero allowance forces an exact endpoint
 * check. Preserve both the Sentient reference and the current graph. */
static int ActorMapCombatGoalPath(C1MapEngagement*c,const cod1ActorLease_t*enemy){
 cod1ActorRecord_t*a=c->actor;
 C1MapPathOperation*operation=c->operation;
 C1PNActorRouteResult result={0};
 cod1ActorRouteRequest_t request={0};
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 if(!ActorMapSearchClaim(c)||!ActorMapCombatOrder(a,c->member)||
    !ActorMapRouteGoal(c->owner,a)||C1PFShort(p,0x380)>0||a->rawGoalCell078f)return 0;
 /* 5A42F and 5B136 both test the actual count after 51F90 returns.
  * A blocked query leaves the route empty until a later visit. */
 switch(ActorMapRouteQuery(c->owner,a,c->now)){
 case C1_ROUTE_QUERY:break;
 case C1_ROUTE_WAIT:return 1;
 default:return 0;
 }
 if(!ActorMapPathPlanning(operation))return 0;
 operation->actor.pathPlanning=1;
 request.actor=c->owner->entity;request.time=c->now;request.allowTraverse=1;
 memcpy(request.goal,c->member->rawGoal.position,sizeof(request.goal));
 if(!G_Cod1ActorRoutePublish(c->session,c->id,&request,ActorMapPathPlanning,operation,&result)||
    !ActorMapCombatPathDone(c,&result)||!ActorMapRouteGoal(c->owner,a)||
    !ActorLeaseValid(enemy)||!ActorRefEqual(&enemy->entity,&c->member->enemy))return 0;
 if(g_debugMove.integer>1)
  G_Printf("[combat path] owner=%u tick=%d node=%u action=%d start=%d end=%d count=%d length=%.2f\n",
    c->owner->entity.slot,c->now,a->goal.node.index,result.action,result.start.node,result.goal.node,
    C1PFShort(p,0x380),C1PFFloat(p,0x3ac));
 return 1;
}
static void ActorMapCombatTimer(cod1ActorScriptedController_t*m,int now,int action){
 m->timer28=action;m->timer2c=now+50;m->timer34=now+550;
}
static int ActorMapRefreshEnemyHead(C1MapPoseCall*,const cod1ActorLease_t*);
static int ActorMapReacquireFire(C1MapPoseCall*,const cod1ActorLease_t*,int*,char*,size_t);
static int ActorMapReacquireMove(C1MapEngagement*,const cod1ActorLease_t*,int*);
static int ActorMapReacquireNodes(C1MapEngagement*,const cod1ActorLease_t*,int*);
static int ActorMapPursuitStep(C1MapEngagement*,const cod1ActorLease_t*,int*);
static int ActorMapSearchEnd(C1MapEngagement*,const cod1ActorLease_t*,int*,int*);
static int ActorMapPursue(C1MapEngagement*,const cod1ActorLease_t*,int*);
static void ActorMapSelectSearch(C1MapEngagement*c,int next){
 cod1ActorRecord_t*a=c->actor;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 /* A type-13 route keeps the search heading on the acquisition
  * frame. Only a direct sidestep selects mode 3 here. */
 a->defaults.allocation.cell0120=next==211&&m->timer28!=205?3:4;
 if(next!=m->timer28)ActorMapCombatTimer(m,c->now,next);
 a->mapPath.goal=a->goal.assignment;
 a->mapPath.frame=c->operation->frame.request.generation;
 a->mapPath.source=GSC_MAP_REACQUIRE;a->mapPath.category=2;a->mapPath.kind=0;
}
static int ActorMapFinishSearch(C1MapEngagement*c,const cod1ActorLease_t*enemy){
 cod1ActorRecord_t*a=c->actor;
 int next,source;
 if(!ActorMapSearchEnd(c,enemy,&next,&source))return 0;
 ActorMapCombatTimer(&a->scriptedController,c->now,next);
 a->mapPath.goal=a->goal.assignment;
 a->mapPath.frame=c->operation->frame.request.generation;
 a->mapPath.source=source;a->mapPath.category=7;a->mapPath.kind=0;
 return 1;
}
/* 59080 -> 58F00. Cover travel uses 53500 with the same fixed
 * separation as pursuit, independent of the script destination. */
static int ActorMapCoverRetry(C1MapEngagement*,const cod1ActorLease_t*,int*);
/* 58F04 tests the route count, not the +778 pointer. 5470C can
 * retire the prefix while 54711 starts an ordinary wait. In that case
 * 58A40 still decides whether to re-enter cover or take the node. */
static int ActorMapCoverWait(const cod1ActorRecord_t*a,int now,const float*origin,const C1AC14Node*n){
 const int pair=ActorMapYieldState(a);
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 if(!pair)return 1;
 if(pair<0||now<0||a->mapPath.singleWait||a->mapPath.timeout<=0||a->mapPath.timeout-now>500)return 0;
 if(C1PFShort(p,0x380)>0){
  if(a->scriptedController.timer28==100)return 1;
  /* ENTER 1 can arrive immediately after a search placed the final
   * point at the claimed node. An expired yield still owns its pair
   * until the next scan. Keep both owners and the path intact here. */
  return a->scriptedController.timer28==101&&a->mapPath.timeout<=now&&
     !a->defaults.cell0774&&a->defaults.allocation.cell0120==1&&
     a->combat.active&&a->turretMount.currentStack[0]==1&&a->goalGraphReceipt&&
     a->combat.receipt==a->goalGraphReceipt&&
     C1PFShort(p,0x380)==1&&C1PFShort(p,0x382)==1&&origin&&n&&
     ActorMapAtCover(origin,n)&&ActorMapCoverPath(a,origin,n)&&
     C1PFFloat(p,0)==n->position[0]&&C1PFFloat(p,4)==n->position[1]&&C1PFFloat(p,8)==n->position[2];
 }
 return !C1PFWord(p,0x380)&&!a->pathGraphReceipt&&!a->defaults.cell0774;
}
/* A stop can report arrival while a different actor is still yielding.
 * The 215 decision falls through to the ordinary path retirement. Keep
 * the existing half-second delay and its two owners for the next scan. */
static int ActorMapApproachWait(const cod1ActorRecord_t*a,int now){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int pair=ActorMapYieldState(a);
 if(pair<0)return 0;
 if(!pair||!a->rawGoalCell078f)return 1;
 if(!a->alive||a->turretMount.currentStack[0]!=2||m->timer28!=215||
    now!=level.time||now<0||a->mapPath.timeout<now||a->defaults.allocation.cell0120!=4)return 0;
 /* Arrival may have been posted by the last STOP tick of an inherited
  * yield. At the deadline only that selection can still retire the path.
  * Leave the peer pair and timeout unchanged for the following scan. */
 if(a->mapPath.timeout==now)return now>0&&pair==2&&a->rawGoalCell078f==1&&
     !a->pathPlanning&&!a->turretMount.currentTop&&a->critical.stack[0]==2&&
     !a->critical.top&&!a->critical.command_count&&!a->mapPath.contact.serial&&
     a->defaults.allocation.cell025c==7&&m->actorSerial==a->serial&&
     m->selectionSerial&&m->lastSelectionFrame==a->mapPath.frame&&
     m->currentSource==1&&a->mapPath.source==1&&ActorMapRetainedStop(a);
 if(ActorMapRetainedStop(a))return 1;
 /* A blocked bend can retire the path and select STOP, or WALK
  * while a contact is held. After arrival and any contact release,
  * the selected frame and direct yield still own the 215 decision. */
 return pair==1&&a->rawGoalCell078f==1&&!a->pathPlanning&&a->combat.active&&
     a->combat.receipt==a->goalGraphReceipt&&!a->turretMount.currentTop&&
     a->critical.stack[0]==2&&!a->critical.top&&!a->critical.command_count&&
     !a->mapPath.singleWait&&!a->mapPath.contact.serial&&a->mapPath.timeout-now<=500&&
     !a->defaults.cell0774&&a->defaults.allocation.cell025c==7&&
     m->actorSerial==a->serial&&m->selectionSerial&&m->lastSelectionFrame==a->mapPath.frame&&
     m->currentSource==a->mapPath.source&&(m->currentSource==1||m->currentSource==3)&&
     a->mapPath.goal==a->goal.assignment&&ActorMapStopShape(a)&&
     C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a)==(int)a->avoidance77c.owner.slot;
}
/* The goal can be reached during STOP while state 8 still owns the
 * animation. If a yield expires before POP, 215 must retire the route
 * on RESUME without extending the wait. The immediate obstacle is
 * the peer for a direct wait and the driver for an inherited wait.
 * Preserve both allocations across the POP callback.
 * A contact may have selected WALK under STOP before separating.
 * Bind the actual queued transition and gait across the same visit. */
static int ActorMapApproachPop(C1MapPathOperation*op,const cod1ActorRecord_t*a,int now,int resumed){
 const uint64_t frame=op->frame.request.generation;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 int pair;
 if(!a->alive||!a->combat.active||a->turretMount.currentStack[0]!=2||
    a->critical.stack[0]!=2||a->critical.top||a->rawGoalCell078f!=1||
    now!=level.time||now<0||a->mapPath.timeout<=0||a->mapPath.timeout>now||
    a->mapPath.singleWait||m->timer28!=215||m->currentSource!=a->mapPath.source||
    (m->currentSource!=1&&(m->currentSource!=3||a->mapPath.contact.serial))||
    a->mapPath.kind||a->mapPath.category!=7||a->defaults.allocation.cell025c!=7||
    a->defaults.allocation.cell0120!=4||!frame||!m->selectionSerial||
    m->lastSelectionFrame!=frame-1||a->mapPath.frame!=m->lastSelectionFrame||
    a->mapPath.goal!=a->goal.assignment||a->pathGraphReceipt!=a->goalGraphReceipt||
    a->combat.receipt!=a->goalGraphReceipt)return 0;
 pair=ActorMapYieldState(a);
 if((pair!=1&&pair!=2)||C1PFShort(p,0x38a)!=(int)(pair==1?
    a->avoidance77c.owner.slot:a->avoidance778.owner.slot))return 0;
 if(resumed)return !a->turretMount.currentTop&&!a->critical.command_count&&
    op->approachPop.source==m->currentSource&&op->approachPop.selection==m->selectionSerial&&
    op->approachPop.goal==a->goal.assignment&&
    op->approachPop.graph==a->pathGraphReceipt&&op->approachPop.until==a->mapPath.timeout&&
    op->approachPop.counts==C1PFWord(p,0x380)&&op->approachPop.peer.serial==a->avoidance77c.serial&&
    ActorRefEqual(&op->approachPop.peer.owner,&a->avoidance77c.owner)&&
    op->approachPop.driver.serial==a->avoidance778.serial&&
    ActorRefEqual(&op->approachPop.driver.owner,&a->avoidance778.owner);
 if(op->approachPop.selection||a->critical.command_count!=1||a->critical.commands[0].operation!=3||
    a->critical.commands[0].state||!ActorMapCriticalStopOwner(a)||!ActorMapRetainedStop(a))return 0;
 op->approachPop.source=m->currentSource;
 op->approachPop.selection=m->selectionSerial;op->approachPop.goal=a->goal.assignment;
 op->approachPop.graph=a->pathGraphReceipt;op->approachPop.until=a->mapPath.timeout;
 op->approachPop.counts=C1PFWord(p,0x380);op->approachPop.peer=a->avoidance77c;
 op->approachPop.driver=a->avoidance778;
 return 1;
}
static int ActorMapCoverThink(C1MapEngagement*c){
 cod1ActorRecord_t*a=c->actor;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1ActorLease_t*l=c->owner;
 const float*origin=g_entities[l->entity.slot].r.currentOrigin;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 C1AC14Node n={0};
 cod1ActorLease_t target;
 int stage=1;
 if(!a->turretMount.blocker1164Known||a->turretMount.blocker1164||
    !ActorMapOrdinaryStack(a)||!ActorRefEqual(&a->combat.enemy,&c->member->enemy)||
    !SentientLeaseForEntity(&c->member->enemy,&target)||target.sentientIndex==l->sentientIndex||
    !ActorClaimRead(l,c->now,&n)||!C1AC14Valid(&n)||!C1AC14Position(origin)||
    !ActorMapCoverWait(a,c->now,origin,&n)||
    (m->timer28!=100&&m->timer28!=101))goto fail;
 stage=2;
 if(m->timer28==101||!C1PFShort(p,0x380)){
  const int arrived=m->timer28==100;
  if(arrived&&!ActorMapAtCover(origin,&n))return C1_COVER_REENTER;
  stage=5;
  {
   int answer=0,ok;
   const float*enemy=g_entities[target.entity.slot].r.currentOrigin;
   const uint64_t frame=c->operation->frame.request.generation;
   int result=ActorMapCoverHold(c,&n,enemy,arrived,frame);
   if(!result)goto fail;
   if(result==C1_COVER_REENTER){
    if(g_debugMove.integer)
     G_Printf("[cover reenter] owner=%u tick=%d node=%u arrived=%d outside goal radius=%.2f\n",
       l->entity.slot,c->now,n.index,arrived,c->member->defaults.goalradius);
    return result;
   }
   if(result==C1_COVER_SEARCH){
    /* 58D0D. The last cover angle has expired. Use the same candidate
     * pass as cantAttackFromCover, without borrowing a script command. */
    stage=6;
    if(c->operation->coverRefresh||c->operation->cover||c->operation->interrupt)goto fail;
    c->operation->coverRefresh=1;
    ok=ActorMapCoverRetry(c,&target,&answer);
    c->operation->coverRefresh=0;
    if(!ok)goto fail;
    if(!answer){
     if(!ActorMapCoverExitQueued(a))goto fail;
     return C1_COVER_EXPOSED;
    }
    if(!ActorClaimRead(l,c->now,&n)||!C1AC14Valid(&n))goto fail;
    if(C1PFShort(p,0x380)>0){
     if(m->timer28!=100)goto fail;
     goto travel;
    }
    result=ActorMapCoverHold(c,&n,enemy,m->timer28==100,frame);
    if(result==C1_COVER_REENTER)return result;
    if(result!=1)goto fail;
   }
  }
  if(g_debugMove.integer>1)
   G_Printf("[cover hold] owner=%u tick=%d node=%u arrived=%d root=%d source=%d mode=%d\n",
    l->entity.slot,c->now,n.index,arrived,a->combat.coverRoot,a->mapPath.source,a->mapPath.category);
  return 1;
 }
travel:
 if(!ActorMapCoverPath(a,origin,&n))goto fail;
 stage=3;
 if(c->now-m->base_entered_ms>=2500&&!ActorMapAtCover(origin,&n)){
  int root;
  /* 58FA6. Only a successful recheck renews +30 and goes on to
   * classify the resulting path in the current tick. */
  if(!ActorMapCoverTest(c,&target,&n,&root))goto fail;
  if(g_debugMove.integer>1)
   G_Printf("[cover recheck] owner=%u tick=%d node=%u root=%d count=%d\n",
    l->entity.slot,c->now,n.index,root,C1PFShort(p,0x380));
  if(!root)return C1_COVER_REENTER;
  a->combat.coverRoot=root;
  m->base_entered_ms=c->now;
 }
 stage=4;
 a->defaults.allocation.cell0120=4;
 if(!ActorMapChoosePath(c->operation,l,a,c->now,c->operation->frame.request.generation))goto fail;
 if(g_debugMove.integer>1)
  G_Printf("[cover travel] owner=%u tick=%d node=%u action=%d path=%d source=%d\n",
   l->entity.slot,c->now,n.index,m->timer28,C1PFShort(p,0x380),a->mapPath.source);
 return 1;
fail:
 G_Printf("[cover held] owner=%u tick=%d stage=%d node=%u action=%d path=%d at=%.2f %.2f %.2f goal=%.2f %.2f %.2f\n",
  l->entity.slot,c->now,stage,n.index,m->timer28,C1PFShort(p,0x380),
  origin[0],origin[1],origin[2],n.position[0],n.position[1],n.position[2]);
 return 0;
}
enum { C1_COMBAT_RESUME_GOAL=2 };
static int ActorMapCombatStep(GscSession*s,uint64_t id,C1MapPathOperation*operation,char*error,size_t cap){
 const cod1ActorLease_t*l=&operation->frame.clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 const int now=operation->frame.request.now;
 C1MapEngagement c={l,a,t,now,operation,s,id};
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1ActorLease_t enemy;
 unsigned char*path=(unsigned char*)a->defaults.pathWords;
 const float*pos=g_entities[l->entity.slot].r.currentOrigin;
 float visible;
 int stage=1,order=0,headingChecked=0;
 if(!ActorMapPathPlanning(operation)||!t->enemyKnown||!t->enemy.epoch||
    !ActorMapCombatOrder(a,t)||a->turretMount.currentTop||a->critical.top||
    a->critical.command_count||(a->mapPath.contact.serial&&!ActorMapContactHeld(l,a))||
    (a->mapPath.timeout>now&&!ActorMapCombatWait(a,now))||
    m->revision==UINT64_MAX||!a->goalGraphReceipt||(!a->goal.assigned&&!ActorMapRouteGoal(l,a)))goto fail;
 if(!a->combat.active){
  cod1ActorActualState_t actual;
  cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
  cod1ActorStateCallbacks_t callbacks={&c,ActorMapEnterCombat};
  ActorControllerActualRead(a,&actual);
  stage=2;
  if(actual.stack[0]!=4||queue.stack[0]!=4||!Cod1ActorCriticalAppend(&queue,1,2))goto fail;
  queue.stack[0]=2;
  if(!Cod1ActorStateConsume(&actual,&queue,now,&callbacks)||actual.top||
     actual.stack[0]!=(c.choice.kind?1:2)||!a->combat.active||
     queue.top||queue.command_count||queue.stack[0]!=actual.stack[0])goto fail;
  ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
  ++m->revision;
  stage=3;
  if(g_debugMove.integer>1)
   G_Printf("[combat enter] owner=%u tick=%d team=%u target=%u follow=%u cover=%u state=%d action=%d path=%d\n",
     l->entity.slot,now,t->defaults.team,a->combat.enemy.slot,t->rawGoal.node004c,
     t->rawGoal.node0040,actual.stack[0],m->timer28,C1PFShort(path,0x380));
  /* The second dispatch performs perception again in the same tick. */
  if(!ActorMapPathObserve(operation,error,cap))goto fail;
 }
coverVisit:
 if(a->turretMount.currentStack[0]==1){
  int result=ActorMapCoverThink(&c);
  if(result!=C1_COVER_REENTER&&result!=C1_COVER_EXPOSED)return result;
  stage=16;
  if(!ActorMapChangeCover(&c,result==C1_COVER_REENTER?1:2))goto fail;
  if(!a->combat.active)return C1_COMBAT_RESUME_GOAL;
  if(!ActorMapPathObserve(operation,error,cap))goto fail;
  /* A fresh node has either a route or an arrival. Losing all
   * candidates selected state 2 and its own action during ENTER. */
  if(a->turretMount.currentStack[0]==1)return ActorMapCoverThink(&c)==1;
 }
 stage=4;
 if(!ActorRefEqual(&a->combat.enemy,&t->enemy)||a->combat.receipt!=a->goalGraphReceipt||
    !ActorMapOrdinaryStack(a)||(m->timer28!=200&&(m->timer28<202||m->timer28>211)&&
       m->timer28!=214&&m->timer28!=215)||
    !ActorMapCombatTarget(&c,2000,&enemy,&visible))goto fail;
 /* The route deadline precedes dispatch even after a team-one target
  * disappears. Action 200 still runs 59F50 and can select 202. */
 if(g_debugMove.integer>1&&visible<=0&&m->timer28!=215)
  G_Printf("[combat hidden] owner=%u tick=%d action=%d reached=%d next=%d stamp=%u path=%d\n",
    l->entity.slot,now,m->timer28,a->rawGoalCell078f,a->combat.nextPath,
    a->observations.row[enemy.sentientIndex].word[2],C1PFShort(path,0x380));
 /* 5A42F can request a new path when none remains and the goal is out
  * of range. That request must be serviced before dispatching 59F50. */
 stage=5;
 if(!ActorMapSearchClaim(&c)||!ActorMapCombatOrder(a,t))goto fail;
 {
  int due=ActorMapCombatNextPath(&c,C1PFShort(path,0x380));
  if(due<0)goto fail;
  if(due&&!a->rawGoalCell078f){
   if(!ActorMapCombatGoalPath(&c,&enemy))goto fail;
   if(C1PFShort(path,0x380)>0){
    if(!ActorMapCombatTravelSight(&c,&enemy))goto fail;
    headingChecked=1;
    ActorMapCombatTimer(m,now,214);
   }
  }
 }
 /* 5A670 -> 5A130. Only fresh sight and a clear shot can return a
  * sidestep request to the ordinary exposed combat decision. */
 if(m->timer28==210){
  stage=13;
  if(C1PFShort(path,0x380)||!ActorMapLeaveSearchPoint(&c)||!ActorMapFinishSearch(&c,&enemy))goto fail;
  return 1;
 }
 if(m->timer28>=202&&m->timer28<=211){
  int fire=0;
  stage=8;
  /* The 2000 ms decision above can reuse an observation that has
   * already expired for this action. 6A680 then requests sight of
   * the same selected target with the shorter latency. */
  if(!ActorMapCombatTarget(&c,a->defaults.allocation.defaultsightlatency,&enemy,&visible)||
     (enemy.kind==COD1_ACTOR_LEASE_ACTOR&&!ActorMapRefreshEnemyHead(&operation->frame,&enemy))||
     (visible>0&&!ActorMapReacquireFire(&operation->frame,&enemy,&fire,error,cap)))goto fail;
  if(g_debugMove.integer>1)G_Printf("[combat reacquire] owner=%u tick=%d sight=%.6f fire=%d path=%d\n",
    l->entity.slot,now,visible,fire,C1PFShort(path,0x380));
  /* 5AE40 keeps the reservation through 53500. Both the return
   * to fire and 5AD00 release it before the stationary scan. */
  if(m->timer28==211&&(fire||!C1PFShort(path,0x380))&&!ActorMapLeaveSearchPoint(&c))goto fail;
  if(!fire){
   if(m->timer28==211){
    /* 5AEFE chooses the movement source only on the following think. */
    stage=10;
    if(!C1PFShort(path,0x380)){
     stage=13;
     if(!ActorMapFinishSearch(&c,&enemy))goto fail;
     return 1;
    }
    if(C1PFShort(path,0x380)<0||
       !ActorMapChoosePath(operation,l,a,now,operation->frame.request.generation))goto fail;
    return 1;
   }else{
    int next=0;
    stage=9;
    if(m->timer28==207||m->timer28==209){
     stage=14;
     if(!ActorMapPursuitStep(&c,&enemy,&next))goto fail;
     if(next==211){
      if(ActorMapYieldState(a)<0)goto fail;
      /* 5AC50 uses the same fixed interval as ordinary 211 travel. */
      ActorMapCombatTimer(m,now,211);
      a->defaults.allocation.cell0120=4;
      if(!ActorMapChoosePath(operation,l,a,now,operation->frame.request.generation))goto fail;
      return 1;
     }
    }else if(m->timer28==206||m->timer28==208){
     stage=12;
     if(!ActorMapPursue(&c,&enemy,&next))goto fail;
    }else if(m->timer28==205){
     stage=11;
     if(!ActorMapReacquireNodes(&c,&enemy,&next))goto fail;
    }else if(!ActorMapReacquireMove(&c,&enemy,&next))goto fail;
    ActorMapSelectSearch(&c,next);
    return 1;
   }
  }
  if(m->timer28==205)a->nativeThreatCount7c8=0;
  ActorMapCombatTimer(m,now,200);
 }
 if(m->timer28==214||m->timer28==215){
  stage=7;
  if(operation->approachPop.selection){
   if(!ActorMapApproachPop(operation,a,now,1))goto fail;
  }else{
   if(!ActorMapApproachWait(a,now))goto fail;
  }
  if(m->timer28==215&&!a->rawGoalCell078f&&!C1PFShort(path,0x380)&&
     !ActorMapCombatGoalPath(&c,&enemy))goto fail;
  if(!a->rawGoalCell078f&&C1PFShort(path,0x380)>0){
   if((!headingChecked&&!ActorMapCombatTravelSight(&c,&enemy))||
      !ActorMapChoosePath(operation,l,a,now,operation->frame.request.generation))goto fail;
   if(m->timer28==214)ActorMapCombatTimer(m,now,215);
   return 1;
  }
  if(m->timer28!=215)goto fail;
  ActorMapCombatTimer(m,now,200);
 }
 stage=6;
 /* 59F50 retires the approach even when 59EA0 requests SET 1.
  * ENTER1 must see the cleared path and a freshly timed 202. */
 if(visible<=0){
  order=ActorMapCoverOrder(&c,&enemy);
  if(order<0)goto fail;
  ActorMapCombatTimer(m,now,202);
 }
 if(!C1PFRetire(path,path,pos))goto fail;
 C1PFSetWord(path,0x380,0);
 a->pathGraphReceipt=0;a->defaults.cell0774=0;a->defaults.allocation.cell0120=3;
 if(order){
  stage=17;
  if(!ActorMapChangeCover(&c,1))goto fail;
  if(!a->combat.active)return C1_COMBAT_RESUME_GOAL;
  if(!ActorMapPathObserve(operation,error,cap))goto fail;
  goto coverVisit;
 }
 /* Publish only the source actually selected for MAIN. SET 1 and
  * its next perception pass still belong to the previous selection. */
 a->mapPath.goal=a->goal.assignment;
 a->mapPath.frame=operation->frame.request.generation;
 a->mapPath.source=GSC_MAP_COMBAT;a->mapPath.category=4;a->mapPath.kind=0;
 if(visible>0&&!ActorMapCoverAttempt(&c,&enemy,0))goto fail;
 if(c.choice.kind){
  stage=15;
  if(!ActorMapTakeCover(&c,1)||!ActorMapConsumeCover(l,now))goto fail;
  goto coverVisit;
 }
 if(g_debugMove.integer>1&&m->currentSource!=GSC_MAP_COMBAT)
  G_Printf("[combat] owner=%u tick=%d enemy=%u state=2 action=%d since=%d next=%d deadline=%d remaining=%u\n",
   l->entity.slot,now,enemy.entity.slot,m->timer28,m->base_entered_ms,m->timer2c,m->timer34,a->nativeThreatCount7c8);
 return 1;
fail:
 G_Printf("[combat] held owner=%u tick=%d stage=%d state=%d action=%d remaining=%u\n",
   l->entity.slot,now,stage,a->turretMount.currentStack[0],m->timer28,a->nativeThreatCount7c8);
 return 0;
}

/* GAME 58E10 is shared by the animation command and the state 1
 * controller. Both refresh the candidate list and may try every node
 * in one visit. Only the command owns a GSC method borrow. */
static int ActorMapCoverRetry(C1MapEngagement*input,const cod1ActorLease_t*target,int*answer){
 C1MapEngagement c=*input;
 const cod1ActorLease_t*l=c.owner;
 cod1ActorRecord_t*a=c.actor;
 const cod1SentientRecord_t*t=c.member;
 C1AC14Node held={0};
 C1MapPathOperation*op=c.operation;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const unsigned hit=a->defaults.lifeWords[(0x35c-0x26c)/4];
 int ok=0,stage=1,tried=0,arc;
 if(!op||!a->combat.active||!ActorMapOrdinaryStack(a)||!ActorMapRouteGoal(l,a)||
    a->pathPlanning||cod1NormalRecords[l->actorIndex]||!ActorLeaseValid(target)||
    !ActorRefEqual(&t->enemy,&target->entity)||!ActorRefEqual(&a->combat.enemy,&t->enemy)||
    c.now<0||c.now>INT_MAX-550||!ActorClaimRead(l,c.now,&held)||!C1AC14Valid(&held))goto done;
 memset(&c.choice,0,sizeof(c.choice));c.coverRoot=0;
 stage=2;
 if(!ActorMapPathOwner(op)||!ActorMapCoverSearch(&c,held.index+1))goto done;
 while(a->nativeThreatCount7c8){
  unsigned previous=a->nativeThreatCount7c8;
  stage=3;
  if(C1PFShort(p,0x380)<=0){
   if(!ActorContactCurrent(hit,&a->contacts.hit))goto done;
   if((hit<ENTITYNUM_WORLD&&cod1SentientByEntity[hit])||c.now<a->mapPath.timeout){
    a->nativeThreatCount7c8=0;break;
   }
  }
  ++tried;
  stage=4;
  if(!ActorMapCoverAttempt(&c,target,0)||!ActorMapPathOwner(op)||!ActorLeaseValid(target)||
     !ActorRefEqual(&target->entity,&t->enemy)||!ActorMapRouteGoal(l,a))goto done;
  if(c.choice.kind){
   stage=5;
   if(!ActorMapTakeCover(&c,0))goto done;
   break;
  }
  if(a->nativeThreatCount7c8>=previous)goto done;
 }
 stage=6;
 if(!t->rawGoal.node0040)goto done;
 if(t->rawGoal.node0040!=held.index+1){
  int pass=0;
  if(!c.choice.kind||t->rawGoal.node0040!=c.choice.index+1||
     !ActorMapNodeRoute(&c,target,&c.choice,&pass))goto done;
  if(pass)ActorMapCombatTimer(&a->scriptedController,c.now,100);
  *answer=1;
 }else{
  stage=7;
  arc=C1AC14Arc(&held,g_entities[target->entity.slot].r.currentOrigin);
  if(arc<0)goto done;
  if(!arc){
   cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
   if(a->turretMount.currentTop||queue.top||queue.command_count||queue.stack[0]!=1||
      !Cod1ActorCriticalAppend(&queue,1,2))goto done;
   queue.stack[0]=2;ActorStateQueueCommit(a,&queue);
  }
  a->combat.coverRoot=arc;
  *answer=arc!=0;
 }
 stage=8;ok=ActorMapPathOwner(op)&&ActorLeaseValid(target);
done:
 if(!ok||g_debugMove.integer>1)
  G_Printf("[cover failure] owner=%u tick=%d stage=%d old=%u slot=%u tried=%d action=%d current=%d planned=%d root=%d ok=%d answer=%d\n",
   l->entity.slot,c.now,stage,held.index,t->rawGoal.node0040,tried,a->scriptedController.timer28,
   a->turretMount.currentTop,a->critical.top,a->combat.coverRoot,ok,*answer);
 return ok;
}
static int ActorMapCoverFailure(GscSession*s,uint64_t id,const GscActorMethodRequest*q,
 void*context,const cod1ActorLease_t*l,const cod1ActorLease_t*target,int*answer){
 C1MapPathOperation*op=calloc(1,sizeof(*op));
 C1MapEngagement c={l,cod1Actors+l->actorIndex,cod1Sentients+l->sentientIndex,q->now_ms,op,s,id};
 int ok;
 if(!op)return 0;
 op->frame.clock.owner.lease=*l;
 op->cover=q;op->coverContext=context;op->coverSession=s;op->coverId=id;
 ok=ActorMapCoverRetry(&c,target,answer);
 free(op);return ok;
}
