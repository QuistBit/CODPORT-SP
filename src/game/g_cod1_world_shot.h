#ifndef G_COD1_WORLD_SHOT_H
#define G_COD1_WORLD_SHOT_H
#include "cod1_gsc/gsc_damage_command.h"

/* Synchronous GAME view of the current script shot. Neither a trigger nor
 * the Session can retain this view. C1TQ keeps the map epoch or an entity ref. */
typedef struct {
    const GscShotRequest *request;
    GscShotGate gate;
    uintptr_t token;
    GscDamageFence current;
    void *user;
    int (*draw)(void *,uint32_t *);
} cod1WorldShot_t;
static int C1WSPost(const cod1WorldShot_t *s,int action,const GscEntityRef *owner,int take){
    GscEntityRef target={0};
    if(!s||!s->request||!s->token||!s->gate||!s->current||!s->user)return 0;
    if(owner)target=*owner;
    return s->gate(s->token,s->request,action,target,take,s->current,s->user)==1;
}
int G_Cod1ScriptPlayerDamage(const GscDamageRequest *,GscDamageGate,uintptr_t,GscDamageFence,void *);
int G_Cod1WorldShotFire(const cod1WorldShot_t *,char *,size_t);
struct C1VFire14Rocket;
struct C1VFire14Muzzle;
int G_Cod1VehicleFireEvent(const cod1WorldShot_t *,int,int,const struct C1VFire14Muzzle *,int);
int G_Cod1VehicleProjectile(const cod1WorldShot_t *,int,const struct C1VFire14Rocket *);
/* The gun owns the physical round. The seated player and item are
 * checked across launch. No call to current is retained for flight. */
int G_Cod1TurretPlayerProjectile(const GscEntityRef *player,const GscEntityRef *gun,int item,
                                  const struct C1VFire14Rocket *launch,int (*current)(void *),void *context);
int G_Cod1VehicleDirectImpact(const GscEntityRef *,const GscEntityRef *,const GscEntityRef *,
                              const float *,const float *,int);
int G_Cod1VehicleExplosion(const GscEntityRef *,const GscEntityRef *,const float *,int,int,int,
                           int (*)(void *),void *);
int G_Cod1VehicleBarrel(const cod1WorldShot_t *,int,const float [3][3],const float [3]);
/* A map gun or Actor is already inside a live SHOOT call. The owner
 * is the firing sentient, even after a rifle excludes an intermediate
 * victim. Cooldown consumes that shot's next draw before publication. */
typedef struct {
 GscEntityRef source;
 int now;
 const GscActorLookRequest *look;
 GscDamageFence current;
 void *context;
 uint32_t *seed;
 uint32_t (*draw)(uint32_t*);
} cod1ActorShot_t;
int G_Cod1ActorShotTriggers(const cod1ActorShot_t*,const float*,const float*,int,int);
int G_Cod1MapShotBrush(const cod1ActorShot_t*,const GscEntityRef*,int,int);
int G_Cod1WorldShotTriggers(const cod1WorldShot_t *,const float *,const float *,int,int);
int G_Cod1MapTriggerRandom(uint32_t *);
int G_Cod1MapBlastTriggerOffer(const GscEntityRef *);
int G_Cod1GscBlastTriggerCurrent(void);
int G_Cod1GscBlastTriggerInline(const GscEntityRef *);
int G_Cod1GscBlastBrushEvent(const GscEntityRef *,int,int);
int G_Cod1VehicleRoundTriggers(const GscEntityRef *,const GscEntityRef *,const float *,const float *);
int G_Cod1MapBlastTriggerHit(const GscEntityRef *,const GscEntityRef *,int,int);
int G_Cod1MapWorldTriggerOffer(const cod1WorldShot_t *,const GscEntityRef *);
#endif
