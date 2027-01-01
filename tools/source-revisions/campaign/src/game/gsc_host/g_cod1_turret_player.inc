/* Player ownership of a placed gun or a factory rifle. The gun and the player
 * retain their existing entities. No Actor lease is assigned to a client. */
extern int G_Cod1GscPlacedGunEvent(const cod1ActorBankOwner_t*,const GscEntityRef*,int,int);
extern uint64_t G_Cod1TurretFactoryNavigation(const GscEntityRef*);

/* The factory owns the type-10 gun. This separate pose cache has no
 * bipod slot, Actor lease or animation tree. Match both lifetimes. */
static C1TRecord*TurretPlayerRifle(const GscEntityRef*ref,uint64_t serial){
 if(!serial||!ref||!G_Cod1EntitySameAllocation(ref))return NULL;
 for(unsigned i=0;i<C1T_CAPACITY;i++){
  C1TRecord*r=&cod1ScriptedModels[i].rifle;
  if(r->used&&r->playerSerial==serial&&ActorRefEqual(ref,&r->owner)&&
     r->modelIndex>0&&r->modelIndex==g_entities[ref->slot].s.modelindex)return r;
 }
 return NULL;
}
static C1TRecord*TurretPlayerGun(const GscEntityRef*ref){
 C1TRecord*r=TurretFind(ref);
 return r?r:TurretPlayerRifle(ref,G_Cod1TurretFactoryNavigation(ref));
}

static int TurretPlayerLife(const C1TPlayerKey*k){
 return k->life&&k->player.slot==0&&G_Cod1EntitySameAllocation(&k->player)&&
    G_Cod1PlayerLifetimeValue(&k->player).completion==k->life;
}
static int TurretPlayerOwnerCurrent(C1TRecord*r,int now,GscEntityRef*out){
 const C1TPlayerKey*k=&cod1TurretPlayer.seat;
 if(!r||!out||!r->used||now!=level.time||!cod1EntityReady||level.spawning||level.restarted||
    !TurretMapGunSelected()||!ActorRefEqual(&r->owner,&k->gun)||!ActorRefEqual(&r->actor,&k->player)||
    !G_Cod1EntitySameAllocation(&k->gun)||!TurretPlayerLife(k))return 0;
 *out=k->player;
 return 1;
}
static int TurretPlayerFree(const gentity_t*p){
 const gclient_t*c=p->client;
 return c&&p->health>0&&c->ps.stats[STAT_HEALTH]>0&&c->ps.pm_type==PM_NORMAL&&
    !(c->ps.pm_flags&(PMF_IGNORE_INPUT|PMF_LIMBO))&&!c->noclip&&
    c->sess.sessionTeam!=TEAM_SPECTATOR&&!p->active&&!p->melee&&!c->ps.viewlocked&&
    !c->ps.persistant[PERS_HWEAPON_USE]&&!(c->ps.stats[STAT_COD1_MODE]&COD1_VEHICLE_WEAPON);
}
/* Measure from the rear of the current emplacement. Player selection
 * checks range, view cone and line of sight separately. The saved position
 * also rules out teleporting or moving the emplacement after the key. */
static int TurretPlayerPosition(const C1TPlayerKey*k,const C1TRecord*r){
 const gentity_t*e=g_entities+k->gun.slot;
 const playerState_t*ps=&g_entities[k->player.slot].client->ps;
 float delta[3],axis[3],angles[3]={0},d,reach,width;
 if((!r->playerSerial&&((unsigned)r->placed.index>=C1TR_BIPOD_COUNT||!r->placed.weapon.script[0]))||
    memcmp(e->r.currentOrigin,k->base,12)||memcmp(e->r.currentAngles,k->angles,12))return 0;
 for(unsigned i=0;i<3;i++)
  if(!C1TT_Finite(k->base[i],1000000)||!C1TT_Finite(k->angles[i],3600)||
     !C1TT_Finite(ps->origin[i],1000000)||!C1TT_Finite(ps->viewangles[i],3600))return 0;
 reach=r->playerSerial?r->playerReach:cod1TurretPlayer.distance[r->placed.index];
 width=ps->maxs[0]-ps->mins[0];
 if(!(reach>0&&width>0&&width<reach))return 0;
 angles[1]=k->angles[1];AngleVectors(angles,axis,NULL,NULL);
 VectorSubtract(k->base,ps->origin,delta);
 d=DotProduct(delta,axis);
 return d>0&&d<=reach+width&&fabsf(delta[0]*axis[1]-delta[1]*axis[0])<=width&&
    fabsf(delta[2]-(r->playerSerial?0:ps->viewheight))<=reach;
}
static int TurretPlayerCanEnter(const C1TPlayerKey*k,const C1TRecord*r){
 const gentity_t*p=g_entities;
 const gentity_t*e=g_entities+k->gun.slot;
 if(cod1TurretPlayer.seat.life||r->actor.epoch||r->pendingStateNotify||r->handler!=12||
    (r->tracking.flags&3u)==2u||r->target.epoch||r->tracking.hasTarget||
    !C1TT_Config(&r->config)||!TurretPlayerLife(k)||!TurretPlayerFree(p)||
    !G_Cod1PlayerLinkReady(&k->player)||G_Cod1EntityLinkPlayerBound(&k->player)||
    p->r.ownerNum!=ENTITYNUM_NONE||e->r.ownerNum!=ENTITYNUM_NONE||
    p->client->ps.groundEntityNum==ENTITYNUM_NONE||p->client->ps.weaponstate!=WEAPON_READY||
    p->client->ps.weapon!=k->heldWeapon||p->client->ps.grenadeTimeLeft>0||p->client->ps.weaponDelay>0||
    (p->client->ps.stats[STAT_COD1_MODE]&COD1_TURRET_WEAPON)||
    memcmp(k->origin,p->client->ps.origin,12))return 0;
 return TurretPlayerPosition(k,r);
}
/* The feet of a bipod can be inside the parapet. Trace to the sight on
 * the same prepared pose used for the gun. Player input may precede the
 * current frame's turret update, so the last completed pose is valid. */
int G_Cod1TurretUsePoint(const GscEntityRef*target,float out[3]){
 C1TRModel tags;const C1TRecord*r;const gentity_t*e;
 if(!target||!out||!ActorGoalBuffers(target,sizeof(*target),out,12,NULL,0)||
    !(r=TurretPlayerGun(target))||
    (r->poseTick!=level.time&&r->poseTick!=level.previousTime))return 0;
 if(r->playerSerial){
  if(r->playerAim<0||(unsigned)r->playerAim>=r->pose.bones||r->pose.bones>C1MR_BONES_MAX)return 0;
  tags.aim=r->playerAim;
 }else if(!r->placed.weapon.script[0]||cod1TurretResourceEpoch!=target->epoch||
          !C1TR_Model(&cod1TurretModel,&tags)||tags.bones!=r->pose.bones)return 0;
 e=&g_entities[target->slot];
 return e->s.cod1TurretTick==r->poseTick&&e->s.modelindex==r->modelIndex&&
        C1NSO_Transform(e->r.currentOrigin,e->r.currentAngles,r->pose.p[tags.aim],out);
}
int G_Cod1TurretUseKey(const GscEntityRef*player,const GscEntityRef*target,int post){
 C1TPlayerKey k={0};
 C1TRecord*r;
 unsigned mask;
 if(!player||player->slot||(unsigned)post>1||!cod1EntityReady||level.spawning||level.restarted||
    level.time<0||level.framenum<0||level.framenum==INT_MAX||!TurretMapGunSelected()||
    cod1TurretPlayer.busy||cod1TurretFrameBusyEpoch||cod1TurretShotBusyEpoch||
    !G_Cod1EntitySameAllocation(player)||!g_entities->client)return 0;
 if(target){
  if(!(r=TurretPlayerGun(target))||
     (!r->playerSerial&&(!G_Cod1TurretNavigationMask(target,&mask)||!(mask&0x200000u))))return 0;
  k.player=*player;k.gun=*target;k.heldWeapon=g_entities->client->ps.weapon;
  k.life=G_Cod1PlayerLifetimeValue(player).completion;
  VectorCopy(g_entities->client->ps.origin,k.origin);
  VectorCopy(g_entities[target->slot].r.currentOrigin,k.base);
  VectorCopy(g_entities[target->slot].r.currentAngles,k.angles);
  if(!TurretPlayerCanEnter(&k,r))return 0;
 }else{
  GscEntityRef owner;
  k=cod1TurretPlayer.seat;
  if(!k.life||!(r=TurretPlayerGun(&k.gun))||!TurretPlayerOwnerCurrent(r,level.time,&owner)||
     !ActorRefEqual(player,&owner))return 0;
  k.leave=1;
 }
 if(post){
  if(cod1TurretPlayer.pending.life&&cod1TurretPlayer.pending.frame>=level.framenum-1)return 0;
  k.frame=level.framenum;k.tick=level.time;
  cod1TurretPlayer.pending=k;
 }
 return 1;
}

static int TurretPlayerAttached(C1TRecord*r){
 const C1TPlayerKey*k=&cod1TurretPlayer.seat;
 GscEntityRef owner;
 const gentity_t*p=g_entities;
 return TurretPlayerOwnerCurrent(r,level.time,&owner)&&TurretPlayerFree(p)&&
    (p->client->ps.stats[STAT_COD1_MODE]&COD1_TURRET_WEAPON)&&
    p->client->ps.weapon==k->heldWeapon&&
    p->r.ownerNum==(int)k->gun.slot&&g_entities[k->gun.slot].r.ownerNum==(int)owner.slot&&
    p->client->ps.viewlocked_entNum==(int)k->gun.slot&&
    !G_Cod1EntityLinkPlayerBound(&owner)&&TurretPlayerPosition(k,r);
}
int G_Cod1TurretPlayerView(const GscEntityRef*player,float center[3],float minimum[2],float maximum[2]){
 const C1TPlayerKey*k=&cod1TurretPlayer.seat;
 C1TRecord*r;
 if(!k->life||!player||!center||!minimum||!maximum||!ActorRefEqual(player,&k->player)||
    !(r=TurretPlayerGun(&k->gun))||!TurretPlayerAttached(r)||!C1TT_Config(&r->config)||
    !ActorGoalBuffers(player,sizeof(*player),center,12,NULL,0)||
    !ActorGoalBuffers(player,sizeof(*player),minimum,8,NULL,0)||
    !ActorGoalBuffers(player,sizeof(*player),maximum,8,NULL,0)||
    ActorOverlap(center,12,minimum,8)||ActorOverlap(center,12,maximum,8)||
    ActorOverlap(minimum,8,maximum,8))return 0;
 VectorCopy(k->angles,center);
 minimum[0]=r->config.minPitch;minimum[1]=r->config.minYaw;
 maximum[0]=r->config.maxPitch;maximum[1]=r->config.maxYaw;
 return 1;
}
/* This query runs with the factory locked. Its caller owns the live
 * factory record and supplies the checked serial across the callback. */
int G_Cod1ScriptedTurretOccupant(const GscEntityRef*ref,uint64_t serial,GscEntityRef*out){
 const C1TPlayerKey*k=&cod1TurretPlayer.seat;
 C1TRecord*r;
 if(!ref||!out||!serial||!G_Cod1EntitySameAllocation(ref))return 0;
 r=TurretPlayerRifle(ref,serial);
 if(!k->life||!ActorRefEqual(&k->gun,ref)){
  if(r&&r->actor.epoch)return 0;
  memset(out,0,sizeof(*out));
  return 1;
 }
 return r&&TurretPlayerOwnerCurrent(r,level.time,out)&&
        g_entities->r.ownerNum==(int)ref->slot&&g_entities[ref->slot].r.ownerNum==(int)out->slot;
}
static void TurretPlayerDetach(const C1TPlayerKey*k){
 gentity_t*p=g_entities;
 if(G_Cod1EntitySameAllocation(&k->gun)&&g_entities[k->gun.slot].r.ownerNum==(int)k->player.slot)
  g_entities[k->gun.slot].r.ownerNum=ENTITYNUM_NONE;
 if(TurretPlayerLife(k)){
  playerState_t*ps=&p->client->ps;
  if(p->r.ownerNum==(int)k->gun.slot)p->r.ownerNum=ENTITYNUM_NONE;
  if(ps->viewlocked_entNum==(int)k->gun.slot)ps->viewlocked_entNum=ENTITYNUM_NONE;
  ps->stats[STAT_COD1_MODE]&=~COD1_TURRET_WEAPON;
 }
 memset(&cod1TurretPlayer.seat,0,sizeof(cod1TurretPlayer.seat));
}

/* Allocation cleanup does not issue gameplay callbacks. In particular
 * the next entity in either slot cannot inherit a pending use or a lock. */
static void TurretPlayerRetire(const GscEntityRef*ref){
 C1TPlayerKey*k=&cod1TurretPlayer.pending;
 if(k->life&&(ActorRefEqual(ref,&k->gun)||ActorRefEqual(ref,&k->player)))
  memset(k,0,sizeof(*k));
 k=&cod1TurretPlayer.seat;
 if(k->life&&(ActorRefEqual(ref,&k->gun)||ActorRefEqual(ref,&k->player))){
  C1TRecord*r=TurretPlayerGun(&k->gun);
  if(r&&ActorRefEqual(&r->actor,&k->player))memset(&r->actor,0,sizeof(r->actor));
  TurretPlayerDetach(k);
 }
}

static int TurretPlayerKey(C1TRecord*r){
 C1TPlayerKey k=cod1TurretPlayer.pending,seat=cod1TurretPlayer.seat;
 int pressed=k.life&&ActorRefEqual(&k.gun,&r->owner)&&level.framenum>k.frame;
 int leave=0,ok;
 if(pressed){
  memset(&cod1TurretPlayer.pending,0,sizeof(k));
  pressed=k.frame==level.framenum-1&&k.tick==level.previousTime&&k.tick<level.time;
 }
 if(seat.life&&ActorRefEqual(&seat.gun,&r->owner)){
  if(!ActorRefEqual(&r->actor,&seat.player))return 0;
  leave=pressed&&k.leave&&k.life==seat.life&&ActorRefEqual(&k.player,&seat.player);
  if(!leave&&TurretPlayerAttached(r))return 1;
  k=seat;
  memset(&r->actor,0,sizeof(r->actor));
  TurretPlayerDetach(&k);
  leave=1;
 }else{
  playerState_t*ps;
  if(!pressed||k.leave||!TurretPlayerCanEnter(&k,r))return 1;
  ps=&g_entities->client->ps;
  cod1TurretPlayer.seat=k;
  cod1TurretPlayer.nextShot=level.time;
  r->actor=k.player;
  g_entities[k.gun.slot].r.ownerNum=(int)k.player.slot;
  g_entities->r.ownerNum=ps->viewlocked_entNum=(int)k.gun.slot;
  ps->stats[STAT_COD1_MODE]|=COD1_TURRET_WEAPON;
 }
 /* Dispatch after committing both sides. A woken script may immediately
  * query getTurretOwner. Re-read the same allocation after the callback. */
 cod1TurretPlayer.busy=1;
 ok=G_Cod1GscPlacedGunEvent(&cod1GenericMapOwner,&k.gun,level.time,1);
 if(ok&&!leave&&TurretPlayerGun(&k.gun)==r&&TurretPlayerAttached(r)){
  char command[192];
  Com_sprintf(command,sizeof(command),"cod1turretview %u %.8g %.8g %.8g %.8g %.8g %.8g",
    k.gun.slot,k.angles[0],k.angles[1],r->config.minPitch,r->config.maxPitch,r->config.minYaw,r->config.maxYaw);
  trap_SendServerCommand((int)k.player.slot,command);
  ok=TurretPlayerGun(&k.gun)==r&&TurretPlayerAttached(r);
 }
 if(cod1EntityEpoch==k.gun.epoch)cod1TurretPlayer.busy=0;
 if(!ok||TurretPlayerGun(&k.gun)!=r)return 0;
 if(g_debugMove.integer>1)
  G_Printf("[turret] player %s gun=%u tick=%d\n",leave?"exit":"enter",k.gun.slot,level.time);
 return leave?!r->actor.epoch:ActorRefEqual(&r->actor,&k.player);
}
/* Finish both sides and notify outside the factory's sampled turn. */
static int TurretRifleKey(const GscEntityRef*ref){
 const C1TPlayerKey*k=&cod1TurretPlayer.pending,*seat=&cod1TurretPlayer.seat;
 C1TRecord*r;
 if((!k->life||!ActorRefEqual(&k->gun,ref))&&
    (!seat->life||!ActorRefEqual(&seat->gun,ref)))return 1;
 r=TurretPlayerRifle(ref,G_Cod1TurretFactoryNavigation(ref));
 return r&&TurretPlayerKey(r);
}
/* Control is relative to the locked gun base. An arc crossing 180 must
 * choose the short turn before applying the map's asymmetric limits. */
static int TurretPlayerAim(C1TRecord*r,c1ttState_t*s){
 const C1TPlayerKey*k=&cod1TurretPlayer.seat;
 float p,y;
 if(!TurretPlayerAttached(r)||!C1TT_Config(&r->config))return 0;
 p=C1TT_AngleSubtract(g_entities->client->ps.viewangles[0],k->angles[0]);
 y=C1TT_AngleSubtract(g_entities->client->ps.viewangles[1],k->angles[1]);
 s->pitch=p<r->config.minPitch?r->config.minPitch:p>r->config.maxPitch?r->config.maxPitch:p;
 s->yaw=y<r->config.minYaw?r->config.minYaw:y>r->config.maxYaw?r->config.maxYaw:y;
 s->pitchCorrection=0;
 return C1TT_State(s);
}

extern int G_Cod1TurretPlayerRay(const GscEntityRef*,const GscEntityRef*,
 const vec3_t,const vec3_t,const vec3_t,int,int);

/* Reuse the gun's muzzle, event serial, sound tail and WeaponDef interval.
 * A human attack has no AI target correction. The usual player trace owns
 * penetration, trigger contacts, location damage and the kill credit. */
static int TurretPlayerFire(C1TRecord*r){
 const C1TPlayerKey k=cod1TurretPlayer.seat;
 const int now=level.time,delay=r->placed.weapon.fireMs;
 C1TSRecord*state=cod1TurretShots+(r-cod1Turrets);
 C1TSRecord before=*state;
 c1tsPlan_t plan;
 float angles[3],basis[3][3],axes[3][3],up[3],zero[3]={0};
 c1tpWorldFlash_t flash=r->flash;
 GscEntityRef event={0};
 gentity_t*shot;
 int ok=0;
 if(!k.life||!ActorRefEqual(&k.gun,&r->owner))return 1;
 if(!TurretPlayerAttached(r)||cod1TurretShotBusyEpoch||cod1TurretShotEpoch!=k.gun.epoch||
    !before.used||!ActorRefEqual(&before.owner,&r->owner)||before.lastFrame!=now||
    r->poseTick!=now||delay<=0||delay>10000||now>INT_MAX-delay)return 0;
 if(now<cod1TurretPlayer.nextShot||!(g_entities->client->pers.cmd.buttons&BUTTON_ATTACK))return 1;
 VectorCopy(k.angles,angles);
 angles[0]+=r->controls[0]+r->controls[2];angles[1]+=r->controls[1];
 C1TM_Axes(angles,basis);
 for(int j=0;j<3;j++)basis[1][j]=-basis[1][j];
 if(before.serial>=INT_MAX||!C1TP_Axis(r->pose.q[r->pose.flash],axes)||
    !C1NSO_Transform(zero,k.angles,axes[2],up)||
    !C1TS_Plan(basis,flash.position,zero,0,0,0,&cod1TurretShotRandom,&plan))return 0;
 cod1TurretShotBusyEpoch=k.gun.epoch;
 shot=TurretShotAllocate(flash.position,&event);
 if(!shot||now!=level.time||r!=TurretFind(&k.gun)||!TurretPlayerAttached(r)||
    memcmp(state,&before,sizeof(before))||memcmp(&flash,&r->flash,sizeof(flash))){
  TurretShotDrop(&event);
  goto done;
 }
 /* Consume the shot once, before a hit can wake a script. */
 cod1TurretPlayer.nextShot=now+delay;
 cod1TurretShotRandom=plan.random;
 state->serial++;state->loopRemaining=3*delay;
 g_entities[k.gun.slot].s.loopSound=1;
 TurretShotPacket(shot,state,now,C1TS_EVENT_SHOT,flash.position,flash.forward,up);
 shot->s.otherEntityNum2=(int)k.player.slot;
 ok=G_Cod1TurretPlayerRay(&k.player,&k.gun,flash.position,plan.end,plan.forward,before.rifle,before.damage);
 if(!G_Cod1EntitySameAllocation(&event)||now!=level.time||r!=TurretFind(&k.gun))ok=0;
 else trap_LinkEntity(shot);
done:
 if(cod1TurretShotBusyEpoch==k.gun.epoch)cod1TurretShotBusyEpoch=0;
 return ok;
}
