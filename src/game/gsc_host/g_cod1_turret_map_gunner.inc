/* GAME 22400 and 21D40. Hold only the decision's Sentient rows (the
 * enemy, previous attacker, active and scripted target). Do not publish
 * observation edits while a world or pose callback can still fail. */
typedef struct {
 cod1ActorLease_t target;
 Cod1ObservationTarget binding;
 c1per14Row_t before,row;
 int ignore;
 float origin[3];
} C1TGunMemory;
struct C1TGunTurn_s {
 cod1ActorLease_t owner;
 C1TMFRecord fit;
 GscEntityRef enemy;
 Cod1ObservationTarget attacker;
 uint32_t queries;
 float fov,limit,origin[3];
 int entered,release,reset,count;
 uint64_t orders;
 C1TGunMemory entries[4];
};
static int TurretGunnerCurrent(const C1TGunTurn*g){
 const cod1ActorLease_t*l=&g->owner;
 const cod1ActorRecord_t*a;
 const cod1SentientRecord_t*m;
 if(!ActorMapMountedPhysical(l)||cod1TurretFitBusyEpoch)return 0;
 a=cod1Actors+l->actorIndex;m=cod1Sentients+l->sentientIndex;
 if(!m->enemyKnown||!ActorRefEqual(&g->enemy,&m->enemy)||
    g->entered!=a->scriptedController.base_entered_ms||g->queries!=a->nativeVisibilityQueriesF0||
    g->fov!=a->defaults.allocation.fovcosine||g->limit!=a->defaults.allocation.maxsightdistsqrd||
    memcmp(g->origin,g_entities[l->entity.slot].r.currentOrigin,12)||
    memcmp(&g->fit,cod1TurretFits+l->actorIndex,sizeof(g->fit)))return 0;
 for(int k=0;k<g->count;k++){
  const C1TGunMemory*v=g->entries+k;
  unsigned i=v->target.sentientIndex;
  if(!ActorLeaseValid(&v->target)||!ActorVisibilityBinding(a,&v->target)||
     v->ignore!=cod1Sentients[i].ignoreMe30||
     memcmp(v->origin,g_entities[v->target.entity.slot].r.currentOrigin,12)||
     memcmp(&v->before,a->observations.row+i,sizeof(v->before))||
     memcmp(&v->binding,a->observationTargets+i,sizeof(v->binding)))return 0;
 }
 return 1;
}
static C1TGunMemory*TurretGunnerMemory(C1TGunTurn*g,const GscEntityRef*ref){
 cod1ActorLease_t t;
 C1TGunMemory*v;
 const cod1ActorRecord_t*a=cod1Actors+g->owner.actorIndex;
 for(int k=0;k<g->count;k++)if(ActorRefEqual(&g->entries[k].target.entity,ref))return g->entries+k;
 if(g->count>=4||!SentientLeaseForEntity(ref,&t)||!ActorVisibilityBinding(a,&t))return NULL;
 v=g->entries+g->count++;
 v->target=t;v->ignore=cod1Sentients[t.sentientIndex].ignoreMe30;
 v->row=v->before=a->observations.row[t.sentientIndex];
 v->binding=a->observationTargets[t.sentientIndex];
 memcpy(v->origin,g_entities[ref->slot].r.currentOrigin,12);
 if(!C1TI14_Vector(v->origin,0x49742400)||((v->row.word[0]&255u)&&v->binding.serial!=t.serial))
  return NULL;
 return v;
}
/* Clearing a deadline can touch inherited physical memory. Preserve
 * its retirement witness. A first order in an empty row belongs to the
 * actual current allocation and cannot mark the target visible. */
static int TurretGunnerCommit(C1TMapTurn*t,C1TGunTurn*g){
 cod1ActorRecord_t*a=cod1Actors+g->owner.actorIndex;
 uint64_t mask;
 if(g->reset&&(!ActorMapTurretOrders(&g->owner,&mask)||mask!=g->orders))return 0;
 if(!TurretTurnCurrent(t))return 0;
 t->gunner=NULL;
 if(g->reset)ActorMapTurretResetOrders(&g->owner,g->orders);
 for(int k=0;k<g->count;++k){
  C1TGunMemory*v=g->entries+k;
  unsigned i=v->target.sentientIndex;
  Cod1ObservationTarget*b=a->observationTargets+i;
  int historical=!b->serial&&ActorHistoryRead(a,i)!=0;
  for(unsigned j=6;j<=7;++j)if(v->before.word[j]!=v->row.word[j]){
   a->observations.row[i].word[j]=v->row.word[j];
   if(historical)cod1History[g->owner.actorIndex][i].tail[j-1]=v->row.word[j];
   else if(!b->serial){b->serial=v->target.serial;b->owner=v->target.entity;}
  }
 }
 t->live->attacker58=g->attacker;
 return 1;
}
static int TurretGunnerReady(C1TMapTurn*t,C1TGunTurn*g){
 const C1TRecord*r=&t->gun;
 const cod1ActorRecord_t*a;
 const float*p;
 if(!TurretMountOccupantLease(&r->actor,&g->owner)||!ActorMapMountedPhysical(&g->owner))return -1;
 a=cod1Actors+g->owner.actorIndex;
 g->fit=cod1TurretFits[g->owner.actorIndex];
 g->entered=a->scriptedController.base_entered_ms;
 g->enemy=cod1Sentients[g->owner.sentientIndex].enemy;
 g->attacker=r->attacker58;
 g->queries=a->nativeVisibilityQueriesF0;g->fov=a->defaults.allocation.fovcosine;
 g->limit=a->defaults.allocation.maxsightdistsqrd;
 memcpy(g->origin,g_entities[r->actor.slot].r.currentOrigin,12);
 t->gunner=g;
 if(!ActorRefEqual(&a->turretMount.occupiedGun,&r->owner)||
    g->entered<0||g->entered>t->now||!TurretTurnCurrent(t))return -1;
 if(!(r->tracking.flags&0x20u))return 0;
 p=g->fit.smooth.positionOffset;
 if(!g->fit.initialized||g->fit.serial!=g->owner.serial||g->fit.lastTime>t->now||
    !ActorRefEqual(&g->fit.gun,&r->owner)||!C1TI14_Vector(p,0x49742400))return -1;
 return p[0]==0&&p[1]==0&&p[2]==0;
}
static int TurretGunnerEyes(C1TMapTurn*t,const C1TGunMemory*v){
 const cod1ActorLease_t*l=&t->gunner->owner,*other=&v->target;
 cod1SpatialTraceQuery_t q={0},sent;
 int blocked=INT_MIN;
 C1TTargetRead read;
 read.turn=t;read.lease=*other;memcpy(read.origin,v->origin,12);
 if(!TurretTargetEye(l,t->now,TurretTurnCurrent,t,q.start)||!TurretTurnTargetEye(&read,q.end)||
    !TurretTargetEyeCurrent(l,t->now,q.start))return -1;
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.passEntity[0]=(int)l->entity.slot;q.passEntity[1]=(int)other->entity.slot;
 q.contentsMask=UINT32_C(0x801003);sent=q;
 if(trap_Cod1SpatialPointSight(&sent,0,&blocked)!=COD1_SPATIAL_OK||blocked< -1||
    memcmp(&q,&sent,sizeof(q))||!TurretTurnTargetCurrent(&read)||
    !TurretTargetEyeCurrent(l,t->now,q.start)||!TurretTargetEyeCurrent(other,t->now,q.end))return -1;
 return !blocked;
}
/* 2230D -> 6A1E0 -> 6A060. Use the gun's muzzle when the arc admits
 * this point. The Actor's own head still supplies the FOV direction. */
static int TurretGunnerPoint(C1TMapTurn*t,const GscEntityRef*ref){
 C1TGunTurn*g=t->gunner;
 const cod1ActorLease_t*l=&g->owner;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 C1ActorEyeCache head={0},cache={0};
 cod1DirectFogVisibility_t fog={0},after;
 cod1SpatialTraceQuery_t q={0},sent;
 float aim[2],eye[3];
 int hit=INT_MIN,required,within;
 memcpy(q.end,g_entities[ref->slot].r.currentOrigin,12);
 within=C1TT_Aim(&t->gun.config,t->gun.flash.position,q.end,t->body.r.currentAngles,aim);
 if(!within||g->fov||g->limit){
  if(!TurretTargetEye(l,t->now,TurretTurnCurrent,t,eye)||!TurretTurnCurrent(t)||
     !TurretTargetEyeCurrent(l,t->now,eye))return -1;
  cache=cod1ActorEyes[l->actorIndex];
  if(!cache.direction)return -1;
  head=cache;
 }
 memcpy(q.start,within?t->gun.flash.position:eye,12);
 memcpy(head.origin,q.start,12);
 if(g->limit&&(!G_Cod1DirectFogVisibility(&fog)||!TurretTurnCurrent(t)))return -1;
 required=ActorSightRequired(&head,q.end,g->fov,g->limit,fog.squared,0);
 if(!G_Cod1EntitySameAllocation(ref)||cod1SentientByEntity[ref->slot]||
    memcmp(q.end,g_entities[ref->slot].r.currentOrigin,12))return -1;
 if(required<=0)return required;
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.passEntity[0]=(int)l->entity.slot;q.passEntity[1]=ENTITYNUM_NONE;
 q.contentsMask=UINT32_C(0x0280d003);sent=q;
 g->queries=++a->nativeVisibilityQueriesF0;
 if(trap_Cod1SpatialPointSight(&sent,0,&hit)!=COD1_SPATIAL_OK||hit< -1||
    memcmp(&q,&sent,sizeof(q))||!TurretTurnCurrent(t)||
    (g->limit&&(!G_Cod1DirectFogVisibility(&after)||memcmp(&fog,&after,sizeof(fog))))||
    !TurretTurnCurrent(t)||!G_Cod1EntitySameAllocation(ref)||cod1SentientByEntity[ref->slot]||
    memcmp(q.end,g_entities[ref->slot].r.currentOrigin,12)||
    (cache.direction&&memcmp(&cache,cod1ActorEyes+l->actorIndex,sizeof(cache))))return -1;
 return !hit;
}
static int TurretGunnerFresh(const C1TGunMemory*v,int now){
 float last[2];
 if((int32_t)((uint32_t)now-v->row.word[6])>=5000)return 0;
 memcpy(last,v->row.word+8,sizeof(last));
 return C1TT_MemoryNear(v->origin,last);
}
static int TurretGunnerClearOrders(C1TGunTurn*g){
 if(!ActorMapTurretOrders(&g->owner,&g->orders))return 0;
 g->reset=1;return 1;
}
static int TurretGunnerRequest(C1TMapTurn*t,c1ttState_t*s,const GscEntityRef*e){
 int ok;
 if(!e||!e->epoch)return 0;
 if(e->epoch!=t->epoch||!e->generation||e->slot>=ENTITYNUM_WORLD)return -1;
 if(!G_Cod1EntitySameAllocation(e))return 0;
 ok=TurretTurnRange(g_entities[e->slot].r.currentOrigin,t->body.r.currentOrigin,
                    t->gun.placed.rangeSquared);
 if(ok<=0)return ok;
 if(cod1SentientByEntity[e->slot]){
  C1TGunMemory*v=TurretGunnerMemory(t->gunner,e);
  if(!v)return -1;
  if(!(v->row.word[0]&255u))return 0;
  return TurretTurnSentient(t,s,e,1,t->gun.placed.convergenceMs);
 }
 ok=TurretGunnerPoint(t,e);
 if(ok<=0)return ok;
 if(!TurretTurnPoint(t,s,e,g_entities[e->slot].r.currentOrigin,1))return -1;
 return !!(s->flags&0x40u);
}
/* 22076 consults +14 even if a failed angle trial cleared bit 40.
 * Retain the last firing height only when that bit is still set. */
static int TurretGunnerFallback(C1TMapTurn*t,c1ttState_t*s,C1TGunMemory*v,
                                const GscEntityRef*attempt){
 GscEntityRef active;
 const GscEntityRef*request=&t->request;
 int found=TurretTurnActive(t,s,&active,0);
 if(found<0)return 0;
 if(found&&cod1SentientByEntity[active.slot]){
  v=TurretGunnerMemory(t->gunner,&active);
  if(!v)return 0;
  if(!v->ignore&&(int32_t)((uint32_t)t->now-v->row.word[6])<5000){
   float point[3],aim[2];
   c1ttTransition_t edge;
   memcpy(point,v->row.word+8,12);
   point[2]=(s->flags&0x40u)?s->trackedPoint[2]:point[2]+32;
   if(!C1TI14_Vector(point,0x49742400))return 0;
   if(C1TT_Aim(&t->gun.config,t->gun.flash.position,point,t->body.r.currentAngles,aim)){
    if(!C1TT_Tick(&t->gun.config,s,aim,point,1,t->now,&edge))return 0;
    v->row.word[7]=0;
    if(t->gunner->attacker.serial==v->target.serial&&
       ActorRefEqual(&t->gunner->attacker.owner,&active))
     memset(&t->gunner->attacker,0,sizeof(t->gunner->attacker));
    return 1;
   }
   if(!C1TT_RejectTarget(s))return 0;
  }else v->row.word[6]=0;
 }else if(v)v->row.word[6]=0;
 if(!attempt||!ActorRefEqual(attempt,request)){
  int ok=TurretGunnerRequest(t,s,request);
  if(ok)return ok>0;
 }
 if(!v||!(v->row.word[0]&255u))TurretTurnClear(s);
 return TurretTurnSteer(&t->gun,s,0,0,1);
}
/* 21EF6..2225A. A clear eye-to-eye line can remember the opponent on
 * one visit and force dismount on a later visit. Only a completed
 * return to center counts in the forward, non-retaliating case. */
static int TurretGunnerLost(C1TMapTurn*t,c1ttState_t*s,C1TGunMemory*v,C1TGunMemory*prior,
                            int facing,int close){
 C1TGunTurn*g=t->gunner;
 int ok;
 if((!prior||(prior!=v&&(int32_t)prior->row.word[7]<=t->now))&&
    ((v->row.word[0]&255u)||!facing)){
  ok=TurretGunnerFresh(v,t->now);
  if(ok>0)ok=TurretGunnerEyes(t,v);
  if(ok<0)return 0;
  if(ok){
   g->attacker.serial=v->target.serial;g->attacker.owner=v->target.entity;
   if(close)v->row.word[7]=0;
   return 1;
  }
 }
 if(!prior)return 1;
 ok=TurretGunnerFresh(prior,t->now);
 if(ok>0)ok=TurretGunnerEyes(t,prior);
 if(ok<0)return 0;
 if(!ok){memset(&g->attacker,0,sizeof(g->attacker));return 1;}
 if(prior!=v)return 1;
 if(!(s->flags&0x10u)&&facing){
  float p[3]={s->pitch,s->yaw,s->pitchCorrection};
  ok=C1TU14_Drive(p,&s->flags,s->pitchLimit,0,0,t->gun.config.pitchRate,t->gun.config.yawRate);
  if(ok<0)return 0;
  s->pitch=p[0];s->yaw=p[1];s->pitchCorrection=p[2];
  if(!ok){if(close)v->row.word[7]=0;return 2;}
 }
 v->row.word[7]=0;g->release=1;return 2;
}
static int TurretGunnerAuto(C1TMapTurn*t,c1ttState_t*s,C1TGunMemory*v,C1TGunMemory*prior){
 C1TGunTurn*g=t->gunner;
 const GscEntityRef*attempt=NULL;
 if((s->flags&0x10u)&&prior)v=prior;
 if(!v){
  if(prior&&(int32_t)prior->row.word[7]<=t->now)memset(&g->attacker,0,sizeof(g->attacker));
  if(!TurretGunnerClearOrders(g))return 0;
 }else{
  float d[3],dist;
  double z;
  int ok;
  attempt=&v->target.entity;
  v->row.word[7]=(uint32_t)t->now+2000;
  z=(double)v->origin[2]-t->body.r.currentOrigin[2];
  for(int j=0;j<3;j++)d[j]=v->origin[j]-t->body.r.currentOrigin[j];
  dist=(float)((z*d[2]+(double)d[1]*d[1])+(double)d[0]*d[0]);
  if(v->ignore||dist>=t->gun.placed.rangeSquared)v=NULL;
  else{
   if(v->row.word[0]&255u){
    ok=TurretTurnSentient(t,s,attempt,1,t->gun.placed.convergenceMs);
    if(ok<0)return 0;
    if(ok){s->flags&=~0x10u;v->row.word[7]=0;return 1;}
   }
   if(t->now-g->entered>=1000){
    int facing=C1TT_Facing(t->body.r.currentAngles,d);
    if(facing<0)return 0;
    ok=TurretGunnerLost(t,s,v,prior,facing,dist<65536);
    if(ok!=1)return ok==2;
   }
  }
 }
 return TurretGunnerFallback(t,s,v,attempt);
}
static int TurretGunnerDecide(C1TMapTurn*t,c1ttState_t*s,C1TGunTurn*g){
 C1TGunMemory*v=NULL,*prior=NULL;
 const C1TRecord*r=&t->gun;
 int ready=TurretGunnerReady(t,g),fight=!!(s->flags&2u);
 if(ready<=0)return !ready&&TurretTurnSteer(r,s,r->restPitch,0,0);
 if(t->now>INT_MAX-2000||!(r->placed.rangeSquared>=0&&r->placed.rangeSquared<=FLT_MAX)||
    !C1TI14_Vector(t->body.r.currentOrigin,0x49742400))return 0;
 if(g->enemy.epoch&&!(v=TurretGunnerMemory(g,&g->enemy)))return 0;
 if(g->attacker.serial){
  const GscEntityRef*ref=&g->attacker.owner;
  if(ref->epoch!=t->epoch||!ref->generation||ref->slot>=ENTITYNUM_WORLD)return 0;
  if(G_Cod1EntitySameAllocation(ref)&&cod1SentientByEntity[ref->slot]){
   prior=TurretGunnerMemory(g,ref);
   if(!prior)return 0;
   if(prior->target.serial!=g->attacker.serial)prior=NULL;
   else{
    int lost=TurretTurnDetached(t,ref);
    if(lost<0)return 0;
    if(lost)prior=NULL;
   }
  }
  if(!prior)memset(&g->attacker,0,sizeof(g->attacker));
 }
 if(!fight&&!prior&&v){
  int hit=TurretTurnRange(v->origin,t->body.r.currentOrigin,r->placed.rangeSquared);
  if(hit>0)hit=TurretTurnRange(v->origin,g->origin,65536);
  if(hit<0)return 0;
  fight=hit;
 }
 if(fight||prior)return TurretGunnerAuto(t,s,v,prior);
 s->flags&=~0x10u;
 if(v)v->row.word[7]=(uint32_t)t->now+2000;
 else if(!TurretGunnerClearOrders(g))return 0;
 return TurretTurnManual(t,s);
}
