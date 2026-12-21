#include "../g_cod1_gsc_combat.h"
/* GAME 184F0, 18600, 186B0. The admitted victim is the current unattached
 * (PM_NORMAL) local player. The weapon and ammo are read from that life,
 * and the registered drop uses the same map queue as Actor DropWeapon. */
int G_Cod1MapDropsReady(uint64_t,int);
int G_Cod1GscNativeCampaignActive(void);
static int ActorRadialCurrent(const GscCombatEventTicket*q,const C1ActorBulletContact*v,int now){
 const GscEntityRef*attacker=&q->attacker.entity;
 return level.time==now&&q->tracked&&!q->owner.slot&&q->ownerAddress==g_entities&&
  q->attacker.kind==GSC_EVENT_ENTITY&&attacker->slot&&attacker->slot<ENTITYNUM_WORLD&&
  attacker->epoch==q->owner.epoch&&q->attackerAddress==g_entities+attacker->slot&&
  G_Cod1GscTestCombatCurrent(q)&&G_Cod1EntitySameAllocation(attacker)&&
  ActorRefEqual(&q->owner,&v->player.entity)&&v->player.kind==COD1_ACTOR_LEASE_PLAYER&&
  G_Cod1PlayerLifetimeOwnsSentient(&q->owner,v->player.serial)&&
  g_entities[0].s.eType==ET_PLAYER&&g_entities[0].enemy==q->attackerAddress&&
  v->health<=0&&!(v->flags&FL_GODMODE)&&ActorBulletContactCurrent(v);
}
static int ActorPlayerDeathPrepare(C1ActorBulletContact*v,const GscEntityRef*attacker,int now,
 C1ALCall*c,const GscCombatEventTicket*ticket){
 const gentity_t*t,*shooter;
 const playerState_t*ps;
 float x,y,angle;
 int wp,ammo;
 if(!v->player.serial||v->player.entity.slot||!v->client||v->client!=level.clients)return 0;
 t=g_entities+v->player.entity.slot;shooter=g_entities+attacker->slot;ps=&v->client->ps;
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
     !(c?(ActorLookFence(c)&&ActorBulletContactCurrent(v)):ActorRadialCurrent(ticket,v,now)))return 0;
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
static int ActorBulletPlayerDeath(C1ALCall*c,C1ActorBulletContact*v){
 if(!v->damage||v->after.remaining>0||(v->flags&FL_GODMODE))return 1;
 return ActorPlayerDeathPrepare(v,&c->entity,c->now,c,NULL);
}
static void ActorBulletPlayerDie(const C1ActorBulletContact*v,const GscEntityRef*attacker){
 gentity_t*t=g_entities+v->player.entity.slot;
 gclient_t*client=v->client;
 t->flags|=FL_NO_KNOCKBACK;
 t->enemy=g_entities+attacker->slot;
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
   level.time,attacker->slot,t->health,v->deadYaw,v->dropped.slot,client->respawnTime);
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
 if(!ActorRadialCurrent(q,&v,now)||!ActorPlayerDeathPrepare(&v,&q->attacker.entity,now,NULL,q)||
    !ActorRadialCurrent(q,&v,now))return -1;
 v.client->ps.stats[STAT_HEALTH]=v.health;
 ActorBulletPlayerDie(&v,&q->attacker.entity);
 return 1;
}
