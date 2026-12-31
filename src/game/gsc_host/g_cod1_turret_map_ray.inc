/* 33370 -> 20A20 -> 205B0 -> 48B70 -> 48BD0.
 * A placed gun supplies the physical muzzle and first exclusion. The
 * occupant, or the gun itself if vacant, owns the ray. Keep a single list
 * in trace order, including contacts which consume no health. */
extern int G_Cod1MapDroppedWeapon(const GscEntityRef*);
typedef struct {
 const C1ActorBulletStrike*actor;
 int player;
 GscTurretRayHit hit;
} C1TMapHit;
static int TurretRayCurrent(void*ctx){
 C1TSTicket*t=ctx;
 return TurretShotTicketCurrent(t,1)&&((t->factory||t->placedVacant)?
    TurretUnmannedFiring(&t->request.entity,t->attackerTeam):
    (TurretMapGunSelected()&&ActorMapMountedPhysical(&t->lease)));
}
static int TurretRayTargets(const C1ActorBulletContact*v,C1TMapHit*contacts,
 GscTurretRayHit*events,unsigned*total,unsigned*count){
 unsigned i=0,n=0,m=0;
 int player=!!v->damage;
 if(v->strikes>GSC_TURRET_RAY_LIMIT||(unsigned)v->allies>GSC_TURRET_RAY_LIMIT||
    (player&&!v->player.serial)||(v->hull.damage&&!v->hull.serial)||
    v->strikes+v->allies+!!v->player.serial+!!v->hull.serial>GSC_TURRET_RAY_LIMIT)return 0;
 while(i<v->strikes||player){
  C1TMapHit*p=contacts+n++;
  if(player&&(i==v->strikes||v->struck[i].afterPlayer)){
   player=0;p->player=1;p->hit.victim=v->player.entity;
   if(!(v->flags&FL_GODMODE)){
    p->hit.take=v->damage;p->hit.killed=v->after.remaining<=0;
   }
  }else{
   const C1ActorBulletStrike*h=v->struck+i++;
   if(!!h->afterPlayer!=(!player&&v->damage>0))return 0;
   p->actor=h;p->hit.victim=h->victim.entity;p->hit.take=h->plan.take;
    p->hit.segment=h->segment;
   p->hit.killed=h->plan.take&&h->plan.after<=0;
   if(h->gunPain.stop)p->hit.release=h->gunPain.gun;
  }
 }
 if(v->hull.damage){
  C1TMapHit*p=contacts+n++;
  p->hit.victim=v->hull.owner;p->hit.take=v->hull.damage;p->hit.killed=v->hull.after<=0;
 }
 for(i=0;i<n;++i){
  if(contacts[i].hit.take<0||(!contacts[i].hit.take&&contacts[i].hit.release.epoch))return 0;
  if(contacts[i].hit.take)events[m++]=contacts[i].hit;
 }
 *total=n;*count=m;return 1;
}
/* A lethal hit can spawn the selected weapon. Only adopt that exact
 * new allocation. An unrelated relink or replacement remains a fault. */
static int TurretRayDrop(C1TSTicket*t,const GscEntityRef*d){
 if(!d->epoch)return 1;
 if(d->epoch!=t->epoch||!d->slot||d->slot>=ENTITYNUM_WORLD||
    !G_Cod1EntitySameAllocation(d)||!G_Cod1MapDroppedWeapon(d))return 0;
 if(d->slot==(unsigned)t->sceneCount){
  if(t->sceneCount>=MAX_GENTITIES||level.num_entities!=t->sceneCount+1)return 0;
  ++t->sceneCount;
 }else if(d->slot>=(unsigned)t->sceneCount||t->scene[d->slot].inuse||
          level.num_entities!=t->sceneCount)return 0;
 TurretShotSceneRow(d->slot,t->scene+d->slot);
 return t->scene[d->slot].inuse&&t->scene[d->slot].generation==d->generation;
}
static int TurretRayApply(C1TSTicket*t,const C1ActorBulletContact*v,const C1TMapHit*p){
 const GscEntityRef*source=(t->factory||t->placedVacant)?&t->request.entity:&t->lease.entity,*victim=&p->hit.victim;
 int ok,armed=0,take=p->hit.take,killed=p->hit.killed;
 if(!TurretRayCurrent(t))return 0;
 if(take){
  if(G_Cod1NativeTurretHitBegin(victim,source)!=1)return 0;
  armed=TurretRayCurrent(t)&&G_Cod1NativeTurretHitArm();
  if(!armed){(void)G_Cod1NativeTurretHitEnd();return 0;}
 }
 if(p->actor)ok=ActorBulletStrikeCommit(p->actor);
 else if(p->player){
  ok=ActorBulletPlayerCurrent(v)&&G_Cod1PlayerLifetimeOwnsSentient(victim,v->player.serial);
  if(ok){
   int applied=ActorPlayerImpactApply(v);
   ok=applied==!!take;
   if(ok&&applied&&killed){
    ActorBulletPlayerDie(v,source);
    /* A following hit on the same ray sees the newly linked corpse. */
    if(!G_Cod1EntitySameAllocation(victim))ok=0;
    else TurretShotSceneRow(victim->slot,t->scene+victim->slot);
   }
  }
 }else{
  ok=G_Cod1VehicleBulletCurrent(&v->hull);
  if(ok){
   g_entities[victim->slot].health=v->hull.after;
   if(killed)ok=G_Cod1VehicleAfterDeath(victim);
  }
 }
 if(armed){
  if(ok)ok=G_Cod1NativeTurretHitActor(victim,source,take,killed,
                                      p->hit.release.epoch?&p->hit.release:NULL);
  if(!G_Cod1NativeTurretHitEnd())ok=0;
 }
 return ok;
}
static int TurretShotMapRay(C1TSTicket*t,const c1tsPlan_t*plan,C1TSRecord*next,trace_t*tr,int*stage){
 c1tsPlan_t committed=*plan;
 const int unmanned=t->factory||t->placedVacant;
 const GscEntityRef*source=unmanned?&t->request.entity:&t->lease.entity;
 C1ActorRay ray={*source,t->lease,1,TurretRayCurrent,t,
   {*source,t->request.now_ms,NULL,TurretRayCurrent,t,&committed.random.crt,C1TB_Draw},unmanned};
 C1ActorBulletContact v={0};
 C1TMapHit contacts[GSC_TURRET_RAY_LIMIT]={0};
 GscTurretRayHit events[GSC_TURRET_RAY_LIMIT]={0};
 cod1LocationTraceRequest_t q;
 unsigned total,count;
 *stage=20;
 if(!TurretRayCurrent(t)||t->state.damage<=0||t->state.rifle!=1)return 0;
 C1B14TraceRequest(&q,(int)t->request.entity.slot,t->state.rifle,t->gun.flash.position,plan->end);
 if(!ActorBulletRay(&ray,&v,&q,tr,plan->forward,t->attackerTeam,t->state.rifle,t->state.damage,stage))return 0;
 *stage=21;
 if(!TurretRayCurrent(t)||!ActorBulletContactCurrent(&v)||
    !TurretRayTargets(&v,contacts,events,&total,&count)||
    (count&&!G_Cod1NativeTurretRay(source,events,count))||
    !TurretRayCurrent(t)||!ActorBulletContactCurrent(&v))return 0;
 *stage=22;
 if(v.damage&&v.after.remaining<=0&&!(v.flags&FL_GODMODE)){
  if(!ActorPlayerDeathOwned(&v,source,t->request.now_ms,TurretRayCurrent,t,NULL,NULL)||
     !TurretRayDrop(t,&v.dropped)||!TurretRayCurrent(t)||!ActorBulletContactCurrent(&v))return 0;
 }
 /* All traces and the Session reservation have succeeded. Consume
  * the shot exactly once before physical damage and A8 publication. */
 TurretShotAdvance(t,&committed,next);
 t->state=*next;t->random=committed.random;t->gun.tracking.flags=plan->nativeFlags;
 for(unsigned i=0;i<total;++i){
  *stage=30+(int)i;
  if(!TurretRayApply(t,&v,contacts+i))return 0;
 }
 t->brush=v.brush;
 t->hasVictim=tr->fraction<1&&tr->entityNum!=ENTITYNUM_WORLD&&!v.hull.serial&&!v.brush.owner.epoch;
 return 1;
}
