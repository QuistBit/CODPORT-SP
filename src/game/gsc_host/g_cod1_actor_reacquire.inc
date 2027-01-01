/* GAME 5A670. The graph operation, visibility cache and movement
 * traces must belong to this same ordinary visit and target lease. */
#include "../bg_cod1_actor_reacquire.h"
#include "../g_cod1_mesh_contact.h"
typedef struct {
 C1MapEngagement*c;
 cod1ActorLease_t target;
 C1ActorEyeCache head;
 cod1DirectFogVisibility_t fog;
 C1RAView view;
 unsigned queries,tries;
} C1MapSide;
/* 5A670 and 5A520 can run before the preceding order's route has
 * finished. A sight or reach probe does not consume that route. Only
 * the ordinary route provider may retain, replace or retire it. */
static int ActorMapSearchPath(const C1MapEngagement*c){
 const cod1ActorRecord_t*a=c->actor;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 if(!C1PFShort(p,0x380))return 1;
 return a->pathGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&
   C1PFData(p,g_entities[c->owner->entity.slot].r.currentOrigin);
}
static int ActorMapSideCurrent(const C1MapSide*v){
 C1MapEngagement*c=v->c;
 const cod1ActorLease_t*l=c->owner;
 const C1RAView*f=&v->view;
 float point[3];
 return ActorMapPathPlanning(c->operation)&&ActorLeaseValid(l)&&
   ActorRefEqual(&v->target.entity,&c->member->enemy)&&
   ActorMapReacquireEye(&v->target,point)&&!memcmp(point,f->target,12)&&
   !memcmp(cod1ActorEyes+l->actorIndex,&v->head,sizeof(v->head))&&
   !memcmp(g_entities[l->entity.slot].r.currentOrigin,f->origin,12)&&
   !memcmp(g_entities[v->target.entity.slot].r.currentOrigin,f->enemy,12)&&
   !memcmp(c->member->rawGoal.position,f->goal,12)&&
   c->member->defaults.goalradiusSquared==f->radiusSquared;
}
/* Unlike 6A420 this is an independent sight line from a hypothetical
 * eye. It uses no previous hit and never updates the perception row. */
static int ActorMapSearchTrace(void*ctx,const float*eye,const float*end,int previous,int*result){
 C1MapSide*v=ctx;
 C1MapEngagement*c=v->c;
 cod1SpatialTraceQuery_t q={0},sent;
 int value=INT_MIN;
 if(!ActorMapSideCurrent(v))return 0;
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 memcpy(q.start,eye,12);memcpy(q.end,end,12);
 q.passEntity[0]=(int)c->owner->entity.slot;q.passEntity[1]=(int)v->target.entity.slot;
 q.contentsMask=UINT32_C(0x0280d003);
 sent=q;
 c->operation->actor.nativeVisibilityQueriesF0=++c->actor->nativeVisibilityQueriesF0;
 ++v->queries;
 if(trap_Cod1SpatialPointSight(&sent,previous,&value)!=COD1_SPATIAL_OK||value< -1||
    memcmp(&sent,&q,sizeof(q))||!ActorMapSideCurrent(v))return 0;
 *result=value;return 1;
}
static int ActorMapSideSight(void*ctx,const float*eye,const float*end,int*visible){
 int value;
 if(!ActorMapSearchTrace(ctx,eye,end,0,&value))return 0;
 *visible=value==0;return 1;
}
static int ActorMapReachTrace(void*ctx,int(*current)(void*),int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 cod1SpatialTraceQuery_t q={0},sent;
 trace_t tr={0};
 C1MayMoveHit before,after;
 int hit;
 if(capsule!=1||!current(ctx))return 0;
 /* 61B30 uses the native 11-bit sentinel. Translate it to both
  * ENGINE pass slots only when submitting the capsule. */
 ActorRouteQuery(&q,a,b,mins,maxs);q.contentsMask=mask;
 if(pass!=2047)q.passEntity[0]=pass;
 sent=q;
 if(trap_Cod1SpatialCapsuleTrace(&sent,&tr)!=COD1_SPATIAL_OK||memcmp(&sent,&q,sizeof(q)))return 0;
 hit=(tr.allsolid||tr.fraction<1)&&tr.entityNum<ENTITYNUM_WORLD;
 if(hit&&!ActorMayMoveHit(tr.entityNum,pass,&before))return 0;
 if(!current(ctx)||
    (hit&&(!ActorMayMoveHit(tr.entityNum,pass,&after)||memcmp(&before,&after,sizeof(before)))))return 0;
 memset(out,0,sizeof(*out));
 out->world=tr.entityNum==ENTITYNUM_WORLD;
 out->inlineMesh=hit&&G_Cod1InlineMeshContact(&tr,mask);
 out->fraction=tr.fraction;out->startsolid=tr.startsolid;out->allsolid=tr.allsolid;
 memcpy(out->end,tr.endpos,12);memcpy(out->normal,tr.plane.normal,12);
 if(hit){out->sentient=before.sentient;out->sentientPass=before.pass;}
 return 1;
}
static int ActorMapSideValid(void*ctx){return ActorMapSideCurrent(ctx);}
static int ActorMapSideTrace(void*ctx,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 return pass==2047&&ActorMapReachTrace(ctx,ActorMapSideValid,capsule,a,b,mins,maxs,pass,mask,out);
}
static int ActorMapDetourValid(void*ctx){return ActorMapDetourCurrent(ctx);}
static int ActorMapDetourTrace(void*ctx,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 C1MapDetour*v=ctx;
 if(pass!=2047&&pass!=(int)v->operation->frame.clock.owner.lease.entity.slot)return 0;
 return ActorMapReachTrace(ctx,ActorMapDetourValid,capsule,a,b,mins,maxs,pass,mask,out);
}
/* 52E37 uses the previous movement plane. A late disconnect or an
 * expired Sentient retry needs a new 61B30 query before applying the
 * root delta. The target of that query comes from +6FE, not +35C. */
typedef struct {
 C1MapMovement*move;
 C1MapWallHits owners;
 cod1ActorPathView_t peer;
 entityShared_t bounds;
 unsigned serverFlags;
 int retry;
} C1MapStepCheck;
static int ActorMapStepCurrent(void*ctx){
 const C1MapStepCheck*w=ctx;
 const C1MapMovement*c=w->move;
 const cod1ActorLease_t*l=&w->peer.lease;
 cod1ActorPathView_t other;
 if(!ActorMapMovementCurrent(w->move)||!ActorMapWallCurrent(c,&w->owners)||
    cod1Actors[c->owner->clock.owner.lease.actorIndex].defaults.cell0774!=w->retry)return 0;
 if(!l->serial)return 1;
 return G_Cod1ActorPathRead(&l->entity,&other)&&ActorSameSenseOwner(l,&other.lease)&&
  other.flags==w->peer.flags&&other.contents==w->peer.contents&&other.linked&&
  cod1Actors[l->actorIndex].nativeData.entity.nativeServerFlags==w->serverFlags&&
  !memcmp(&w->bounds,&g_entities[l->entity.slot].r,sizeof(w->bounds));
}
static int ActorMapStepTrace(void*ctx,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 return pass==2047&&(mask==0x00820011u||mask==0x02820011u)&&
  ActorMapReachTrace(ctx,ActorMapStepCurrent,capsule,a,b,mins,maxs,pass,mask,out);
}
static int ActorMapStepProbe(void*ctx,const float*a,const float*b,const float*mins,
 const float*maxs,int probe,int*hit){
 C1MapStepCheck*w=ctx;
 return w->peer.lease.serial&&ActorMapBoundProbe(w,ActorMapStepCurrent,&w->peer,
  &w->bounds,w->serverFlags,a,b,mins,maxs,probe,hit);
}
static int ActorMapExtendTravel(void*ctx,const unsigned char*path,const float*position,unsigned char*out){
 C1MapStepCheck*w=ctx;
 C1MapMovement*move=w->move;
 C1MapPoseCall*frame=move->owner;
 const cod1ActorLease_t*l=&frame->clock.owner.lease;
 C1MapReplan c={0};
 cod1ActorRouteGraphInput_t input={0};
 cod1ActorRouteGraphServices_t services={ActorRouteSight,ActorRouteTrace,ActorMapReplanPinned,&c};
 c.move=move;c.team=cod1Sentients[l->sentientIndex].defaults.team;
 memcpy(c.planes,cod1Actors[l->actorIndex].suppressionPlanes,sizeof(c.planes));
 if(path!=move->path||!move->graph||move->graph!=move->pathGraph||
    !ActorEnemyEndpoint(l,&c.nearest)||!ActorMapReplanCurrent(&c))return 0;
 input.graphReceipt=move->graph;input.extendPath=1;
 input.path.nearestNode=-1;memcpy(input.path.words,path,C1PF_BYTES);
 input.request.now=frame->request.now;input.request.team=c.team;
 input.request.allowTraverse=(C1PFWord(path,0x3b8)>>4)&1;
 memcpy(input.request.origin,position,12);memcpy(input.request.goal,path+0x38c,12);
 if(!G_Cod1GscMapReplan(frame->clock.q,frame->borrowed,&input,&services,&c.plan)||
    !ActorMapReplanCurrent(&c)||c.plan.graphReceipt!=move->graph||
    (c.plan.result.action!=C1PN_ACTOR_ROUTE_BUILT&&c.plan.result.action!=C1PN_ACTOR_ROUTE_RETAINED))return 0;
 memcpy(out,c.plan.path.words,C1PF_BYTES);
 return 1;
}
static int ActorMapPrepareTravel(C1MapMovement*c,C1PathStep*out,const float*position,
 const float*root,unsigned previous){
 const unsigned i=c->owner->clock.owner.lease.actorIndex;
 const int stamp=(int32_t)C1PFWord(c->path,0x3bc),tail=C1PFShort(c->path,0x38a);
 C1MapStepCheck w={0};
 C1PathStepTrace t={1,-1,NULL,NULL,&w,ActorMapExtendTravel};
 w.move=c;
 /* WORLD and NONE have neither a Sentient nor a disconnect time.
  * The common stamped path needs no new provider calls. */
 if((previous==2046||previous==2047)&&stamp>0)
  return C1PathStepPrepare(out,c->path,&c->history,position,root,t);
 w.retry=cod1Actors[i].defaults.cell0774;
 if(!ActorMapWallRemember(c,&w.owners,previous)||
    !ActorContactCurrent(previous,&c->fields.contacts.hit))return 0;
 t.skipTrace=C1PWRetry(&w.owners.hit[0].plane,stamp,c->owner->request.now,w.retry);
 if(!t.skipTrace){
  t.query=ActorMapStepTrace;
  if(C1PFShort(c->path,0x384)!=0&&tail!=2047){
   const C1MapWallHit*h=w.owners.hit+1;
   if((unsigned)tail>=ENTITYNUM_WORLD||!ActorMapWallRemember(c,&w.owners,tail)||!h->plane.sentient)return 0;
   t.passedIsActor=h->target.kind==COD1_ACTOR_LEASE_ACTOR;
   if(t.passedIsActor){
    if(!G_Cod1ActorPathRead(&h->owner.ref,&w.peer)||!w.peer.linked||
       !ActorSameSenseOwner(&w.peer.lease,&h->target))return 0;
    w.bounds=g_entities[tail].r;
    w.serverFlags=cod1Actors[h->target.actorIndex].nativeData.entity.nativeServerFlags;
    t.contact=ActorMapStepProbe;
   }
  }
 }
 return ActorMapStepCurrent(&w)&&C1PathStepPrepare(out,c->path,&c->history,position,root,t)&&
  ActorMapStepCurrent(&w);
}
static int ActorMapSideReach(void*ctx,const float*start,const float*end,C1PRResult*out){
 C1MapSide*v=ctx;
 const unsigned mask=v->c->actor->defaults.lifeWords[(0x2d0-0x26c)/4]|4u;
 return C1PRApply(start,end,2047,2047,mask,ActorMapSideTrace,NULL,v,out)&&
   ActorMapSideCurrent(v);
}
static int ActorMapSideRoute(void*ctx,const float*end,int*built){
 C1MapSide*v=ctx;
 C1MapEngagement*c=v->c;
 C1MapPathOperation*operation=c->operation;
 C1PNActorRouteResult result={0};
 cod1ActorRouteRequest_t request={0};
 const unsigned char*p=(const unsigned char*)c->actor->defaults.pathWords;
 if(!ActorMapSideCurrent(v)||!ActorMapSearchPath(c)||!ActorMapRouteGoal(c->owner,c->actor))return 0;
 request.actor=c->owner->entity;request.time=c->now;
 memcpy(request.goal,end,12);
 operation->actor.pathPlanning=1;
 ++v->tries;
 if(!G_Cod1ActorRoutePublish(c->session,c->id,&request,ActorMapPathPlanning,operation,&result)||
    !ActorMapPathOwner(operation)||!ActorMapRouteGoal(c->owner,c->actor))return 0;
 /* The graph's closed publication can update both the route and the
  * nearest-node cache even when a second candidate is still needed. */
 memcpy(&operation->actor,c->actor,sizeof(operation->actor));
 memcpy(&operation->sentient,c->member,sizeof(operation->sentient));
 if(!ActorMapSideCurrent(v)||!ActorMapSearchPath(c))return 0;
 *built=C1PFShort(p,0x380)>0;
 return !*built||c->actor->pathGraphReceipt==c->actor->goalGraphReceipt;
}
static int ActorMapSideHead(C1MapSide*v){
 C1MapEngagement*c=v->c;
 C1MapPoseCall*p=&c->operation->frame;
 const cod1ActorLease_t*l=c->owner;
 C1ActorEyeCache*cache=cod1ActorEyes+l->actorIndex;
 if(!cache->valid||!cache->direction||cache->tick!=c->now||memcmp(&cache->lease,l,sizeof(*l))){
  C1ALCall call;
  C1ActorEyeCache next={0};
  float matrix[16];
  int ok;
  GscEntityRef ref=l->entity;
  if(!ActorLookBeginScope(&call,&ref,c->now,&l->entity,sizeof(ref),&ref,ActorMapLookFrameCurrent,p,NULL,5))return 0;
  char headTag[]="BIP01 HEAD";
  ok=call.eye.tick==c->now&&!call.eye.partial&&ActorLookTagMatrix(&call,headTag,matrix)&&
     ActorEyeMatrixOrigin(matrix,next.origin)&&ActorEyeHeading(matrix,next.forward)&&ActorLookFence(&call);
  cod1ActorLookOperation.busy=0;
  if(!ok||!ActorMapPathPlanning(c->operation))return 0;
  next.lease=*l;next.tick=c->now;next.direction=next.valid=1;*cache=next;
 }
 v->head=*cache;memcpy(v->view.eye,cache->origin,12);
 return 1;
}
static int ActorMapReacquireMove(C1MapEngagement*c,const cod1ActorLease_t*target,int*next){
 C1MapSide v={0};
 C1RAServices services={ActorMapSideSight,ActorMapSideReach,ActorMapSideRoute,&v};
 const cod1ActorLease_t*l=c->owner;
 const int action=c->actor->scriptedController.timer28;
 C1RAView*f=&v.view;
 cod1DirectFogVisibility_t fog={0};
 float dir[2];
 int valid,draw=0,ok=0,stage=1;
 v.c=c;v.target=*target;
 if(!ActorMapPathOwner(c->operation)||c->actor->pathPlanning||
    !ActorMapSearchPath(c)||!ActorMapReacquireEye(target,f->target))goto done;
 memcpy(&c->operation->actor,c->actor,sizeof(c->operation->actor));
 memcpy(&c->operation->sentient,c->member,sizeof(c->operation->sentient));
 memcpy(f->origin,g_entities[l->entity.slot].r.currentOrigin,12);
 memcpy(f->enemy,g_entities[target->entity.slot].r.currentOrigin,12);
 memcpy(f->goal,c->member->rawGoal.position,12);f->radiusSquared=c->member->defaults.goalradiusSquared;
 f->maxSquared=c->actor->defaults.allocation.maxsightdistsqrd;
 valid=C1RADirection(f->origin,f->enemy,dir);
 if(valid<0)goto done;
 if(!valid){*next=action+1;return ActorMapPathPlanning(c->operation);}
 stage=2;
 if(!ActorMapSideHead(&v)||(f->maxSquared&&!G_Cod1DirectFogVisibility(&v.fog))||
    !ActorMapSideCurrent(&v))goto done;
 f->fogSquared=v.fog.squared;
 draw=rand();stage=3;
 if(draw<0||draw>32767||!C1RAPlan(f,dir,action,(unsigned)draw,&services,next))goto done;
 stage=4;
 if((f->maxSquared&&(!G_Cod1DirectFogVisibility(&fog)||memcmp(&fog,&v.fog,sizeof(fog))))||
    !ActorMapSideCurrent(&v))goto done;
 ok=1;
done:
 if(!ok||g_debugMove.integer>1)
  G_Printf("[combat side] owner=%u tick=%d action=%d draw=%d checks=%u routes=%u next=%d stage=%d ok=%d\n",
    l->entity.slot,c->now,action,draw&1,v.queries,v.tries,ok?*next:-1,stage,ok);
 return ok;
}
/* 5A520. Build a type-13 candidate list once on entry. Pop only one
 * on each think, rechecking team availability after the previous frame. */
static int ActorMapReacquireNodes(C1MapEngagement*c,const cod1ActorLease_t*target,int*next){
 cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*t=c->member;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1ActorLease_t*l=c->owner;
 const float*origin=g_entities[l->entity.slot].r.currentOrigin;
 const unsigned team=t->defaults.team;
 C1AC14List list;
 C1MapSide v={0};
 C1RAView*f=&v.view;
 const C1AC14Node*n;
 int available=0,visible=0;
 float eye[3];
 if(!ActorMapPathOwner(c->operation)||a->pathPlanning||!a->goalGraphReceipt||
    !a->alive||!a->combat.active||a->turretMount.currentStack[0]!=2||a->turretMount.currentTop||
    a->combat.receipt!=a->goalGraphReceipt||m->timer28!=205||!ActorMapSearchClaim(c)||
    a->nativeThreatCount7c8>C1AC14_MAX||!ActorMapSearchPath(c))return 0;
 if(m->timer2c){
  if(!G_Cod1ReacquireSearch(a->goalGraphReceipt,team,c->now,l->serial,t->rawGoal.position,
     t->defaults.goalradius,origin,&list))return 0;
  m->timer2c=0;
  memcpy(a->combat.candidates,list.nodes,sizeof(list.nodes));
  a->nativeThreatCount7c8=list.count;
  if(g_debugMove.integer>1)
   G_Printf("[combat nodes] owner=%u tick=%d count=%u radius=%.2f\n",
    l->entity.slot,c->now,list.count,t->defaults.goalradius);
 }
 if(!a->nativeThreatCount7c8){*next=206;return 1;}
 n=a->combat.candidates+a->nativeThreatCount7c8-1;
 if(!C1AC14ReacquireNode(n)||
    !G_Cod1CoverAvailable(a->goalGraphReceipt,team,c->now,l->serial,n,&available))return 0;
 if(available){
  v.c=c;v.target=*target;
  if(!ActorMapReacquireEye(target,f->target))return 0;
  v.head=cod1ActorEyes[l->actorIndex];
  memcpy(f->origin,origin,12);
  memcpy(f->enemy,g_entities[target->entity.slot].r.currentOrigin,12);
  memcpy(f->goal,t->rawGoal.position,12);f->radiusSquared=t->defaults.goalradiusSquared;
  memcpy(&c->operation->actor,a,sizeof(*a));
  memcpy(&c->operation->sentient,t,sizeof(*t));
  memcpy(eye,n->position,12);eye[2]+=64;
  if(!ActorMapSideSight(&v,eye,f->target,&visible))return 0;
 }
 if(g_debugMove.integer>1)
  G_Printf("[combat node] owner=%u tick=%d node=%u available=%d visible=%d\n",
    l->entity.slot,c->now,n->index,available,visible);
 if(visible){
  /* 5A520 claims only after 52270 accepts the physical destination.
   * The route can already be empty at the selected point. Keep the
   * ownership until the next movement decision in either case. */
  int built;
  if(!ActorMapNodeRoute(c,target,n,&built))return 0;
  if(built){
   if(!ActorMapPathOwner(c->operation)||a->pathPlanning||!ActorMapSearchPath(c)||
      !ActorMapRouteGoal(l,a)||!ActorLeaseValid(target)||!ActorRefEqual(&target->entity,&t->enemy)||
      !ActorClaimChange(l,c->now,n))return 0;
   a->nativeThreatCount7c8=0;
   *next=211;
   return 1;
  }
 }
 --a->nativeThreatCount7c8;
 *next=205;
 return 1;
}

#include "../bg_cod1_path_goal.h"
/* 5AA50 and 5AB20. Keep the script goal. Pursue the live enemy through the two
 * Sentient nearest-node caches, then constrain the route to that goal. */
static int ActorMapPursue(C1MapEngagement*c,const cod1ActorLease_t*target,int*next){
 cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*t=c->member;
 const cod1ActorLease_t*l=c->owner;
 C1MapPathOperation*operation=c->operation;
 C1PNActorRouteResult result={0};
 cod1ActorRouteRequest_t request={0};
 unsigned char*p=(unsigned char*)a->defaults.pathWords;
 const float*origin=g_entities[l->entity.slot].r.currentOrigin;
 int outside,keep=1;
 C1PSRegion region={0};
 const int bounded=a->scriptedController.timer28==208;
 if(!ActorMapPathOwner(operation)||a->pathPlanning||!ActorLeaseValid(target)||
    !ActorMapRouteGoal(l,a)||!ActorRefEqual(&target->entity,&t->enemy)||
    !C1AC14Position(origin)||!C1AC14Position(t->rawGoal.position)||
    !isfinite(t->defaults.goalradiusSquared)||t->defaults.goalradiusSquared<0)return 0;
 request.actor=l->entity;request.time=c->now;request.allowTraverse=1;
 memcpy(request.goal,g_entities[target->entity.slot].r.currentOrigin,12);
 if(!C1AC14Position(request.goal))return 0;
 if(bounded){
  const float maxSquared=a->defaults.allocation.maxsightdistsqrd;
  float x=(float)((double)request.goal[0]-origin[0]),y=(float)((double)request.goal[1]-origin[1]);
  float z=(float)((double)request.goal[2]-origin[2]);
  float half=(float)((((double)z*z+(double)y*y)+(double)x*x)*.25);
  if(!isfinite(maxSquared)||maxSquared<0)return 0;
  region.distanceSquared=half<maxSquared*.0625f?half:maxSquared*.0625f;
  region.x=t->rawGoal.position[0];region.y=t->rawGoal.position[1];
  region.radiusSquared=t->defaults.goalradiusSquared;region.heightSquared=6400;
 }
 memcpy(&operation->actor,a,sizeof(*a));memcpy(&operation->sentient,t,sizeof(*t));
 operation->actor.pathPlanning=1;
 if(!ActorRoutePublish(c->session,c->id,&request,target,bounded?&region:NULL,ActorMapPathPlanning,operation,&result)||
    !ActorMapPathOwner(operation)||!ActorMapRouteGoal(l,a)||!ActorLeaseValid(target)||
    !ActorRefEqual(&target->entity,&t->enemy)||
    memcmp(request.goal,g_entities[target->entity.slot].r.currentOrigin,12))return 0;
 outside=!C1MMP14_RangeInner(t->rawGoal.position,t->defaults.goalradiusSquared,request.goal);
 if(!bounded&&outside){
  if(!C1PGClip(p,t->rawGoal.position,t->defaults.goalradius,&keep))return 0;
  if(!keep){
   if(!C1PFRetire(p,p,origin))return 0;
   C1PFSetWord(p,0x380,0);a->pathGraphReceipt=0;a->defaults.cell0774=0;
  }
 }
 if(C1PFShort(p,0x380)){
  if(a->pathGraphReceipt!=a->goalGraphReceipt||!C1PFData(p,origin))return 0;
  a->combat.sightPoint=C1PFShort(p,0x380)+1;a->combat.sightLimit=-2;
  *next=bounded?209:207;
 }else *next=bounded?210:208;
 if(g_debugMove.integer>1)
  G_Printf("[combat pursue] owner=%u tick=%d target=%u nodes=%d/%d queries=%u/%u outside=%d keep=%d count=%d next=%d region=%d limit=%.1f\n",
    l->entity.slot,c->now,target->entity.slot,bounded?result.start.node+1:(int)t->observation54,
    bounded?result.goal.node+1:result.targetNode+1,
    result.startQueries,result.goalQueries,outside,keep,C1PFShort(p,0x380),*next,bounded,region.distanceSquared);
 return 1;
}

/* 549B0 uses the enemy eye and the ordinary distance/fog test for
 * each route point. No perception sample is published by 69E90. */
static int ActorMapPursuitSight(void*ctx,const float*eye,int*seen){
 C1MapSide*v=ctx;
 if(!C1RAInSight(&v->view,eye)){*seen=0;return 1;}
 return ActorMapSideSight(v,eye,v->view.target,seen);
}
static int ActorMapPursuitStep(C1MapEngagement*c,const cod1ActorLease_t*target,int*next){
 cod1ActorRecord_t*a=c->actor;
 const cod1ActorLease_t*l=c->owner;
 const cod1SentientRecord_t*t=c->member;
 const int action=a->scriptedController.timer28;
 unsigned char p[C1PF_BYTES];
 C1MapSide v={0};
 C1RAView*f=&v.view;
 cod1DirectFogVisibility_t fog={0};
 int pending=0,point=a->combat.sightPoint,step=a->combat.sightLimit;
 if((action!=207&&action!=209)||!ActorMapPathOwner(c->operation)||a->pathPlanning||
    !ActorLeaseValid(target)||!ActorRefEqual(&target->entity,&t->enemy))return 0;
 /* setgoalnode/setgoalpos can clear the route between the bounded
  * sight visits. Consume that exhausted search exactly as C1PGSight
  * does below, without walking a cursor from the previous order. */
 if(!a->pathGraphReceipt){
  if(!ActorMapDisplacedSearch(a)||a->mapPath.category!=2)return 0;
  a->defaults.cell0774=0;
  *next=action+1;return 1;
 }
 if(a->pathGraphReceipt!=a->goalGraphReceipt)return 0;
 v.c=c;v.target=*target;
 if(!ActorMapReacquireEye(target,f->target))return 0;
 v.head=cod1ActorEyes[l->actorIndex];
 memcpy(f->origin,g_entities[l->entity.slot].r.currentOrigin,12);
 memcpy(f->enemy,g_entities[target->entity.slot].r.currentOrigin,12);
 memcpy(f->goal,t->rawGoal.position,12);f->radiusSquared=t->defaults.goalradiusSquared;
 f->maxSquared=a->defaults.allocation.maxsightdistsqrd;
 memcpy(&c->operation->actor,a,sizeof(*a));memcpy(&c->operation->sentient,t,sizeof(*t));
 if(!isfinite(f->maxSquared)||f->maxSquared<0||
    (f->maxSquared&&!G_Cod1DirectFogVisibility(&v.fog))||
    !isfinite(v.fog.squared)||v.fog.squared<0||!ActorMapSideCurrent(&v))return 0;
 f->fogSquared=v.fog.squared;
 memcpy(p,a->defaults.pathWords,sizeof(p));
 if(!C1PGSight(p,f->origin,&point,&step,ActorMapPursuitSight,&v,&pending)||
    (f->maxSquared&&(!G_Cod1DirectFogVisibility(&fog)||memcmp(&fog,&v.fog,sizeof(fog))))||
    !ActorMapSideCurrent(&v))return 0;
 memcpy(a->defaults.pathWords,p,sizeof(p));
 a->combat.sightPoint=point;a->combat.sightLimit=step;
 if(!C1PFShort(p,0x380)){
  a->pathGraphReceipt=0;a->defaults.cell0774=0;
  *next=action+1;
 }else *next=pending?action:211;
 if(g_debugMove.integer>1)
  G_Printf("[combat path sight] owner=%u tick=%d action=%d point=%d step=%d tests=%u path=%d next=%d\n",
   l->entity.slot,c->now,action,point,step,v.queries,C1PFShort(p,0x380),*next);
 return 1;
}

static int ActorSightRelation(const GscEntityRef*,const cod1ActorLease_t*);
static int ActorSightRequired(const C1ActorEyeCache*,const float*,float,float,float,int);
static void ActorSightStore(c1per14Row_t*,const c1per14Observation_t*,float,const uint32_t*,uint32_t*,uint32_t*);
/* Action 210 reaches the final sight test without going through the
 * side-move dispatch. Resolve the current eye before issuing a new
 * trace. The trace's own validation can only reread this same sample. */
static int ActorMapSearchEye(C1MapPoseCall*frame,const cod1ActorLease_t*target,float point[3]){
 if(target->kind==COD1_ACTOR_LEASE_ACTOR&&!ActorMapRefreshEnemyHead(frame,target))return 0;
 return ActorMapReacquireEye(target,point);
}
/* 5AD00 ends movement with 572C0 and an unrestricted view angle.
 * 6A7D0 can reuse a positive observation from this tick. On a fresh
 * trace, 6A2B0 writes the hit independently of the fraction update. */
static int ActorMapSearchEnd(C1MapEngagement*c,const cod1ActorLease_t*target,int*next,int*source){
 cod1ActorRecord_t*a=c->actor;
 const cod1ActorLease_t*l=c->owner;
 const cod1ActorAllocatorDefaults_t*d=&a->defaults.allocation;
 const unsigned j=target->sentientIndex;
 C1MapSide v={0};
 C1RAView*f=&v.view;
 c1per14Observation_t sample={0};
 cod1DirectFogVisibility_t fog={0};
 c1per14Row_t*row;
 float cached;
 int seen,goal,required=0,previous,result=-1;
 uint32_t code;
 cod1ActorLease_t peer={0};
 int gait;
 if(!ActorMapPathOwner(c->operation)||a->pathPlanning||
    !ActorLeaseValid(target)||!ActorMapRestSource(l,c->now,&peer,&gait)||
    !ActorMapSightFraction(a,target,c->now,1000,&cached)||
    !isfinite(d->visibilitythreshold)||!isfinite(d->fovcosine))return 0;
 row=a->observations.row+j;
 seen=cached>0&&row->word[2]==(uint32_t)c->now&&d->fovcosine>=0;
 if(!seen){
  v.c=c;v.target=*target;
  /* 6A2B0 writes the goal tail only if this opponent is the entity
   * goal. A separate, still allocated leader is a normal non-match. */
  goal=ActorSightRelation(&c->member->rawGoal.entityGoal,target);
  if(goal<0||!ActorMapSearchEye(&c->operation->frame,target,f->target))return 0;
  memcpy(f->origin,g_entities[l->entity.slot].r.currentOrigin,12);
  memcpy(f->enemy,g_entities[target->entity.slot].r.currentOrigin,12);
  memcpy(f->goal,c->member->rawGoal.position,12);f->radiusSquared=c->member->defaults.goalradiusSquared;
  f->maxSquared=d->maxsightdistsqrd;
  memcpy(&c->operation->actor,a,sizeof(*a));memcpy(&c->operation->sentient,c->member,sizeof(*c->member));
  if(!ActorMapSideHead(&v)||(f->maxSquared&&!G_Cod1DirectFogVisibility(&v.fog))||
     !ActorMapSideCurrent(&v))return 0;
  required=ActorSightRequired(&v.head,f->target,0,f->maxSquared,v.fog.squared,1);
  memcpy(&previous,row->word+4,4);
  if(required<0||(required&&!ActorMapSearchTrace(&v,f->eye,f->target,previous,&result))||
     (f->maxSquared&&(!G_Cod1DirectFogVisibility(&fog)||memcmp(&fog,&v.fog,sizeof(fog))))||
     !ActorMapSideCurrent(&v)||
     goal!=ActorSightRelation(&c->member->rawGoal.entityGoal,target))return 0;
  /* The trace borrows the world. Check the same live peer and gait
   * again before publishing any result of that borrowing call. */
  if(peer.serial){
   cod1ActorLease_t live={0};
   int current;
   if(!ActorMapRestSource(l,c->now,&live,&current)||current!=gait||
      memcmp(&live,&peer,sizeof(peer)))return 0;
  }
  seen=required&&result==0;
  memcpy(&code,&result,4);
  if(required)row->word[4]=code;
  if(seen?d->fovcosine<=0:d->fovcosine>=0){
   sample.time=(uint32_t)c->now;
   sample.sentient54=cod1Sentients[j].observation54;sample.sentient58=cod1Sentients[j].observation58;
   memcpy(sample.observerOrigin,f->origin,12);memcpy(sample.targetOrigin,f->enemy,12);
   ActorSightStore(row,&sample,d->visibilitythreshold,required?&code:NULL,
    goal?&a->rawGoalCell07e4:NULL,a->goalObservationTail);
   cached=seen?1.f:0.f;
  }
 }
 if(!seen)row->word[7]=INT_MAX;
 /* 5AD00 updates visibility even if +11D0 blocks the return to
  * attack. The peer is independent of the enemy and the leader. */
 if(peer.serial)a->mapPath.contact=peer;
 *source=gait==3?3:GSC_MAP_REACQUIRE;
 *next=!peer.serial&&cached>0?200:202;
 if(g_debugMove.integer>1)
  G_Printf("[combat search end] owner=%u tick=%d checked=%d sight=%d cached=%.4f order=%d action=%d\n",
   l->entity.slot,c->now,required,seen,cached,(int32_t)row->word[7],*next);
 return 1;
}
