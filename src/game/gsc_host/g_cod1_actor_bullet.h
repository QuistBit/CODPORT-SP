/* Private player shot path, available with the paired location import. */
#ifndef G_COD1_ACTOR_BULLET_H
#define G_COD1_ACTOR_BULLET_H
struct GscCombatEventTicket;
int G_Cod1GscVehicleImpactEvent(const struct GscCombatEventTicket*,int,int);
int G_Cod1GscPlayerImpactEvent(const struct GscCombatEventTicket*,int,int);
int G_Cod1GscPlayerGunRelease(const struct GscCombatEventTicket*,const GscEntityRef*);
int G_Cod1GscBlastActorCurrent(const struct GscCombatEventTicket*,uint64_t,uint64_t,int);
int G_Cod1ActorShotActive(void);
int G_Cod1MapBlastPlayerFilter(uint64_t epoch);
int G_Cod1ActorShotDamage(const GscEntityRef*,const cod1LocationTraceResult_t*,
                          const float*,int);
int G_Cod1ActorMeleeDamage(const GscEntityRef*,const cod1LocationTraceResult_t*,
                           const float*,int);
/* Area enumeration captures this pair before any damage callback can
 * retire an actor and reuse the same entity slot. */
typedef struct {
    GscEntityRef entity;
    uint64_t serial;
    int damageable;
} cod1ActorBlastTarget_t;
int G_Cod1ActorBlastTarget(int slot,cod1ActorBlastTarget_t *out);
int G_Cod1ActorBlastEye(const cod1ActorBlastTarget_t*,float*,int(*)(void*),void*);
int G_Cod1VehiclePlayerImpact(const GscEntityRef *,const GscEntityRef *,const float *,int,int);
int G_Cod1ActorVehicleImpact(const GscEntityRef *,const cod1ActorBlastTarget_t *,
                             const float *,const float *,int);
int G_Cod1ActorScriptBlastDamage(const cod1ActorBlastTarget_t *target,
                                const float *point,const float *direction,int damage);
int G_Cod1ActorBlastDamage(const GscEntityRef *player,const cod1ActorBlastTarget_t *target,
                          const float *point,const float *direction,int damage);
#endif
