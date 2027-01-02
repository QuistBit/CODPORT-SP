/* 68A00 -> 22D60. Keep the requested weapon (+11B0) separate from the
 * actual occupant. Recheck all decision inputs across eye and world calls.
 * No acquisition, target write or visibility cache update is implied. */
typedef struct {
 cod1ActorLease_t lease,target;
 cod1ActorTurretMount_t mount;
 GscEntityRef gun,occupant;
 c1ttConfig_t config;
 c1per14Row_t row;
 Cod1ObservationTarget binding;
 unsigned flags;
 uint64_t gunTree,gunOperation;
 int gunTick;
 int state,model,falling;
 float actor[3],base[3],angles[3],enemy[3],controls[3],limit;
} C1TUseFacts;
typedef struct {
 C1TUseFacts saved;
 GscSpatialNativeRequest eye;
 const GscEntityRef *actor,*gun;
 int *out;
 int now,frame;
 uint64_t epoch;
 int (*current)(void*);
 void *context;
} C1TUseCall;
static int TurretUseRead(const C1TUseCall*c,C1TUseFacts*v){
 const C1TRecord*r;
 const cod1ActorRecord_t*a;
 const cod1SentientRecord_t*s;
 const gentity_t*e;
 unsigned index;
 memset(v,0,sizeof(*v));
 if(!c->epoch||c->epoch!=cod1EntityEpoch||c->epoch!=cod1TurretMountBusyEpoch||
    level.time!=c->now||level.framenum!=c->frame||c->now<0||
    !ActorGoalBuffers(c->actor,sizeof(*c->actor),c->out,sizeof(*c->out),NULL,0)||
    !ActorGoalBuffers(c->gun,sizeof(*c->gun),c->out,sizeof(*c->out),NULL,0)||
    !TurretMountLease(c->actor,&v->lease)||!(r=TurretFind(c->gun))||
    cod1TurretResourceEpoch!=c->epoch)return 0;
 a=cod1Actors+v->lease.actorIndex;s=cod1Sentients+v->lease.sentientIndex;
 v->gun=r->owner;v->occupant=r->actor;v->mount=a->turretMount;
 e=g_entities+v->gun.slot;
 if(!e->classname||!TurretBodyClass(r,e->classname)||e->client||e->s.modelindex!=r->modelIndex||
    r->modelIndex<=0||!r->placed.weapon.script[0])return 0;
 v->model=r->modelIndex;
 if(v->mount.mounted){
  GscEntityRef actor;
  /* An already occupied request must still be the same physical pair.
   * Rebinding a live mount to a different gun needs its own release. */
  return ActorRefEqual(&v->mount.requestedGun,&v->gun)&&ActorRefEqual(&v->occupant,c->actor)&&
    TurretMountOwnerCurrent(TurretFind(&v->gun),c->now,&actor)&&ActorRefEqual(&actor,c->actor);
 }
 if(v->occupant.epoch){
  GscEntityRef actor;
  return !ActorRefEqual(&v->occupant,c->actor)&&
   TurretMountOwnerCurrent(TurretFind(&v->gun),c->now,&actor)&&ActorRefEqual(&actor,&v->occupant);
 }
 if(!s->enemyKnown)return 0;
 if(!s->enemy.epoch)return !s->enemy.slot&&!s->enemy.generation;
 if(!G_Cod1EntitySameAllocation(&s->enemy)||
    !(index=cod1SentientByEntity[s->enemy.slot])||index>COD1_SENTIENT_CAPACITY||
    !ActorPerceptionMemberLease(cod1Sentients+index-1,&v->target)||
    !ActorRefEqual(&v->target.entity,&s->enemy)||!ActorVisibilityBinding(a,&v->target))return 0;
 if(v->target.kind==COD1_ACTOR_LEASE_ACTOR){
  if(v->target.actorIndex>=COD1_ACTOR_CAPACITY)return 0;
  if(!cod1Actors[v->target.actorIndex].alive){
   cod1ActorLease_t attached;
   if(!ActorMapDeathSightLease(&v->target.entity,&attached)||
      memcmp(&attached,&v->target,sizeof(attached)))return 0;
   v->falling=1;
  }
 }
 v->flags=r->tracking.flags;v->config=r->config;v->state=r->tracking.trackingState;
 v->limit=r->placed.rangeSquared;
 {
  const C1TARecord*clock=cod1TurretAnimations+(r-cod1Turrets);
  if(clock->used||cod1TurretAnimationOperation.busy)return 0;
  if(clock->gunActive){
   if(!TurretGunOnly(clock,r,c->now))return 0;
   v->gunTree=clock->treeSerial;v->gunTick=clock->gunTick;
   v->gunOperation=cod1TurretAnimationOperation.serial;
  }
 }
 v->row=a->observations.row[index-1];v->binding=a->observationTargets[index-1];
 if((v->row.word[0]&255u)&&v->binding.serial!=v->target.serial)return 0;
 memcpy(v->actor,g_entities[c->actor->slot].r.currentOrigin,12);
 memcpy(v->enemy,g_entities[v->target.entity.slot].r.currentOrigin,12);
 memcpy(v->base,e->r.currentOrigin,12);memcpy(v->angles,e->r.currentAngles,12);
 memcpy(v->controls,r->controls,12);
 return 1;
}
static int TurretUseScope(const C1TUseCall*c){
 C1TUseFacts after;
 return TurretUseRead(c,&after)&&!memcmp(&after,&c->saved,sizeof(after));
}
static int TurretUseCurrent(void*ctx){
 const C1TUseCall*c=ctx;
 return TurretUseScope(c)&&c->current(c->context)==1&&TurretUseScope(c);
}
static int TurretTargetEye(const cod1ActorLease_t*t,int now,int(*current)(void*),void*ctx,float eye[3]){
 GscSpatialNativeRequest q={0};
 GscSpatialNativeResult v={0};
 if(t->kind==COD1_ACTOR_LEASE_PLAYER)return ActorMapReacquireEye(t,eye);
 if(t->kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
 q.kind=GSC_SPATIAL_GET_EYE;q.receiver=t->entity;q.now_ms=now;
 if(!ActorEyeInvoke(NULL,&q,&v,NULL,0,current,ctx)||v.kind!=GSC_SPATIAL_RESULT_VECTOR)return 0;
 memcpy(eye,v.vector,12);return 1;
}
static int TurretTargetEyeCurrent(const cod1ActorLease_t*t,int now,const float eye[3]){
 const C1ActorEyeCache*cache;
 float p[3];
 if(t->kind==COD1_ACTOR_LEASE_PLAYER)return ActorMapReacquireEye(t,p)&&!memcmp(p,eye,12);
 if(t->kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
 cache=cod1ActorEyes+t->actorIndex;
 return cache->valid&&cache->tick==now&&!memcmp(&cache->lease,t,sizeof(*t))&&!memcmp(cache->origin,eye,12);
}
/* A gunner can request its weapon again while its last opponent is
 * falling. Only the current mount decision can read that opponent's
 * attached HEAD. The turn and script queries have separate owners. */
static int TurretUseEyeReceiver(const GscSpatialNativeRequest*q,int now,
 int(*current)(void*),void*ctx,cod1ActorLease_t*l){
 const C1TUseCall*c=ctx;
 return current==TurretUseCurrent&&c&&c->saved.falling&&q==&c->eye&&
   c->epoch&&c->epoch==cod1TurretMountBusyEpoch&&c->now==now&&c->frame==level.framenum&&
   q->now_ms==now&&q->kind==GSC_SPATIAL_GET_EYE&&
   ActorRefEqual(&q->receiver,&c->saved.target.entity)&&
   ActorMapDeathSightLease(&q->receiver,l)&&!memcmp(l,&c->saved.target,sizeof(*l));
}
static int TurretUseEye(C1TUseCall*c,float eye[3]){
 if(c->saved.falling){
  GscSpatialNativeResult v={0};
  int ok;
  c->eye.kind=GSC_SPATIAL_GET_EYE;c->eye.receiver=c->saved.target.entity;c->eye.now_ms=c->now;
  ok=ActorEyeInvoke(NULL,&c->eye,&v,NULL,0,TurretUseCurrent,c);
  c->eye.kind=0;
  if(!ok||v.kind!=GSC_SPATIAL_RESULT_VECTOR||!TurretUseScope(c))return 0;
  memcpy(eye,v.vector,12);return 1;
 }
 return TurretTargetEye(&c->saved.target,c->now,TurretUseCurrent,c,eye)&&TurretUseScope(c);
}
static int TurretUseEyeCurrent(const C1TUseCall*c,const float eye[3]){
 return TurretUseScope(c)&&TurretTargetEyeCurrent(&c->saved.target,c->now,eye);
}
/* 22BCE..22CCE uses an independent point query with previous hit zero.
 * A nonzero collision is a positive use decision on this branch. */
static int TurretUseObstruction(C1TUseCall*c,const c1tpStaticPose_t*pose,const float eye[3]){
 const C1TUseFacts*v=&c->saved;
 cod1SpatialTraceQuery_t q={0},sent;
 float weapon[3],aim[3];
 int w=-1,a=-1,blocked=INT_MIN;
 if(pose->bones!=cod1TurretModel.skeleton.boneCount)return -1;
 for(unsigned i=0;i<pose->bones;i++){
  const char*name=cod1TurretModel.skeleton.boneName[i];
  if(!strcmp(name,"tag_weapon")){if(w>=0)return -1;w=(int)i;}
  if(!strcmp(name,"tag_aim")){if(a>=0)return -1;a=(int)i;}
 }
 if(w<0||a<0)return 0;
 if(!C1NSO_Transform(v->base,v->angles,pose->p[w],weapon)||
    !C1NSO_Transform(v->base,v->angles,pose->p[a],aim)||
    !C1TT_UseStart(weapon,aim,q.start)||!TurretUseEyeCurrent(c,eye))return -1;
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 memcpy(q.end,eye,12);q.passEntity[0]=(int)v->lease.entity.slot;q.passEntity[1]=(int)v->target.entity.slot;
 q.contentsMask=UINT32_C(0x00801003);sent=q;
 if(trap_Cod1SpatialPointSight(&sent,0,&blocked)!=COD1_SPATIAL_OK||blocked< -1||
    memcmp(&q,&sent,sizeof(q))||!TurretUseCurrent(c)||!TurretUseEyeCurrent(c,eye))return -1;
 return blocked!=0;
}
static int TurretUsePose(const C1TUseFacts*v,int now,c1tpStaticPose_t*pose){
 C1TRecord*r;
 C1TARecord clock;
 float phases[3],weights[3];
 if(!v->gunTree)return C1TP_StaticResource(&cod1TurretModel,v->controls,pose);
 if(!(r=TurretFind(&v->gun)))return 0;
 clock=cod1TurretAnimations[r-cod1Turrets];
 if(clock.treeSerial!=v->gunTree||clock.gunTick!=v->gunTick||
    !TurretGunOnly(&clock,r,now)||!TurretAnimationAdvance(&clock,now))return 0;
 for(unsigned i=0;i<3;i++){
  phases[i]=clock.gunNode[i].phase;weights[i]=clock.gunNode[i].currentWeight;
 }
 return TurretGunPose(v->controls,1,phases,weights,pose);
}
static int TurretUseDecide(C1TUseCall*c){
 const C1TUseFacts*v=&c->saved;
 const uint32_t*row=v->row.word;
 float last[2],eye[3],point[3],aim[2];
 c1tpStaticPose_t pose;
 c1tpWorldFlash_t flash;
 int decision;
 if(v->mount.mounted)return 1;
 if(v->occupant.epoch)return 0;
 if(!v->target.serial)return 1;
 memcpy(last,row+8,sizeof(last));
 decision=C1TT_UseProbe(v->flags,c->now,ActorThreatSigned(row[6]),!!(row[0]&255u),
     v->limit,v->actor,v->base,v->angles,v->enemy,last);
 if(decision==C1TT_USE_ACCEPT||decision==C1TT_USE_INVALID)return decision;
 /* A released weapon may still be waiting for its init task to stop
  * the tree. Sample a private copy without changing the gun clock. */
 if(!TurretUsePose(v,c->now,&pose)||!TurretUseEye(c,eye)||
    !TurretUseCurrent(c)||!TurretUseEyeCurrent(c,eye))return -1;
 if(decision==C1TT_USE_EYE){
  int hit;
  if(!C1TP_WorldFlash(&pose,v->base,v->angles,&flash))return -1;
  hit=C1TT_SentientAim(&v->config,v->state,flash.position,v->enemy,eye,v->angles,point,aim);
  if(hit)return hit;
 }
 return TurretUseObstruction(c,&pose,eye);
}
int G_Cod1TurretMountRequest(const GscEntityRef*actor,const GscEntityRef*gun,int now,
 int(*current)(void*),void*context,int*outResult){
 C1TUseCall c={0};
 int accepted,ok=0;
 if(!actor||!gun||!current||!outResult||!cod1EntityEpoch||cod1TurretMountBusyEpoch)return 0;
 c.actor=actor;c.gun=gun;c.out=outResult;c.now=now;c.frame=level.framenum;c.epoch=cod1EntityEpoch;
 c.current=current;c.context=context;
 cod1TurretMountBusyEpoch=c.epoch;
 if(!TurretUseRead(&c,&c.saved)||!TurretUseCurrent(&c))goto done;
 accepted=TurretUseDecide(&c);
 if(accepted<0||!TurretUseScope(&c))goto done;
 if(accepted)cod1Actors[c.saved.lease.actorIndex].turretMount.requestedGun=c.saved.gun;
 else memset(&cod1Actors[c.saved.lease.actorIndex].turretMount.requestedGun,0,sizeof(GscEntityRef));
 *outResult=accepted;ok=1;
done:
 if(cod1TurretMountBusyEpoch==c.epoch)cod1TurretMountBusyEpoch=0;
 return ok;
}
