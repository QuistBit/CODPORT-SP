#include "../bg_cod1_actor_bullet14.h"
#include "../../qcommon/cod1_point_capsule.h"
#include "../bg_cod1_script_entity.h"
#include "../bg_cod1_bullet_priority14.h"
#include "../cod1_gsc/gsc_actor_hit14.h"
#include "g_cod1_vehicle_bullet.h"
extern vmCvar_t g_accuracyStanceProneMod,g_accuracyStanceCrouchMod;
extern int G_Cod1PlayerTrailPrevious(const GscEntityRef*,uint64_t,float[3],int*);
static int ActorEyeMatrixOrigin(const float matrix[16],float origin[3]);
static int ActorSightRequired(const C1ActorEyeCache*,const float[3],float,float,float,int);

typedef struct {
 cod1ActorLease_t target;
 playerState_t player;
 C1MapEyeRead frame;
 C1ActorEyeCache peer;
 float origin[3],previousEye[3];
 int stamp,hit;
 float chance,miss;
 uint32_t qr;
 C1ThreatRelay relay;
} C1ActorFire;

static uint32_t cod1ActorMissRandom=6969;

/* shoot() may run while the VM is visiting another controller. Bind the
 * selected actor's own animated eye, origin and clock, including a
 * certified partial frame. A recycled index cannot inherit the sample. */
static int ActorFirePeerBound(const C1ActorFire*f){
 const cod1ActorLease_t*l=&f->target;
 C1MapEyeRead frame=f->frame;
 cod1ActorLease_t actual;
 const gentity_t*t;
 if(l->kind!=COD1_ACTOR_LEASE_ACTOR||f->stamp!=level.time||!ActorMapOpponentLease(&l->entity,&actual)||
    memcmp(l,&actual,sizeof(actual))||!ActorMapShotTargetRead(l,f->stamp,&frame,1))return 0;
 t=g_entities+l->entity.slot;
 return !t->client&&!memcmp(t->r.currentOrigin,f->origin,12)&&C1TeleportFinite(f->origin);
}
static int ActorFirePeerCurrent(const C1ActorFire*f){
 const cod1ActorLease_t*l=&f->target;
 return ActorFirePeerBound(f)&&f->peer.valid&&f->peer.direction&&f->peer.tick==f->stamp&&
   !memcmp(&f->peer.lease,l,sizeof(*l))&&
   !memcmp(cod1ActorEyes+l->actorIndex,&f->peer,sizeof(f->peer))&&
   C1TeleportFinite(f->peer.origin);
}

/* A shot or melee note can run before the target has had its turn this
 * frame. 4FAA0 obtains the animated head once per GAME time. Borrow
 * the target's committed pose under the existing Shoot call. Keep the
 * muzzle read and the target read separate, including their clocks. */
typedef struct {
 C1ALCall*shooter;
 const C1ActorFire*shot;
 C1ActorEyeCache before;
 C1ActorPoseRead prior;
} C1FireEyeRead;

static int ActorFireEyeCurrent(void*ctx){
 C1FireEyeRead*r=ctx;
 C1ALCall*c=r->shooter;
 const C1ActorFire*f=r->shot;
 const GscActorLookRequest*q=c->copy;
 const cod1SentientRecord_t*s;
 if(cod1ActorLookOperation.stage!=r||cod1ActorLookOperation.bytes!=sizeof(*r)||
    c->mapEye!=2||c->mapCommand||c->bytes!=sizeof(*q)||!q||
    (q->method!=GSC_ACTOR_LOOK_SHOOT&&q->method!=GSC_ACTOR_LOOK_MELEE)||
    q->tag[0]||q->now_ms!=c->now||!ActorRefEqual(&q->entity,&c->entity)||
    !ActorLookFence(c)||!ActorFirePeerBound(f)||
    c->lease.sentientIndex==f->target.sentientIndex)return 0;
 if(q->method==GSC_ACTOR_LOOK_MELEE){
  cod1ActorLease_t live;
  if(!ActorGoalLease(&f->target.entity,&live)||memcmp(&live,&f->target,sizeof(live)))return 0;
 }
 s=cod1Sentients+c->lease.sentientIndex;
 return s->enemyKnown&&ActorRefEqual(&s->enemy,&f->target.entity)&&
    !memcmp(&r->before,cod1ActorEyes+f->target.actorIndex,sizeof(r->before));
}

static int ActorFirePeerEye(C1ALCall*c,C1ActorFire*f){
 const cod1ActorLease_t*l=&f->target;
 C1ActorEyeCache*cache=cod1ActorEyes+l->actorIndex,next={0};
 C1FireEyeRead read={0};
 C1ALCall peer;
 float matrix[16];
 int ok=0;
 if(cache->valid){
  if(cache->tick>c->now||memcmp(&cache->lease,l,sizeof(*l)))return 0;
  if(cache->tick==c->now&&cache->direction){
   f->peer=*cache;return ActorFirePeerCurrent(f);
  }
 }
 if(cod1ActorLookOperation.stage||cod1ActorLookOperation.bytes)return 0;
 read.shooter=c;read.shot=f;read.before=*cache;
 cod1ActorLookOperation.stage=&read;cod1ActorLookOperation.bytes=sizeof(read);
 peer=*c;peer.lease=*l;peer.entity=l->entity;peer.eye=f->frame;
 peer.current=ActorFireEyeCurrent;peer.ctx=&read;peer.poseRead=NULL;
 if(!ActorFireEyeCurrent(&read))goto done;
 if(!ActorMapOpponentPrior(&peer,&read.prior))goto done;
 char headTag[]="BIP01 HEAD";
 if(!ActorLookFence(&peer)||!ActorLookTagMatrix(&peer,headTag,matrix)||
    !ActorEyeMatrixOrigin(matrix,next.origin)||!ActorEyeHeading(matrix,next.forward)||
    !C1TeleportFinite(next.origin)||!C1TeleportFinite(next.forward)||
    !ActorLookFence(&peer))goto done;
 next.lease=*l;next.tick=c->now;next.direction=next.valid=1;
 *cache=next;f->peer=next;ok=1;
done:
 cod1ActorLookOperation.stage=NULL;cod1ActorLookOperation.bytes=0;
 return ok;
}
static int ActorFireTargetCurrent(const C1ActorFire*f){
 const gentity_t*e;
 cod1ActorLease_t other;
 vec3_t eye;
 int stamp;
 if(!f->target.serial)return 1;
 if(f->target.kind==COD1_ACTOR_LEASE_ACTOR)return ActorFirePeerCurrent(f);
 if(f->target.kind!=COD1_ACTOR_LEASE_PLAYER||
    !SentientLeaseForEntity(&f->target.entity,&other)||memcmp(&other,&f->target,sizeof(other))||
    !G_Cod1PlayerTrailPrevious(&other.entity,other.serial,eye,&stamp)||
    stamp!=f->stamp||memcmp(eye,f->previousEye,sizeof(eye)))return 0;
 e=g_entities+other.entity.slot;
 return e->client&&!memcmp(&e->client->ps,&f->player,sizeof(f->player))&&
   !memcmp(e->r.currentOrigin,f->origin,12);
}

/* 55D80 checks feet, the midpoint and the eye independently via 6A1E0.
 * A blocked sight test is a valid result. It never writes the persistent
 * visibility row or reuses its previous brush code. */
static int ActorFireExposure(C1ALCall*c,C1ActorFire*f,cod1ActorRecord_t*owner,
                             const float feet[3],const float eye[3],int*count){
 const cod1ActorAllocatorDefaults_t*d=&owner->defaults.allocation;
 C1ActorEyeCache head=cod1ActorEyes[c->lease.actorIndex];
 cod1DirectFogVisibility_t fog={0},after;
 const cod1ActorLease_t*l=&c->lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 float matrix[16];
 int exposed=0;
 if(owner->turretMount.mounted)return 0;
 if(!head.valid||!head.direction||head.tick!=c->now||memcmp(&head.lease,l,sizeof(*l))){
  char headTag[]="BIP01 HEAD";
  if(!ActorLookTagMatrix(c,headTag,matrix)||!ActorEyeMatrixOrigin(matrix,head.origin)||
     !ActorEyeHeading(matrix,head.forward)||!ActorLookFence(c))return 0;
 }
 if(d->maxsightdistsqrd&&(!G_Cod1DirectFogVisibility(&fog)||!ActorLookFence(c)))return 0;
 for(unsigned i=0;i<3;i++){
  cod1SpatialTraceQuery_t q={0},sent;
  int required,result=INT_MIN;
  q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
  memcpy(q.start,head.origin,12);
  for(unsigned j=0;j<3;j++){
   double delta=(double)feet[j]-eye[j];
   if(j==2)delta=(float)delta;
   q.end[j]=i==0?feet[j]:i==2?eye[j]:(float)(eye[j]+.5*delta);
  }
  required=ActorSightRequired(&head,q.end,d->fovcosine,d->maxsightdistsqrd,fog.squared,0);
  if(required<0)return 0;
  if(!required)continue;
  q.passEntity[0]=(int)l->entity.slot;q.passEntity[1]=(int)f->target.entity.slot;
  q.contentsMask=UINT32_C(0x0280d003);
  sent=q;
  if(!ActorFireTargetCurrent(f)||a->nativeVisibilityQueriesF0!=owner->nativeVisibilityQueriesF0)return 0;
  owner->nativeVisibilityQueriesF0=++a->nativeVisibilityQueriesF0;
  if(trap_Cod1SpatialPointSight(&sent,0,&result)!=COD1_SPATIAL_OK||result< -1||
     memcmp(&sent,&q,sizeof(q))||!ActorLookFence(c))return 0;
  exposed+=result==0;
 }
 if(d->maxsightdistsqrd&&(!G_Cod1DirectFogVisibility(&after)||memcmp(&after,&fog,sizeof(fog))))return 0;
 if(!ActorLookFence(c)||!ActorFireTargetCurrent(f)||memcmp(owner,a,sizeof(*owner)))return 0;
 *count=exposed;
 return 1;
}

static int ActorFireDirection(C1ALCall*c,C1ActorFire*f,cod1ActorRecord_t*a,
 const cod1SentientRecord_t*s,const GscActorLookRequest*q,const cwDef_t*def,
 const C1AMuzzle*m,uint32_t*seed,float dir[3],char*error,size_t cap){
 c1ash14Aim_t v={0};
 const gentity_t*t;
 const playerState_t*ps;
 float feet[3];
 int standing=0,stage=0,peer;
 if(q->tag[0]){
  float target[3];
  memcpy(target,q->vector_bits,12);
  for(unsigned i=0;i<3;i++)dir[i]=(float)((double)target[i]-m->origin[i]);
  if(C1ASH14_Unit(dir)>0&&C1ASH14_Clamp(m->forward,dir))return 1;
  goto fail;
 }
 if(!s->enemyKnown)goto fail;
 if(!s->enemy.epoch){
  if(s->enemy.slot||s->enemy.generation)goto fail;
  memcpy(dir,m->forward,12);
  return 1;
 }
 stage=1;
 if(!SentientLeaseForEntity(&s->enemy,&f->target)||!f->target.serial||
    f->target.sentientIndex==c->lease.sentientIndex)goto fail;
 peer=f->target.kind==COD1_ACTOR_LEASE_ACTOR;
 t=g_entities+s->enemy.slot;
 memcpy(f->origin,t->r.currentOrigin,12);
 memcpy(v.origin,a->nativeData.entity.origin,12);
 memcpy(v.target,f->origin,12);
 if(peer){
  if(!c->mapEye||!ActorMapShotTargetRead(&f->target,c->now,&f->frame,0))goto fail;
  f->stamp=c->now;
  if(!ActorFirePeerEye(c,f)){
   if(error&&cap)snprintf(error,cap,"shoot: target head unavailable (actor=%u target=%u/%u tick=%d pose=%d cached=%d)",
      c->entity.slot,f->target.entity.slot,f->target.entity.generation,c->now,
      f->frame.tick,cod1ActorEyes[f->target.actorIndex].tick);
   return 0;
  }
  memcpy(v.eye,f->peer.origin,12);
 }else{
  if(f->target.kind!=COD1_ACTOR_LEASE_PLAYER||!t->client||
     !G_Cod1PlayerTrailPrevious(&s->enemy,f->target.serial,f->previousEye,&f->stamp)||
     f->stamp<0||f->stamp>=c->now||!ActorPlayerEye(&s->enemy,v.eye))goto fail;
  ps=&t->client->ps;f->player=*ps;
  memcpy(v.previousEye,f->previousEye,12);
  memcpy(feet,ps->origin,12);
  /* The player bridge stores the center above the feet. Actors already
   * carry the world origin used for the native range calculation. */
  v.target[2]+=ps->mins[2];feet[2]+=ps->mins[2];
  standing=ps->standViewHeight-(int)ps->mins[2];
  v.speed=ps->speed;v.elapsed=c->now-f->stamp;
  v.stance=(ps->pm_flags&PMF_COD1_PRONE)?1:(ps->pm_flags&PMF_DUCKED)?2:0;
  v.skill=g_gameskill.integer;v.proneMod=g_accuracyStanceProneMod.value;
  v.crouchMod=g_accuracyStanceCrouchMod.value;
 }
 v.accuracy=a->nativeData.actor.accuracy;
 v.stationary=a->nativeData.actor.accuracystationarymod;
 v.scale=ActorFloatFromBits(q->scalar_bits[0]);
 stage=2;
 if(!CW_String(def,"aiEffectiveRange")[0]||!CW_String(def,"aiMissRange")[0])goto fail;
 v.effective=(float)CW_Number(def,"aiEffectiveRange");
 v.miss=(float)CW_Number(def,"aiMissRange");
 stage=3;
 if(!peer&&!ActorFireExposure(c,f,a,feet,v.eye,&v.exposure))goto fail;
 stage=4;
 if(!(peer?C1ASH14_ActorChance(&v,&f->chance,&f->miss):C1ASH14_Chance(&v,&f->chance,&f->miss)))goto fail;
 f->hit=C1ASH14_Hit(f->chance,C1TB_Draw(seed));
 stage=5;
 if(!(peer?C1ASH14_ActorDirection(m->origin,a->nativeData.orientation.lookup,v.eye,f->hit,seed,&f->qr,dir):
            C1ASH14_PlayerDirection(m->origin,a->nativeData.orientation.lookup,v.eye,standing,f->hit,seed,&f->qr,dir))||
    !C1ASH14_Clamp(m->forward,dir))goto fail;
 return 1;
fail:
 if(error&&cap)snprintf(error,cap,"shoot: aim stage %d cannot resolve current target, trail, sight or direction",stage);
 return 0;
}

static int ActorFireAsset(C1ALCall*,uint32_t,uint8_t*);

typedef struct {
 cod1ActorLease_t source,victim;
 cod1LocationPart_t part;
 int now,incident,health,afterPlayer,sourcePending;
 uint64_t runtime;
 unsigned location,sourceTeam,victimTeam;
 float point[3],direction[3];
 C1ScriptDamage plan;
 C1GunPain gunPain;
 GscEntityRef turret;
 unsigned segment;
 cod1ActorCriticalState_t pending;
 int dismounted;
} C1ActorBulletStrike;
static int ActorBulletStrikePredict(C1ActorBulletStrike*,const C1ActorBulletStrike*);
static int ActorBulletStrikePending(const C1ActorBulletStrike*,const C1ActorBulletStrike*);
static int ActorBulletStrikePlan(C1ActorBulletStrike*);
static int ActorBulletStrikeCurrent(const C1ActorBulletStrike*);
static int ActorBulletStrikeCommit(const C1ActorBulletStrike*);
extern int MapSessionActorBullet(int(*)(void*),void*,const GscActorLookRequest*,
                                 const GscEntityRef*,int,int,int,const GscEntityRef*,unsigned);
#include "g_cod1_bullet_brush.h"
#include "../g_cod1_world_shot.h"
typedef struct {
 cod1ActorLease_t player;
 cod1VehicleBullet_t hull;
 C1BulletBrush brush;
 C1BulletWindows windows;
 gclient_t*client;
 playerState_t before;
 c1ab14Player_t after;
 GscEntityRef dropped;
 int health,flags,team,damage,blood,deadYaw;
 float knockback;
 int attackerTeam,allies;
 int allyAlive[13];
 cod1ActorLease_t ally[13];
 cod1LocationPart_t part[13];
 unsigned strikes;
 C1ActorBulletStrike struck[13];
} C1ActorBulletContact;

/* 48BD0 retraces from the actual contact point when the struck
 * damageable Sentient is a teammate. Retain the pose owner and team
 * during every following trace and the eventual event allocation. */
static int ActorBulletAlly(const cod1ActorLease_t*l,const cod1LocationPart_t*hit,int team){
 const cod1ActorRecord_t*a;
 cod1SpatialActorKey_t key;
 if(l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(l)||
    (hit->kind!=COD1_LOCATION_BOX&&hit->kind!=COD1_LOCATION_SURFACE)||
    !C1TS_FriendlyPass(1,team,1,cod1Sentients[l->sentientIndex].defaults.team))return 0;
 a=cod1Actors+l->actorIndex;
 key=ActorSpatialKey(l);
 /* 48BD0 tests membership and takedamage. SET 6 can already be
  * pending or playing while 59693 has yet to remove the Actor body.
  * Require the same collision owner, never a detached corpse. */
 if(!a->alive){
  cod1ActorLease_t body;
  if((team!=1&&team!=2)||!a->nativeDataInitialized||
     a->nativeData.entity.nativeContents!=COD1_SPATIAL_ACTOR_CONTENTS||
     a->nativeData.entity.health>0||a->nativeData.entity.health!=g_entities[l->entity.slot].health||
     !ActorPhysicalLease(&l->entity,&body)||memcmp(&body,l,sizeof(body)))return 0;
 }
 return !memcmp(&key,&hit->actor,sizeof(key))&&a->nativeDataInitialized&&
  a->nativeData.entity.takedamage&&a->spatial.linked&&!a->spatial.busy&&
  a->dobj.present&&!a->dobj.busy&&!a->modelBusy&&!a->modelMethodBusy&&
  a->dobj.summary.topologySerial==hit->topology&&hit->model<a->dobj.summary.modelCount&&
  hit->bone<a->dobj.summary.boneCount;
}

/* Actors can finish firing or striking during the changelevel fade.
 * The player still blocks the ray, but G_Damage suppresses damage
 * while reloading. A camera freeze alone does not grant this path. */
static int ActorPlayerFadeContact(const gentity_t*t){
 return t==g_entities&&t->r.linked&&t->health>0&&t->client&&
    t->client->ps.pm_type==PM_FREEZE&&
    (g_reloading.integer&(RELOAD_NEXTMAP_WAITING|RELOAD_ENDGAME));
}
static int ActorBulletPlayerCurrent(const C1ActorBulletContact*v){
 const gentity_t*t;
 cod1ActorLease_t l;int team;
 if(!v->player.serial)return 1;
 t=g_entities+v->player.entity.slot;
 return TurretShotSentient(&v->player.entity,&l,&team)&&team==v->team&&
   !memcmp(&l,&v->player,sizeof(l))&&t->client==v->client&&t->takedamage&&
   t->health==v->health&&t->flags==v->flags&&t->client->damage_blood==v->blood&&
   !t->client->noclip&&g_knockback.value==v->knockback&&
   (v->before.pm_type!=PM_FREEZE||ActorPlayerFadeContact(t))&&
   !memcmp(&t->client->ps,&v->before,sizeof(v->before));
}

/* 48BD0 excludes only the last body. A later segment can hit a different
 * bone on the same actor after crossing an intervening body or window. */
static const C1ActorBulletStrike* ActorBulletPrevious(const C1ActorBulletContact*v,unsigned i){
 const C1ActorBulletStrike*h=v->struck+i;
 while(i){
  const C1ActorBulletStrike*p=v->struck+--i;
  if(p->victim.entity.slot==h->victim.entity.slot)return p;
 }
 return NULL;
}
static int ActorBulletContactCurrent(const C1ActorBulletContact*v){
 if((unsigned)v->allies>13u||v->strikes>13u||!BulletWindowsCurrent(&v->windows)||
    v->strikes+v->allies+v->windows.count>13u||
    (v->brush.owner.epoch&&(v->hull.serial||!BulletBrushCurrent(&v->brush)))||
    (v->hull.serial&&!G_Cod1VehicleBulletCurrent(&v->hull)))return 0;
 for(unsigned i=0;i<v->strikes;++i){
  const C1ActorBulletStrike*h=v->struck+i;
  if(h->segment>13||(i&&h->segment<=v->struck[i-1].segment)||
     !ActorBulletStrikePending(h,ActorBulletPrevious(v,i)))return 0;
 }
 for(int i=0;i<v->allies;++i)
  if(!ActorBulletAlly(v->ally+i,v->part+i,v->attackerTeam)||
     cod1Actors[v->ally[i].actorIndex].alive!=v->allyAlive[i])return 0;
 return ActorBulletPlayerCurrent(v);
}

/* Client contact and GAME 18800 are shared by bullets and melee.
 * Width filtering, friendly pass-through and penetration belong only
 * to the bullet path. The melee segment ends on the first contact. */
static int ActorPlayerContactRead(uint64_t epoch,C1ActorBulletContact*v,int slot,int ray){
  gentity_t*t;
  GscEntityRef ref;
  if(slot!=0||!epoch||v->player.serial)return 0;
  t=g_entities+slot;
  if(!t->client||!t->takedamage||!G_Cod1EntityCapture(t,&ref)||
     !TurretShotSentient(&ref,&v->player,&v->team)||v->player.kind!=COD1_ACTOR_LEASE_PLAYER||
     !v->player.serial||ref.epoch!=epoch||t->client->noclip||
     (t->client->ps.pm_type!=PM_NORMAL&&(!ray||!ActorPlayerFadeContact(t)))||
     t->client->ps.persistant[PERS_HWEAPON_USE])return 0;
  v->client=t->client;v->before=t->client->ps;v->blood=t->client->damage_blood;
  v->health=t->health;v->flags=t->flags;v->knockback=g_knockback.value;
  return 1;
}
static int ActorPlayerContactCapture(uint64_t epoch,C1ActorBulletContact*v,int slot){
 return ActorPlayerContactRead(epoch,v,slot,0);
}
static int ActorPlayerContactBegin(C1ALCall*c,C1ActorBulletContact*v,int slot){
 return c->mapEye&&ActorPlayerContactRead(c->entity.epoch,v,slot,1);
}
static int ActorPlayerImpactDamage(C1ActorBulletContact*v,const float dir[3],int damage,int noImpulse){
   int stance;
   stance=(v->before.pm_flags&PMF_COD1_PRONE)?1:(v->before.pm_flags&PMF_DUCKED)?2:0;
   if(!C1AB14_Player(dir,v->before.velocity,v->knockback,v->before.pm_time,stance,
       noImpulse||(v->flags&FL_NO_KNOCKBACK),v->blood,damage,v->health,&v->after))return 0;
   if(v->after.remaining< -999)v->after.remaining=-999;
   v->damage=damage?damage:1;
   return 1;
}

static int ActorPlayerContactDamage(C1ActorBulletContact*v,const float dir[3],int damage){
 if(v->before.pm_type==PM_FREEZE){
  v->after.remaining=v->health;
  return !v->damage&&ActorBulletPlayerCurrent(v);
 }
 return ActorPlayerImpactDamage(v,dir,damage,0);
}

/* The same paired SV result is consumed for a scripted WORLD ray.
 * The first overlap need not be the object that stopped the ray. */
static int ActorBulletLocation(const cod1LocationTraceRequest_t*query,const cod1LocationTraceResult_t*hit){
  const trace_t *trace=&hit->trace;
  if(hit->version!=COD1_LOCATION_TRACE_VERSION||hit->bytes!=sizeof(*hit))return 0;
  if(trace->entityNum<0||trace->entityNum>=MAX_GENTITIES||!isfinite(trace->plane.dist)||
     !isfinite(trace->fraction)||trace->fraction<0||trace->fraction>1||
     trace->allsolid)return 0;
  if((trace->contents&0x10)&&trace->entityNum==ENTITYNUM_WORLD){
   /* A static BSP pane has no inline entity to exclude. As on the
    * player path it ends the shot at the world face. Its segment
    * still reaches the trigger pass once, with the original damage. */
   static const cod1LocationPart_t empty={0};
   double length2=0,approach=0;
   if(!(query->mask&0x10u)||((unsigned)trace->contents&~0x08030000u)!=0x10u||
      trace->startsolid||!(trace->fraction>0&&trace->fraction<1)||
      memcmp(&hit->part,&empty,sizeof(empty)))return 0;
   for(unsigned i=0;i<3;i++){
    const double n=trace->plane.normal[i];
    volatile float delta=query->end[i]-query->start[i];
    volatile float travel=delta*trace->fraction;
    volatile float at=query->start[i]+travel;
    if(!isfinite(at)||trace->endpos[i]!=at)return 0;
    length2+=n*n;
    approach+=n*delta;
   }
   return length2>=.999&&length2<=1.001&&isfinite(approach)&&approach<0;
  }
  if((trace->contents&0x10)&&!BulletWindowTrace(query,hit))return 0;
  /* CS_QueryTrace ORs startsolid from losing candidates into the
   * nearest hit. World, capsule and vehicle hits have no DObj part.
   * A player still goes through the lease, width and team checks. */
  if(trace->startsolid){
   double step=0;
   /* In v59 brush_sweep a point inside a brush can leave it without
    * entering another face. The world still supplies contents and sets
    * startsolid. Only its full, unobstructed segment has no impact. */
   const int exitWorld=trace->fraction==1;
   /* CS_QueryTrace also ORs startsolid from a losing entity sweep
    * into the world miss. It keeps NONE, the unmodified end position,
    * an empty plane and no material or part. It is not a wall hit. */
   const int overlapMiss=exitWorld&&trace->entityNum==ENTITYNUM_NONE&&!trace->contents;
   if(trace->fraction==0){
    static const cod1LocationPart_t empty={0};
    double length2=0,approach=0;
    if(trace->entityNum==0){
     /* The capsule's 1/8 entry bias can put the first player hit at
      * the muzzle. A losing sweep may contribute startsolid. Replay
      * the winning point trace before applying width or penetration. */
     const gentity_t*e=g_entities;
     trace_t player;
     if(trace->startsolid!=qtrue||query->owner==0||query->suppressedEntity==0||
        !(query->mask&CONTENTS_BODY)||trace->contents!=CONTENTS_BODY||trace->surfaceFlags||
        memcmp(&hit->part,&empty,sizeof(empty))||!e->inuse||!e->client||e->s.number||
        !e->r.linked||e->r.bmodel||!(e->r.svFlags&SVF_CAPSULE)||e->r.contents!=CONTENTS_BODY)return 0;
     C1PC_MovingTrace(&player,query->start,query->end,e->r.mins,e->r.maxs,
                      e->r.currentOrigin,CONTENTS_BODY);
     return !player.startsolid&&!player.allsolid&&!player.fraction&&
            player.contents==trace->contents&&!memcmp(&player.plane,&trace->plane,sizeof(player.plane))&&
            !memcmp(player.endpos,trace->endpos,sizeof(player.endpos));
    }
    /* v59 mesh_sweep can hit terrain within its initial contact margin.
     * SV returns this terminal world face before querying entities. */
    if(trace->entityNum!=ENTITYNUM_WORLD||trace->startsolid!=qtrue||
       !BulletBrushSolidFace(trace->contents)||!(query->mask&CONTENTS_SOLID)||
       trace->plane.dist||memcmp(&hit->part,&empty,sizeof(empty)))return 0;
    for(unsigned i=0;i<3;i++){
     double n=trace->plane.normal[i];
     if(trace->endpos[i]!=query->start[i])return 0;
     length2+=n*n;
     approach+=n*((double)query->end[i]-query->start[i]);
    }
    return length2>=.999&&length2<=1.001&&isfinite(approach)&&approach<0;
   }
   if(exitWorld&&((trace->entityNum!=ENTITYNUM_WORLD&&!overlapMiss)||trace->startsolid!=qtrue||
      trace->plane.dist||trace->plane.type!=3||trace->plane.signbits||
      trace->surfaceFlags||trace->plane.normal[0]||trace->plane.normal[1]||
      trace->plane.normal[2]))return 0;
   if(trace->entityNum==ENTITYNUM_WORLD||trace->entityNum==0||!hit->part.kind){
    static const cod1LocationPart_t empty={0};
    if(trace->entityNum==0){
     if(query->owner==0||query->suppressedEntity==0||trace->contents!=CONTENTS_BODY)return 0;
    }else if(trace->contents&CONTENTS_BODY)return 0;
    else if(trace->entityNum!=ENTITYNUM_WORLD&&!overlapMiss){
     /* A later inline brush or box can win after an initial overlap.
      * Check its physical slot and contents here. Stage 10 then pins
      * the winning model and pose before publishing the impact. */
     const int n=trace->entityNum;
     const gentity_t*e;
     if(n>=ENTITYNUM_WORLD||n>=level.num_entities||n==query->owner||
        n==query->suppressedEntity||trace->startsolid!=qtrue)return 0;
     e=g_entities+n;
     if(!e->inuse||!e->r.linked||e->s.number!=n)return 0;
     if(e->r.bmodel){
      if(e->r.contents!=CONTENTS_SOLID||!BulletBrushInlineFace(trace->contents)||
         !R200BrushShape(e))return 0;
     }else if(e->r.contents!=trace->contents||e->s.eType!=ET_GENERAL||
              (e->s.density!=COD1_VEHICLE_NET_MARKER&&!C1SM_DroneShape(e)))return 0;
    }
    if(memcmp(&hit->part,&empty,sizeof(empty))||
       (!overlapMiss&&!((unsigned)trace->contents&query->mask))||
       ((unsigned)trace->contents&COD1_SPATIAL_ACTOR_CONTENTS)||
       (!exitWorld&&!trace->plane.normal[0]&&!trace->plane.normal[1]&&!trace->plane.normal[2]))return 0;
    for(unsigned i=0;i<3;i++){
     /* World, transformed brush, box and player capsule use float steps. */
     volatile float delta=query->end[i]-query->start[i];
     volatile float travel=delta*trace->fraction;
     volatile float at=query->start[i]+travel;
     if(at!=trace->endpos[i])return 0;
    }
   }else if(!hit->part.kind||(unsigned)trace->contents!=COD1_SPATIAL_ACTOR_CONTENTS||
            !(query->mask&COD1_SPATIAL_ACTOR_CONTENTS))return 0;
   for(unsigned i=0;i<3;i++)
    step+=((double)trace->endpos[i]-query->start[i])*((double)query->end[i]-query->start[i]);
   if(!isfinite(step)||step<=0)return 0;
  }
  for(unsigned i=0;i<3;i++)if(!isfinite(trace->endpos[i])||!isfinite(trace->plane.normal[i]))return 0;
  return 1;
}

/* GAME 48BD0. Use the actual trace, even if the accuracy draw was a
 * miss. Friendly and lateral passes preserve damage. A rifle continues
 * beyond a sentient with half damage and the struck entity excluded. */
typedef struct {
 GscEntityRef entity;
 cod1ActorLease_t lease;
 int mapEye;
 int (*current)(void*);
 void*context;
 cod1ActorShot_t trigger;
 int unmanned;
} C1ActorRay;
/* The first exclusion is the physical weapon (the shooter for a hand
 * weapon). Attribution stays with the firing Actor through every pass. */
static int ActorBulletRay(const C1ActorRay*c,C1ActorBulletContact*v,cod1LocationTraceRequest_t*query,
 trace_t*trace,const float dir[3],int team,int rifle,int damage,int*stage){
 for(int depth=0;depth<=12;depth++){
  cod1LocationTraceRequest_t copy=*query;
  cod1LocationTraceResult_t hit={0};
  GscEntityRef ref;
  float offset[3],width;
  int inside,struck=0,terminal=0;
  *stage=2;
  const int status=trap_Cod1LocationTrace(&copy,&hit);
  const char*why=NULL;
  if(status!=COD1_SPATIAL_OK)why="spatial";
  else if(memcmp(&copy,query,sizeof(copy)))why="request";
  else if(c->current(c->context)!=1)why="shooter";
  else if(!ActorBulletContactCurrent(v))why="contact";
  else{
   *trace=hit.trace;
   if(!ActorBulletLocation(query,&hit))why="location";
  }
  if(why){
   const trace_t*t=&hit.trace;
   G_Printf("[actor ray] refused %s status=%d tick=%d shooter=%u depth=%d exclude=%d allies=%d strikes=%u "
    "from=%.2f,%.2f,%.2f to=%.2f,%.2f,%.2f mask=%08x hit=%d contents=%08x part=%u fraction=%.7g startsolid=%d allsolid=%d\n",
    why,status,level.time,(unsigned)c->entity.slot,depth,query->owner,v->allies,v->strikes,
    query->start[0],query->start[1],query->start[2],query->end[0],query->end[1],query->end[2],
    (unsigned)query->mask,t->entityNum,(unsigned)t->contents,(unsigned)hit.part.kind,
    t->fraction,(int)t->startsolid,(int)t->allsolid);
   return 0;
  }
  if(hit.part.kind){
   cod1ActorLease_t other;
   *stage=9;
   if(trace->fraction==1||trace->entityNum>=level.num_entities||
      trace->entityNum==query->owner||trace->entityNum==c->entity.slot||
      hit.part.actor.slot!=(unsigned)trace->entityNum||v->allies>=13||
      !G_Cod1EntityCapture(g_entities+trace->entityNum,&ref)||
      !SentientLeaseForEntity(&ref,&other))return 0;
   if(ActorBulletAlly(&other,&hit.part,team)){
    v->attackerTeam=team;v->allyAlive[v->allies]=cod1Actors[other.actorIndex].alive;
    v->ally[v->allies]=other;v->part[v->allies++]=hit.part;
   }else{
    C1ActorBulletStrike*h;
    *stage=12;
    if(!c->mapEye||v->strikes>=13||
        (c->unmanned?(c->lease.serial||!TurretUnmannedFiring(&c->entity,team)):
         !ActorRefEqual(&c->entity,&c->lease.entity))||
       !ActorRefEqual(&ref,&other.entity))return 0;
    h=v->struck+v->strikes;
    if(c->unmanned){h->turret=c->entity;h->sourceTeam=team;}
     else h->source=c->lease;
     h->victim=other;h->part=hit.part;h->incident=damage;
    h->afterPlayer=v->damage>0;
    memcpy(h->point,trace->endpos,sizeof(h->point));
    memcpy(h->direction,dir,sizeof(h->direction));
    h->segment=(unsigned)depth+1;
    if(!ActorBulletStrikePredict(h,ActorBulletPrevious(v,v->strikes)))return 0;
    ++v->strikes;struck=1;
   }
  }else if(trace->entityNum==0&&v->player.serial){
   /* Only the last contact is excluded. A friendly bone inside the
    * capsule margin can therefore expose the same player again, even
    * at fraction zero. ContactCurrent has revalidated both owners.
    * A straight ray crosses this convex shape once. Keep the first
    * width/team decision and the damage left for the next segment. */
   *stage=3;
   if(!c->mapEye||v->player.entity.epoch!=c->entity.epoch||v->player.entity.slot||
      query->owner==0||query->suppressedEntity==0||trace->fraction==1||
      trace->contents!=CONTENTS_BODY)return 0;
  }else if(trace->fraction==1||trace->entityNum==ENTITYNUM_WORLD){
   terminal=1;
  }else if(trace->entityNum!=0){
   /* 492B2 applies damage remaining after any previous body.
    * 492BD recurses only through a Sentient. */
   *stage=10;
   if(!c->mapEye||trace->entityNum>=level.num_entities||trace->entityNum>=ENTITYNUM_WORLD||
      trace->entityNum==query->owner||trace->entityNum==c->entity.slot||v->hull.serial||
      v->brush.owner.epoch||!G_Cod1EntityCapture(g_entities+trace->entityNum,&ref))return 0;
   if(trace->contents&0x10){
    if(!BulletWindowEnter(&v->windows,&ref,query,&hit))return 0;
   }else{
    if(R200BrushShape(g_entities+trace->entityNum)||C1SM_DroneShape(g_entities+trace->entityNum)){
     if(!BulletBrushRead(&v->brush,&ref,&hit,query->mask))return 0;
    }else if(!G_Cod1VehicleBulletRead(&ref,damage,&v->hull))return 0;
    terminal=1;
   }
  }else{
   *stage=3;
    if(!c->mapEye||!ActorPlayerContactRead(c->entity.epoch,v,trace->entityNum,1))return 0;
   for(unsigned i=0;i<3;i++)offset[i]=(float)((double)trace->endpos[i]-v->before.origin[i]);
   inside=C1AB14_PlayerWidth(dir,offset,&width);
   if(inside<0)return 0;
   if(inside&&!C1TS_FriendlyPass(1,team,1,v->team)){
    *stage=4;
    if(!ActorPlayerContactDamage(v,dir,damage))return 0;
    struck=1;
   }
  }
  /* Validate the physical endpoint first. No damage has been committed.
   * Dispatch 44170 once, including a miss or friendly pass. A rifle
   * halves damage only for the next segment after an actual strike. */
  if(c->mapEye&&(!ActorRefEqual(&c->entity,&c->trigger.source)||
     !G_Cod1ActorShotTriggers(&c->trigger,query->start,trace->endpos,damage,rifle)||
     c->current(c->context)!=1||!ActorBulletContactCurrent(v))){
   *stage=15;return 0;
  }
  if(terminal||(struck&&(!rifle||(damage/=2)<=0)))return 1;
  query->owner=trace->entityNum;
  memcpy(query->start,trace->endpos,sizeof(query->start));
 }
 *stage=6;
 return 0;
}

static int ActorRayLookCurrent(void*ctx){return ActorLookFence((C1ALCall*)ctx);}
static int ActorBulletTrace(C1ALCall*c,C1ActorBulletContact*v,cod1LocationTraceRequest_t*query,
 trace_t*trace,const float dir[3],int team,int rifle,int damage,int*stage,uint32_t*seed){
 C1ActorRay ray={c->entity,c->lease,c->mapEye,ActorRayLookCurrent,c,
  {c->entity,c->now,c->source,c->current,c->ctx,seed,C1TB_Draw}};
 return ActorBulletRay(&ray,v,query,trace,dir,team,rifle,damage,stage);
}

#include "g_cod1_actor_player_death.inc"

static int ActorPlayerImpactApply(const C1ActorBulletContact*v){
 gclient_t*client=v->client;
 const c1ab14Player_t*r=&v->after;
 if(!v->damage)return 0;
 memcpy(client->ps.velocity,r->velocity,sizeof(r->velocity));
 if(r->start){
  client->ps.pm_time=r->time;
  client->ps.pm_flags|=PMF_TIME_KNOCKBACK;
 }
 if(v->flags&FL_GODMODE)return 0;
 client->damage_blood=r->feedback;
 memcpy(client->damage_from,r->direction,sizeof(r->direction));
 client->damage_fromWorld=qfalse;
 g_entities[v->player.entity.slot].health=client->ps.stats[STAT_HEALTH]=r->remaining;
 return 1;
}
static void ActorBulletContactCommit(const C1ActorBulletContact*v,const GscEntityRef*attacker,GscActorLookReply*out){
 const c1ab14Player_t*r=&v->after;
 if(!ActorPlayerImpactApply(v))return;
 if(r->remaining<=0)ActorBulletPlayerDie(v,attacker);
 GscActorHit14Write(out,&v->player.entity,v->damage,r->remaining<=0);
}

#include "../g_cod1_rocket_navigation.h"
/* GAME56CC0. The actor owns the once-per-tick gate. The GSC thread
 * owns clip count and cadence. Prepare the real end point and event
 * before committing the random streams or transferring observations. */
static int ActorShoot(C1ALCall*c,const GscActorLookRequest*q,GscActorLookReply*out,char*error,size_t cap){
 cod1ActorRecord_t actor=cod1Actors[c->lease.actorIndex];cod1SentientRecord_t sentient=cod1Sentients[c->lease.sentientIndex];
 gentity_t ownerBody=g_entities[c->entity.slot];uint32_t oldSeed=cod1TurretShotRandom.crt;
 C1AMuzzle muzzle;const cwDef_t*def;uint32_t revision=CW_RegistryRevision(),seed=cod1TurretShotRandom.crt;
 cod1LocationTraceRequest_t query;trace_t trace;float basis[3][3],end[3];int index,weapon=WP_NONE,i;
 GscEntityRef events[2]={{0}},rocket={0};gentity_t*shotEvent=NULL,*impactEvent=NULL;int ok=0,projectile;
 C1ActorFire fire={0};C1ActorBulletContact contact={0};
 int stage=1,damage,rifle;double value;uint8_t asset;
 const uint32_t previousQR=cod1ActorMissRandom;
 fire.qr=previousQR;
 if(!ActorLookFence(c))return 0;
 if(!actor.scriptStrings.weaponPresent||(index=CW_Find(actor.scriptStrings.weapon))<0||!(def=CW_Get(index))){
  if(error&&cap)snprintf(error,cap,"shoot: registered WeaponDef required");return 0;
 }
 projectile=def==CW_WeaponDef(WP_PANZERFAUST)&&!strcmp(CW_String(def,"weaponType"),"projectile");
 if(!projectile&&strcmp(CW_String(def,"weaponType"),"bullet")){
  if(error&&cap)snprintf(error,cap,"shoot: unsupported WeaponDef type");return 0;
 }
 for(i=1;i<WP_NUM_WEAPONS;i++)if(CW_WeaponRoot(i)==CW_FamilyRoot(index)){weapon=i;break;}
 if(weapon==WP_NONE||!ActorMuzzle(c,&muzzle,error,cap))return 0;
 if(!ActorFireAsset(c,revision,&asset))goto done;
 value=CW_Number(def,"damage");
 if(!CW_String(def,"damage")[0]||!(value>=0&&value<=INT_MAX)||(int)value!=value)goto done;
 damage=(int)value;rifle=CW_Number(def,"rifleBullet")!=0;
 if(!ActorFireDirection(c,&fire,&actor,&sentient,q,def,&muzzle,&seed,basis[0],error,cap))return 0;
 if(projectile){
  stage=15;
  if(weapon!=WP_PANZERFAUST||!ActorLookFence(c)||
     !G_Cod1ActorRocketLaunch(&c->entity,index,muzzle.origin,basis[0],&rocket))goto done;
  memset(&trace,0,sizeof(trace));trace.entityNum=ENTITYNUM_NONE;trace.fraction=1;
 }else{
  memcpy(basis[1],actor.nativeData.orientation.lookright,12);memcpy(basis[2],actor.nativeData.orientation.lookup,12);
  if(!C1TB_EndPoint(basis[0],basis[1],basis[2],muzzle.origin,0,&seed,end))return 0;
  C1B14TraceRequest(&query,c->entity.slot,rifle,muzzle.origin,end);
  if(!ActorBulletTrace(c,&contact,&query,&trace,basis[0],sentient.defaults.team,rifle,damage,&stage,&seed)){
   if(stage==10&&trace.entityNum>0&&trace.entityNum<level.num_entities&&trace.entityNum<ENTITYNUM_WORLD){
    const gentity_t*e=g_entities+trace.entityNum;
    G_Printf("[actor shoot] refused owner=%u tick=%d hit=%d class=%.48s type=%d model=%d brush=%d linked=%d damageable=%d contents=%08x trace=%08x\n",
     c->entity.slot,c->now,trace.entityNum,e->inuse&&e->classname?e->classname:"-",e->s.eType,e->s.modelindex,
     e->r.bmodel,e->r.linked,e->takedamage,(unsigned)e->r.contents,(unsigned)trace.contents);
   }
   goto done;
  }
 }
 stage=7;
 shotEvent=TurretShotAllocate(muzzle.origin,&events[0]);if(!shotEvent)goto done;
 if(trace.fraction<1&&(trace.entityNum==ENTITYNUM_WORLD||contact.hull.serial||contact.brush.owner.epoch)){impactEvent=TurretShotAllocate(trace.endpos,&events[1]);if(!impactEvent)goto done;}
 if(!ActorLookFence(c)||oldSeed!=cod1TurretShotRandom.crt||memcmp(&ownerBody,g_entities+c->entity.slot,sizeof(ownerBody))||revision!=CW_RegistryRevision()||memcmp(&actor,cod1Actors+c->lease.actorIndex,sizeof(actor))||
    memcmp(&sentient,cod1Sentients+c->lease.sentientIndex,sizeof(sentient)))goto done;
 stage=8;
 if(previousQR!=cod1ActorMissRandom||!ActorFireTargetCurrent(&fire)||!ActorBulletContactCurrent(&contact))goto done;
 if(!G_Cod1EntitySameAllocation(&events[0])||(impactEvent&&!G_Cod1EntitySameAllocation(&events[1])))goto done;
 if(fire.target.serial&&!ActorThreatAudience(&c->lease,&fire.target,sentient.defaults.team,&fire.relay))goto done;
 /* Bind every actual Actor hit to this shot before the terminal hull.
  * The VM emits the payloads only after the accepted host reply. */
 for(unsigned i=0;i<contact.strikes;++i){
  const C1ActorBulletStrike*h=contact.struck+i;
  if(!h->plan.take)continue;
  stage=13;
  if(!MapSessionActorBullet(c->current,c->ctx,c->source,&h->victim.entity,h->plan.take,
       h->plan.after<=0,h->afterPlayer&&!(contact.flags&FL_GODMODE),
        h->gunPain.stop?&h->gunPain.gun:NULL,h->segment)||
     !ActorLookFence(c)||!ActorFireTargetCurrent(&fire)||!ActorBulletContactCurrent(&contact)||
     !G_Cod1EntitySameAllocation(&events[0])||(impactEvent&&!G_Cod1EntitySameAllocation(&events[1])))goto done;
 }
 if(contact.hull.serial){
  stage=11;
  if(!G_Cod1VehicleBulletStage(c->current,c->ctx,c->source,&contact.hull)||
     !ActorLookFence(c)||!ActorFireTargetCurrent(&fire)||!ActorBulletContactCurrent(&contact)||
     !G_Cod1EntitySameAllocation(&events[0])||!impactEvent||!G_Cod1EntitySameAllocation(&events[1]))goto done;
 }
 if(contact.damage&&contact.after.remaining<=0&&!(contact.flags&FL_GODMODE)){
  stage=5;
  if(!ActorBulletPlayerDeath(c,&contact)||!ActorLookFence(c)||!ActorBulletContactCurrent(&contact)||
     !G_Cod1EntitySameAllocation(&events[0])||(impactEvent&&!G_Cod1EntitySameAllocation(&events[1])))goto done;
 }
 if(projectile&&!G_Cod1RocketNavigation(&rocket))goto done;
 if(fire.target.serial){
  cod1ActorRecord_t*owner=cod1Actors+c->lease.actorIndex;
  ActorThreatRelay(&c->lease,&fire.target,&fire.relay);
  owner->nativeData.actor.cell00e4=fire.chance;
  owner->nativeData.actor.cell00dc=fire.hit?0:owner->nativeData.actor.cell00dc+1u;
 }
 cod1Actors[c->lease.actorIndex].nativeData.entity.cell0003=asset;
 cod1ActorMissRandom=fire.qr;
 cod1TurretShotRandom.crt=seed;
 /* Publish the real discharge after all fallible preparation. No ammo field
  * mutation: combat::ShootRunningVolley decrements its own script counter. */
 out->kind=GSC_ACTOR_LOOK_RESULT_VOID;
 {
  unsigned i=0;
  stage=14;
  for(;i<contact.strikes&&!contact.struck[i].afterPlayer;++i)
   if(!ActorBulletStrikeCommit(contact.struck+i))goto done;
  if(!projectile)ActorBulletContactCommit(&contact,&c->entity,out);
  for(;i<contact.strikes;++i)
   if(!ActorBulletStrikeCommit(contact.struck+i))goto done;
 }
 if(contact.hull.damage){
  g_entities[contact.hull.owner.slot].health=contact.hull.after;
  if(contact.hull.after<=0&&!G_Cod1VehicleAfterDeath(&contact.hull.owner))goto done;
 }
 ok=1;
#ifdef C1_ACTOR_BENCH_EVENTS
 if(c1ab.active)++c1ab.shots;
#endif
 if(G_Cod1EntitySameAllocation(&events[0])&&G_Cod1EntitySameAllocation(&c->entity)){
  shotEvent=g_entities+events[0].slot;shotEvent->s.eType=ET_EVENTS+EV_FIRE_WEAPON;shotEvent->s.weapon=weapon;shotEvent->s.eventParm=index+1;
  shotEvent->s.clientNum=c->entity.slot;shotEvent->s.otherEntityNum=c->entity.slot;shotEvent->r.svFlags&=~SVF_NOCLIENT;trap_LinkEntity(shotEvent);
#ifdef C1_ACTOR_BENCH_EVENTS
  if(c1ab.active&&G_Cod1EntitySameAllocation(&events[0])&&shotEvent->r.linked&&
     shotEvent->s.eType==ET_EVENTS+EV_FIRE_WEAPON)++c1ab.fireEvents;
#endif
 }
 if(impactEvent&&G_Cod1EntitySameAllocation(&events[1])){
  if(contact.brush.owner.epoch&&!BulletBrushCurrent(&contact.brush)){TurretShotDrop(&events[1]);return ok;}
  impactEvent=g_entities+events[1].slot;impactEvent->s.eType=ET_EVENTS+EV_BULLET_HIT_WALL;
  CI_WriteEvent(&impactEvent->s,&trace,trace.endpos,query.start,end,weapon,rifle);
  if(contact.brush.owner.epoch)BulletBrushEvent(&impactEvent->s,&contact.brush);
  impactEvent->s.otherEntityNum=c->entity.slot;impactEvent->r.svFlags&=~SVF_NOCLIENT;trap_LinkEntity(impactEvent);
 }
 if(g_debugMove.integer>1)
  G_Printf("[actor shoot] owner=%u tick=%d weapon=%s damage=%d end=%d\n",c->entity.slot,c->now,
    actor.scriptStrings.weapon,(out->kind==GSC_ACTOR_LOOK_RESULT_DAMAGE||out->kind==GSC_ACTOR_LOOK_RESULT_LETHAL)?contact.damage:0,trace.entityNum);
done:
 if(!ok&&rocket.epoch&&G_Cod1EntitySameAllocation(&rocket))G_FreeEntity(g_entities+rocket.slot);
 if(!ok){TurretShotDrop(&events[0]);TurretShotDrop(&events[1]);if(error&&cap)snprintf(error,cap,"shoot: physical discharge stage %d refused",stage);}
 return ok;
}
