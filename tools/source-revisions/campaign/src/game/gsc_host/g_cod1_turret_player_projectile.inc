/* Factory rifle shot. The seat, sampled muzzle, input and owner are
 * checked across allocation. The physical round outlives the seat. */
#include "../bg_cod1_vehicle_launch14.h"
#include "../g_cod1_world_shot.h"
typedef struct {
 C1TPlayerKey seat;
 C1TRecord*live;
 C1TRecord pose;
 GscEntityRef event;
 int now,frame,next;
 uint32_t seed;
} C1TRifleShot;
static int TurretRifleShotCurrent(void*ctx){
 const C1TRifleShot*t=ctx;
 C1TRecord*r=t->live;
 return cod1TurretShotBusyEpoch==t->seat.gun.epoch&&level.time==t->now&&
    level.framenum==t->frame&&cod1TurretPlayer.nextShot==t->next&&
    cod1TurretShotRandom.crt==t->seed&&
    !memcmp(&t->seat,&cod1TurretPlayer.seat,sizeof(t->seat))&&
    TurretPlayerGun(&t->seat.gun)==r&&!memcmp(r,&t->pose,sizeof(*r))&&
    TurretPlayerAttached(r)&&(g_entities->client->pers.cmd.buttons&BUTTON_ATTACK)&&
    G_Cod1EntitySameAllocation(&t->event);
}
static int TurretRifleFire(const GscEntityRef*ref){
 const C1TPlayerKey*k=&cod1TurretPlayer.seat;
 C1TRifleShot t={0};
 C1TSRecord state={0};
 C1VFire14Muzzle muzzle={0};
 C1VFire14Rocket launch;
 C1TRecord*r;
 uint32_t seed;
 float axes[3][3],up[3],zero[3]={0};
 int ok=0,now=level.time,delay;
 gentity_t*shot;
 if(!k->life||!ActorRefEqual(&k->gun,ref))return 1;
 r=TurretPlayerGun(ref);
 if(!r||!r->playerSerial||!TurretPlayerAttached(r))return 0;
 if(r->poseTick!=now||now<cod1TurretPlayer.nextShot||
    !(g_entities->client->pers.cmd.buttons&BUTTON_ATTACK))return 1;
 delay=r->placed.weapon.fireMs;
 if(cod1TurretShotBusyEpoch||delay<=0||delay>10000||now>INT_MAX-delay||
    r->playerShots>=INT_MAX||r->pose.flash<0||(unsigned)r->pose.flash>=r->pose.bones||
    r->pose.bones>C1MR_BONES_MAX||r->playerItem<=0||
    !C1TP_Axis(r->pose.q[r->pose.flash],axes)||!C1NSO_Transform(zero,k->angles,axes[2],up))return 0;
 VectorCopy(r->flash.position,muzzle.origin);
 VectorCopy(r->flash.forward,muzzle.axis[0]);
 seed=cod1TurretShotRandom.crt;
 if(!C1VFire14_Launch(&muzzle,now,r->playerSpeed,&seed,&launch))return 0;
 t.live=r;t.pose=*r;t.seat=*k;t.now=now;t.frame=level.framenum;
 t.next=cod1TurretPlayer.nextShot;t.seed=cod1TurretShotRandom.crt;
 cod1TurretShotBusyEpoch=ref->epoch;
 shot=TurretShotAllocate(muzzle.origin,&t.event);
 if(!shot||!TurretRifleShotCurrent(&t)||
    !G_Cod1TurretPlayerProjectile(&t.seat.player,&t.seat.gun,r->playerItem,
                                  &launch,TurretRifleShotCurrent,&t)||
    !TurretRifleShotCurrent(&t)){
  TurretShotDrop(&t.event);
  goto done;
 }
 cod1TurretPlayer.nextShot=now+delay;
 cod1TurretShotRandom.crt=seed;
 state.owner=*ref;state.serial=++r->playerShots;state.lastFrame=now;
 TurretShotPacket(shot,&state,now,C1TS_EVENT_SHOT,muzzle.origin,muzzle.axis[0],up);
 shot->s.otherEntityNum2=(int)t.seat.player.slot;
 trap_LinkEntity(shot);
 ok=G_Cod1EntitySameAllocation(&t.event)&&level.time==now&&
    TurretPlayerGun(ref)==r&&r->playerShots==state.serial;
 if(ok&&g_debugMove.integer>1)
  G_Printf("[turret] player round gun=%u tick=%d shot=%u item=%d\n",
           ref->slot,now,state.serial,r->playerItem);
done:
 if(cod1TurretShotBusyEpoch==ref->epoch)cod1TurretShotBusyEpoch=0;
 return ok;
}
