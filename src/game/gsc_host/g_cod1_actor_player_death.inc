#include "../g_cod1_gsc_combat.h"
#include "g_cod1_actor_bullet.h"
#include "../g_cod1_world_shot.h"
/* GAME 184F0, 18600, 186B0. The admitted victim is the current unattached
 * (PM_NORMAL) local player. The weapon and ammo are read from that life,
 * and the registered drop uses the same map queue as Actor DropWeapon. */
int G_Cod1MapDropsReady(uint64_t,int);
int G_Cod1GscNativeCampaignActive(void);
static int ActorPlayerTicketCurrent(const GscCombatEventTicket*q,const C1ActorBulletContact*v,int now){
 const GscEntityRef*attacker=&q->attacker.entity;
 return level.time==now&&q->tracked&&!q->owner.slot&&q->ownerAddress==g_entities&&
  q->attacker.kind==GSC_EVENT_ENTITY&&attacker->slot&&attacker->slot<ENTITYNUM_WORLD&&
  attacker->epoch==q->owner.epoch&&q->attackerAddress==g_entities+attacker->slot&&
  G_Cod1GscTestCombatCurrent(q)&&G_Cod1EntitySameAllocation(attacker)&&
  ActorRefEqual(&q->owner,&v->player.entity)&&v->player.kind==COD1_ACTOR_LEASE_PLAYER&&
  G_Cod1PlayerLifetimeOwnsSentient(&q->owner,v->player.serial)&&
  g_entities[0].s.eType==ET_PLAYER&&ActorBulletContactCurrent(v);
}
static int ActorRadialCurrent(const GscCombatEventTicket*q,const C1ActorBulletContact*v,int now){
 return ActorPlayerTicketCurrent(q,v,now)&&g_entities[0].enemy==q->attackerAddress&&
        v->health<=0&&!(v->flags&FL_GODMODE);
}
/* The caller retains the player lease and resolves the source. A WORLD
 * shooter is the reserved map object, never an allocated EntityRef. */
static int ActorPlayerDeathLaunch(C1ActorBulletContact*v,const gentity_t*shooter,int now,
 int(*guard)(void*),void*ctx,const GscCombatEventTicket*ticket,const cod1WorldShot_t*shot){
 const gentity_t*t=g_entities+v->player.entity.slot;
 const playerState_t*ps=&v->client->ps;
 float x,y,angle;
 int wp,ammo;
 if(!t->r.linked||t->r.bmodel||t->r.contents!=CONTENTS_BODY||
    now!=level.time||now<0||now>INT_MAX-1700||ps->pm_type!=PM_NORMAL||
    ps->persistant[PERS_HWEAPON_USE]||(ps->eFlags&EF_MG42_ACTIVE))return 0;
 x=(float)((double)shooter->r.currentOrigin[0]-t->r.currentOrigin[0]);
 y=(float)((double)shooter->r.currentOrigin[1]-t->r.currentOrigin[1]);
 if(!isfinite(x)||!isfinite(y)||!isfinite(t->r.currentAngles[YAW]))return 0;
 angle=x||y?(float)(atan2((double)y,(double)x)*180.0/3.1415927410125732):0;
 if(angle<0)angle=(float)((double)angle+360.0);
 v->deadYaw=(int)angle;
 if(trap_PointContents(t->r.currentOrigin,-1)&CONTENTS_NODROP)return 1;
 wp=ps->weaponstate==WEAPON_DROPPING?v->client->pers.cmd.weapon:t->s.weapon;
 if(wp==WP_NONE)return 1;
 if(wp<1||wp>=WP_NUM_WEAPONS)return 0;
 if(!COM_BitCheck(v->client->ps.weapons,wp))return 1;
 ammo=BG_PlayerAmmoIndex(ps,wp);
 if(ammo<0||ammo>=(int)(sizeof(ps->ammo)/sizeof(*ps->ammo)))return 0;
 if(!ps->ammo[ammo])return 1;
 {
  cod1DroppedItemRequest_t q={0};
  GscEntityRef item={0};
  char error[128]={0};
  float yaw;
  q.cwIndex=CW_WeaponRoot(wp);
  if(q.cwIndex<0||!CW_Get(q.cwIndex)||!G_Cod1MapDropsReady(v->player.entity.epoch,now)||
     !(guard?(guard(ctx)==1&&ActorBulletContactCurrent(v)):
       shot?(C1WSPost(shot,SH_CHECK,NULL,0)&&ActorBulletContactCurrent(v)):
       v->health>0?ActorPlayerTicketCurrent(ticket,v,now):ActorRadialCurrent(ticket,v,now)))return 0;
  memcpy(q.origin,t->r.currentOrigin,12);
  q.origin[2]=(float)(((double)t->r.maxs[2]-t->r.mins[2])*.5+q.origin[2]);
  yaw=(float)((double)t->r.currentAngles[YAW]*0.01745329238474369f);
  q.velocity[0]=(float)((double)(float)cos(yaw)*150.0);
  q.velocity[1]=(float)((double)(float)sin(yaw)*150.0);
  q.velocity[2]=(float)(((double)rand()/32768.0*2.0-1.0)*50.0+200.0);
  if(!G_Cod1DroppedItemSpawn(&q,&item,error,sizeof(error))){
   G_Printf("[player death] weapon drop refused wp=%d index=%d reason=%s\n",wp,q.cwIndex,error);
   return 0;
  }
  v->dropped=item;
 }
 return 1;
}
static int ActorPlayerDeathOwned(C1ActorBulletContact*v,const GscEntityRef*attacker,int now,
 int(*guard)(void*),void*ctx,const GscCombatEventTicket*ticket,const cod1WorldShot_t*shot){
 if(!v->player.serial||v->player.entity.slot||!v->client||v->client!=level.clients)return 0;
 if(shot){
  if(attacker||guard||ticket||!C1WSPost(shot,SH_CHECK,NULL,0)||shot->request->now_ms!=now||
     shot->request->epoch!=v->player.entity.epoch||!ActorBulletContactCurrent(v))return 0;
  if(shot->request->vehicle.epoch){
   attacker=&shot->request->vehicle;
   if(!shot->request->program||!attacker->slot||attacker->slot>=ENTITYNUM_WORLD||
      attacker->epoch!=v->player.entity.epoch||!G_Cod1EntitySameAllocation(attacker))return 0;
  }
 }else if(!attacker||attacker->slot>=ENTITYNUM_WORLD||
           (guard&&(ticket||guard(ctx)!=1||!ActorBulletContactCurrent(v))))return 0;
 return ActorPlayerDeathLaunch(v,g_entities+(attacker?attacker->slot:ENTITYNUM_WORLD),
  now,guard,ctx,ticket,shot);
}
static int ActorPlayerDeathLook(void*ctx){return ActorLookFence((C1ALCall*)ctx);}
static int ActorPlayerDeathPrepare(C1ActorBulletContact*v,const GscEntityRef*attacker,int now,
 C1ALCall*c,const GscCombatEventTicket*ticket,const cod1WorldShot_t*shot){
 return ActorPlayerDeathOwned(v,attacker,now,c?ActorPlayerDeathLook:NULL,c,ticket,shot);
}
static int ActorBulletPlayerDeath(C1ALCall*c,C1ActorBulletContact*v){
 if(!v->damage||v->after.remaining>0||(v->flags&FL_GODMODE))return 1;
 return ActorPlayerDeathPrepare(v,&c->entity,c->now,c,NULL,NULL);
}
static void ActorBulletPlayerDie(const C1ActorBulletContact*v,const GscEntityRef*attacker){
 gentity_t*t=g_entities+v->player.entity.slot;
 gclient_t*client=v->client;
 t->flags|=FL_NO_KNOCKBACK;
 t->enemy=g_entities+(attacker?attacker->slot:ENTITYNUM_WORLD);
 t->takedamage=qtrue;
 t->r.contents=CONTENTS_CORPSE;
 t->s.weapon=WP_NONE;
 t->r.currentAngles[PITCH]=t->r.currentAngles[ROLL]=0;
 t->r.maxs[2]=16.0f;
 client->ps.pm_type=PM_DEAD;
 client->ps.stats[STAT_DEAD_YAW]=v->deadYaw;
 memcpy(client->ps.viewangles,t->r.currentAngles,12);
 client->respawnTime=level.time+1700;
 G_AddEvent(t,EV_DEATH1,0);
 t->die=NULL;
 trap_LinkEntity(t);
 if(g_debugMove.integer)G_Printf("[player death] tick=%d attacker=%u hp=%d yaw=%d drop=%u respawn=%d\n",
   level.time,attacker?attacker->slot:ENTITYNUM_WORLD,t->health,v->deadYaw,v->dropped.slot,client->respawnTime);
}

/* The player path of a script shot has no Actor look request and no
 * player weapon ticket. Retain the struck life through both callbacks. */
static int ActorPlayerImpactApply(const C1ActorBulletContact*);
typedef struct {const cod1WorldShot_t *shot;C1ActorBulletContact *hit;} C1WorldPlayer;
static int ActorWorldPlayerCurrent(void *opaque){
 const C1WorldPlayer*b=opaque;
 const C1ActorBulletContact*v=b->hit;
 return b->shot->current(b->shot->user)==1&&v->player.serial&&!v->player.entity.slot&&
    G_Cod1PlayerLifetimeOwnsSentient(&v->player.entity,v->player.serial)&&
    G_Cod1EntitySameAllocation(&v->player.entity)&&ActorBulletContactCurrent(v);
}
static int ActorWorldPlayerCommit(const cod1WorldShot_t*shot,C1ActorBulletContact*v){
 C1WorldPlayer guard={shot,v};
 cod1WorldShot_t scoped=*shot;
 int death=v->after.remaining<=0&&!(v->flags&FL_GODMODE);
 scoped.current=ActorWorldPlayerCurrent;scoped.user=&guard;
 if(!v->damage||!C1WSPost(&scoped,SH_CHECK,NULL,0))return 0;
 if(death&&(!ActorPlayerDeathPrepare(v,NULL,level.time,NULL,NULL,&scoped)||
            !C1WSPost(&scoped,SH_CHECK,NULL,0)))return 0;
 if(!ActorPlayerImpactApply(v))return (v->flags&FL_GODMODE)!=0;
 /* Update only the expected fields changed by the callback-free commit. */
 v->before=v->client->ps;v->blood=v->after.feedback;v->health=v->after.remaining;
 if(!C1WSPost(&scoped,SH_DAMAGE,&v->player.entity,v->damage)||!ActorWorldPlayerCurrent(&guard))return 0;
 if(death){
  if(!C1WSPost(&scoped,SH_DEATH,&v->player.entity,0)||!ActorWorldPlayerCurrent(&guard))return 0;
  ActorBulletPlayerDie(v,shot->request->vehicle.epoch?&shot->request->vehicle:NULL);
 }
 return C1WSPost(shot,SH_CHECK,NULL,0);
}

/* The player form of DoDamage has its own live VM statement. In particular
 * it must not start a second world-shot notification or use vehicle scaling.
 * Keep both the local player life and the requesting statement across drops
 * and delivery. A second tick of a scripted burst may reach the dead player. */
typedef struct {
 const GscDamageRequest *request;
 GscDamageGate gate;
 uintptr_t token;
 GscDamageFence current;
 void *context;
 C1ActorBulletContact *hit;
} C1PlayerScriptHit;
static int ActorScriptPlayerCurrent(void *opaque){
 const C1PlayerScriptHit *b=opaque;
 const C1ActorBulletContact *v=b->hit;
 return level.time==b->request->now_ms&&b->current(b->context)==1&&
        G_Cod1EntitySameAllocation(&b->request->owner)&&
        (!v->player.serial||(ActorRefEqual(&b->request->owner,&v->player.entity)&&
         G_Cod1PlayerLifetimeOwnsSentient(&v->player.entity,v->player.serial)&&ActorBulletContactCurrent(v)));
}
static int ActorScriptPlayerCheck(void *opaque){
 C1PlayerScriptHit *b=opaque;
 return b->gate(b->token,b->request,DD_CHECK,0,ActorScriptPlayerCurrent,b)==1&&ActorScriptPlayerCurrent(b);
}
int G_Cod1ScriptPlayerDamage(const GscDamageRequest *q,GscDamageGate gate,uintptr_t token,
                             GscDamageFence current,void *context){
 C1ActorBulletContact v={0};
 C1PlayerScriptHit b={q,gate,token,current,context,&v};
 C1ScriptDamage plan;
 gentity_t *p=g_entities;
 int death;
 if(!q||!gate||!token||!current||!context||q->owner.slot||!q->owner.epoch||!q->owner.generation||
    !G_Cod1GscNativeCampaignActive()||!ActorScriptPlayerCheck(&b)||!p->client||p->client!=level.clients)return 0;
 if(!p->takedamage||p->client->noclip||(p->health<=0&&p->client->ps.pm_type==PM_DEAD))
    return gate(token,q,DD_IGNORED,0,ActorScriptPlayerCurrent,&b)==1;
 if(!ActorPlayerContactCapture(q->owner.epoch,&v,0)||!ActorScriptPlayerCurrent(&b)||
    !SDPlan(SD_PLAYER,q->amount,v.before.origin,q->point,v.health,1,1,NULL,&plan)||
    !ActorPlayerImpactDamage(&v,plan.direction,plan.take,!plan.hasDirection))return 0;
 death=v.after.remaining<=0&&!(v.flags&FL_GODMODE);
 if(death&&!ActorPlayerDeathLaunch(&v,g_entities+ENTITYNUM_WORLD,q->now_ms,
                                    ActorScriptPlayerCheck,&b,NULL,NULL))return 0;
 if(!ActorScriptPlayerCheck(&b))return 0;
 if(!ActorPlayerImpactApply(&v)){
    if(!(v.flags&FL_GODMODE))return 0;
    v.before=v.client->ps;
    return gate(token,q,DD_IGNORED,0,ActorScriptPlayerCurrent,&b)==1;
 }
 v.before=v.client->ps;v.blood=v.after.feedback;v.health=v.after.remaining;
 if(gate(token,q,DD_DAMAGE,v.damage,ActorScriptPlayerCurrent,&b)!=1||!ActorScriptPlayerCheck(&b))return 0;
 if(death){
    if(gate(token,q,DD_DEATH,0,ActorScriptPlayerCurrent,&b)!=1||!ActorScriptPlayerCheck(&b))return 0;
    ActorBulletPlayerDie(&v,NULL);
 }
 return current(context)==1&&G_Cod1EntitySameAllocation(&q->owner)&&
        G_Cod1PlayerLifetimeOwnsSentient(&q->owner,v.player.serial);
}

/* 1885B scales projectile damage before impulse and the minimum take.
 * 191C1 supplies flags 1|8 for radius hits. A direct hit has flags 0.
 * A round in flight has its own entity turn, outside the firing statement. */
int G_Cod1VehiclePlayerImpact(const GscEntityRef*owner,const GscEntityRef*target,
                             const float*dir,int damage,int splash){
 C1ActorBulletContact v={0};
 GscCombatEventTicket ticket={0};
 int death,now=level.time;
 if(!owner||!target||!dir||!owner->slot||owner->slot>=ENTITYNUM_WORLD||target->slot||
    owner->epoch!=target->epoch||damage<0||(unsigned)splash>1||
    !G_Cod1EntitySameAllocation(owner)||!G_Cod1EntitySameAllocation(target)||
    !G_Cod1GscNativeCampaignActive())return 0;
 if(!g_entities[0].takedamage||g_entities[0].health<=0)return 1;
 if(!ActorPlayerContactCapture(target->epoch,&v,0)||!ActorRefEqual(target,&v.player.entity))return 0;
 G_Cod1GscTestCombatCapture(g_entities,g_entities+owner->slot,&ticket);
 if(!ActorPlayerTicketCurrent(&ticket,&v,now)||!ActorRefEqual(&ticket.attacker.entity,owner)||
    !ActorPlayerImpactDamage(&v,dir,(int)((double)damage*.75),splash))return 0;
 death=v.after.remaining<=0&&!(v.flags&FL_GODMODE);
 if(death&&(!ActorPlayerDeathPrepare(&v,owner,now,NULL,&ticket,NULL)||
            !ActorPlayerTicketCurrent(&ticket,&v,now)))return 0;
 if(!ActorPlayerImpactApply(&v))return (v.flags&FL_GODMODE)!=0;
 v.before=v.client->ps;v.blood=v.after.feedback;v.health=v.after.remaining;
 if(!G_Cod1GscVehicleImpactEvent(&ticket,v.damage,1)||!ActorPlayerTicketCurrent(&ticket,&v,now))return 0;
 if(death){
  if(!G_Cod1GscVehicleImpactEvent(&ticket,0,0)||!ActorPlayerTicketCurrent(&ticket,&v,now))return 0;
  ActorBulletPlayerDie(&v,owner);
 }
 return 1;
}

/* G_Damage has committed health and sent damage/death once. Only a
 * tracked, ordinary local player killed by another current entity takes
 * this path. The original owner remains linked for the session frame. */
int G_Cod1PlayerRadiusDeath(const GscCombatEventTicket*q){
 C1ActorBulletContact v={0};
 gentity_t*t=g_entities;
 int now=level.time;
 if(!q||!q->tracked||q->owner.slot||q->attacker.kind!=GSC_EVENT_ENTITY||
    !q->attacker.entity.slot||!G_Cod1GscNativeCampaignActive())return 0;
 if(t->client!=level.clients||!t->client||t->client->ps.pm_type!=PM_NORMAL||
    t->client->ps.persistant[PERS_HWEAPON_USE]||(t->client->ps.eFlags&EF_MG42_ACTIVE))return 0;
 if(!TurretShotSentient(&q->owner,&v.player,&v.team))return -1;
 v.client=t->client;v.before=t->client->ps;v.blood=t->client->damage_blood;
 v.health=t->health;v.flags=t->flags;v.knockback=g_knockback.value;
 if(!ActorRadialCurrent(q,&v,now)||!ActorPlayerDeathPrepare(&v,&q->attacker.entity,now,NULL,q,NULL)||
    !ActorRadialCurrent(q,&v,now))return -1;
 v.client->ps.stats[STAT_HEALTH]=v.health;
 ActorBulletPlayerDie(&v,&q->attacker.entity);
 return 1;
}

/* G_Damage publishes the victim's health and enemy before player_die.
 * A direct local suicide has no G_Damage context and commits both health
 * cells to zero instead. Neither case sends a second GSC notification. */
typedef struct {
 const GscCombatEventTicket*ticket;
 const C1ActorBulletContact*hit;
 int now,direct;
} C1PlayerSourceDeath;
static int ActorPlayerSourceCurrent(void*ctx){
 const C1PlayerSourceDeath*c=ctx;
 const GscCombatEventTicket*q=c->ticket;
 const C1ActorBulletContact*v=c->hit;
 const gentity_t*t=g_entities;
 if(level.time!=c->now||!G_Cod1GscNativeCampaignActive()||!q->tracked||q->sourceTracked!=1||
    q->ownerAddress!=t||q->owner.slot||!G_Cod1GscTestCombatCurrent(q)||
    !G_Cod1DamageSourceCurrent(&q->source)||!ActorRefEqual(&q->owner,&v->player.entity)||
    v->player.kind!=COD1_ACTOR_LEASE_PLAYER||!v->player.serial||
    !G_Cod1PlayerLifetimeOwnsSentient(&q->owner,v->player.serial)||!ActorBulletContactCurrent(v)||
    t->client!=level.clients||t->client!=v->client||t->s.eType!=ET_PLAYER||
    !t->r.linked||t->r.bmodel||t->r.contents!=CONTENTS_BODY||v->health>0||(v->flags&FL_GODMODE))return 0;
 if(c->direct){
  if(v->health||v->before.stats[STAT_HEALTH]||q->attackerAddress!=t)return 0;
 }else if(t->enemy!=q->attackerAddress)return 0;
 if(q->source.kind==COD1_DAMAGE_SOURCE_WORLD)
  return q->attackerAddress==g_entities+ENTITYNUM_WORLD&&q->source.worldEpoch==q->owner.epoch&&
         q->attacker.kind==GSC_EVENT_UNDEFINED;
 return q->source.kind==COD1_DAMAGE_SOURCE_ENTITY&&q->attackerAddress==t&&
        q->attacker.kind==GSC_EVENT_ENTITY&&ActorRefEqual(&q->attacker.entity,&q->owner)&&
        ActorRefEqual(&q->source.entity,&q->owner);
}
int G_Cod1PlayerSourceDeath(const GscCombatEventTicket*q,int direct,float selfYaw){
 C1ActorBulletContact v={0};
 C1PlayerSourceDeath source={q,&v,level.time,direct};
 gentity_t*t=g_entities;
 if(!q||!q->tracked||!q->sourceTracked||q->owner.slot||!G_Cod1GscNativeCampaignActive()||
    (q->attackerAddress!=t&&q->attackerAddress!=g_entities+ENTITYNUM_WORLD)||
    !t->inuse||!t->client||t->client!=level.clients||t->client->pers.connected!=CON_CONNECTED||
    t->client->ps.pm_type!=PM_NORMAL||t->client->ps.aiChar||t->client->noclip||
    t->client->ps.persistant[PERS_HWEAPON_USE]||(t->client->ps.eFlags&EF_MG42_ACTIVE))return 0;
 if(q->attackerAddress==t){
  if(direct)selfYaw=t->s.angles[YAW];
  if(!isfinite(selfYaw)||(double)selfYaw<INT_MIN||(double)selfYaw>INT_MAX)return -1;
 }
 if(!ActorPlayerContactCapture(q->owner.epoch,&v,0)||!ActorPlayerSourceCurrent(&source)||
    !ActorPlayerDeathLaunch(&v,q->attackerAddress,source.now,ActorPlayerSourceCurrent,&source,NULL,NULL)||
    !ActorPlayerSourceCurrent(&source))return -1;
 if(q->attackerAddress==t)v.deadYaw=(int)selfYaw;
 v.client->ps.stats[STAT_HEALTH]=v.health;
 ActorBulletPlayerDie(&v,q->attackerAddress==t?&q->owner:NULL);
 return 1;
}
