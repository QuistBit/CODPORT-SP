/* Borrowing scope is installed only for the synchronous evaluation. */
static const M21Inputs*m22Input;
static const M21Inputs*M21Current(void){
 return m22Input&&M22Fence()?m22Input:NULL;
}
static int M22Capture(const C1MCPrepared*row,int now){
 M22Scope*p=m22;
 C1ActorSight*o=&p->mirror;
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 unsigned i=row->lease.actorIndex,j,used=0;
 if(!M22SessionHeld(row,&cod1GenericMapOwner))return M22Fail("no-held-session");
 if(!ActorLeaseValid(&row->lease)||!ActorPerceptionPoolRead(cells))return M22Fail("no-pool");
 p->borrowed=row;memcpy(&p->row,row,sizeof(*row));
 p->resources=G_Cod1ActorMapClockResources();
 memcpy(p->actors,cod1Actors,sizeof(p->actors));
 memcpy(p->sentients,cod1Sentients,sizeof(p->sentients));
 memcpy(&p->eye,cod1ActorEyes+i,sizeof(p->eye));
 p->player=-1;
 for(j=0;j<COD1_SENTIENT_CAPACITY;j++)if(cells[j].activation>=0){
  const cod1SentientRecord_t*t=cod1Sentients+j;
  if(++used>6)return M22Fail("m20-cap");
  memcpy(p->entities+j,g_entities+t->owner.slot,sizeof(gentity_t));
  if(t->kind==COD1_ACTOR_LEASE_PLAYER){
   if(p->player>=0||!M22Life(&t->owner,t->serial,&p->life))return M22Fail("player-receipt");
   p->player=(int)j;
   memcpy(&o->ps,&level.clients->ps,sizeof(o->ps));
  }
 }
 if(p->player<0)return M22Fail("player-absent");
 o->observer=row->lease;o->now=now;o->frame=level.framenum;
 memcpy(&o->bank,&cod1GenericMapOwner,sizeof(o->bank));
 memcpy(&o->clock,cod1FaceFrames+i,sizeof(o->clock));
 memcpy(&o->graph,cod1GenericActors+i,sizeof(o->graph));
 memcpy(&o->tree,&cod1ActorXAnim[i].tree,sizeof(o->tree));
 p->revision=CW_RegistryRevision();
 memcpy(p->vars,&g_cod1AIDebugThreat,sizeof(vmCvar_t));
 memcpy(p->vars+1,&g_cod1PlayerNearAccuracy,sizeof(vmCvar_t));
 memcpy(p->vars+2,&g_cod1PlayerFarAccuracy,sizeof(vmCvar_t));
 memcpy(p->vars+3,&g_cod1PlayerNearRange,sizeof(vmCvar_t));
 memcpy(p->vars+4,&g_cod1PlayerFarRange,sizeof(vmCvar_t));
 return M22Fence();
}
static int M22Plan(M21Inputs*v){
 M22Scope*p=m22;
 const cod1ActorLease_t*l=&p->row.lease;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1ActorAllocatorDefaults_t*d=&a->defaults.allocation;
 const playerState_t*ps=&p->mirror.ps;
 C1VisibilityPlan plan={0};
 cod1DirectFogVisibility_t fog={0},repeat={0};
 cod1ActorLease_t t={0};
 int index,need,ok;
 float end[3];
 if(!M22Fence())return 0;
 if(s->defaults.team!=1||!s->enemyKnown||!M21Empty(&s->enemy)||
    !M21Empty(&a->favoriteEnemy10f8)||!M21Empty(&s->rawGoal.entityGoal)||
    (s->nativeEnemyDeadline38&&level.time>=s->nativeEnemyDeadline38)||
    g_cod1AIDebugThreat.integer==(int)l->entity.slot)return M22Fail("not-fresh");
 if(!ActorVisibilityCollect(l,&plan))return M22Fail("visibility-collect");
 v->observer=*l;v->generation=1;v->tree=p->row.identity;v->queries=plan.queries;
 v->frame=plan.frame;v->now=plan.now;
 index=ActorVisibilityNext(&plan,&t);
 if(index==C1PER14_NONE)return M22Fence();
 if(index<0)return M22Fail("visibility-next");
 if(index!=p->player)return M22Fail("actor-sight-due");
 v->sample=1;v->player=t;
 if(!isfinite(d->visibilitythreshold)||(ps->leanf&&!BG_Cod1LeanActive(ps)))
  return M22Fail("threshold-lean");
 v->height=BG_Cod1LeanEyeHeight(ps);v->yaw=ps->viewangles[YAW];v->lean=ps->leanf;
 if(!ActorSightPlayer(p->entities[index].r.currentOrigin,v->height,v->yaw,v->lean,end))
  return M22Fail("player-end");
 if(!M22Eye(&v->eye)||!M22Fence())return 0;
 if(d->maxsightdistsqrd){
  p->phase=1;ok=G_Cod1DirectFogVisibility(&fog);
  if(!M22Fence())return 0;
  if(!ok)return M22Fail("fog-unavailable");
 }
 v->fogSquared=fog.squared;
 need=ActorSightRequired(&v->eye,end,d->fovcosine,d->maxsightdistsqrd,fog.squared,0);
 if(need<0)return M22Fail("sight-geometry");
 if(need){
  cod1SpatialTraceQuery_t sent;
  cod1SpatialTraceQuery_t*q=&v->ray;
  int previous;
  q->version=COD1_SPATIAL_VERSION;q->bytes=sizeof(*q);
  memcpy(q->start,v->eye.origin,12);memcpy(q->end,end,12);
  q->passEntity[0]=(int)l->entity.slot;q->passEntity[1]=(int)t.entity.slot;
  q->contentsMask=UINT32_C(0x0280d003);
  v->previous=a->observations.row[index].word[4];memcpy(&previous,&v->previous,4);
  memcpy(&sent,q,sizeof(sent));v->issued=1;v->hit=INT_MIN;
  if(!M22Fence())return 0;
  p->phase=2;v->status=trap_Cod1SpatialPointSight(&sent,previous,&v->hit);
  if(!M22Fence())return 0;
  if(v->status!=COD1_SPATIAL_OK)return M22Fail("ray-status");
  if(memcmp(&sent,q,sizeof(sent))||v->hit< -1)return M22Fail("ray-reply");
 }else if(ActorVisibilityNext(&plan,&t)!=C1PER14_NONE)return M22Fail("second-sample");
 if(d->maxsightdistsqrd){
  if(!M22Fence())return 0;
  p->phase=3;ok=G_Cod1DirectFogVisibility(&repeat);
  if(!M22Fence())return 0;
  if(!ok||memcmp(&fog,&repeat,sizeof(fog)))return M22Fail("fog-changed");
 }
 p->phase=4;
 return M22Fence();
}
static void M22Read(const C1MCPrepared*row,int now,uint64_t generation){
 M22Scope*p;
 M21Inputs v={0};
 M21Result result={0};
 unsigned i=row->lease.actorIndex,k;
 if(generation!=1||i>=COD1_ACTOR_CAPACITY||!cod1Actors[i].placedInitAttempted)return;
 for(k=0;k<i;k++)if(cod1Actors[k].activation>=0&&cod1Actors[k].placedInitAttempted)return;
 if(m22){m22->cancelled=1;return;}
 p=calloc(1,sizeof(*p));
 if(!p){G_Printf("[M22] status=memory\n");return;}
 m22=p;
 if(M22Capture(row,now)&&M22Plan(&v)){
  m22Input=&v;
  result=M21Evaluate();
  m22Input=NULL;
  if(!result.complete)M22Fail("m21-reject");
  else if(!M22Fence())memset(&result,0,sizeof(result));
 }
 if(!p->failure&&!result.complete)M22Fail("incomplete");
 G_Printf("[M22] t=%d slot=%u status=%s detail=%d phase=%d eye=%d sample=%d issued=%d rc=%d hit=%d complete=%d chosen=%llu queries=%u\n",
  now,(unsigned)row->lease.entity.slot,p->failure?p->failure:"conditional",p->detail,p->phase,p->eyeSource,
  v.sample,v.issued,v.status,v.hit,result.complete,(unsigned long long)result.best.target.serial,result.queries);
 m22=NULL;free(p);
}
