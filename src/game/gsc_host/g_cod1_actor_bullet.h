/* Private player shot path, available with the paired location import. */
#ifndef G_COD1_ACTOR_BULLET_H
#define G_COD1_ACTOR_BULLET_H
struct GscCombatEventTicket;
int G_Cod1GscPlayerImpactEvent(const struct GscCombatEventTicket*,int,int);
int G_Cod1ActorShotActive(void);
int G_Cod1ActorShotDamage(const GscEntityRef*,const cod1LocationTraceResult_t*,
                          const float*,int);
#endif
