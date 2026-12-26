/* Private GAME calls shared by the entity and script translation units. */
#ifndef G_COD1_ACTOR_DAMAGE_OWNER_H
#define G_COD1_ACTOR_DAMAGE_OWNER_H
#include "../cod1_gsc/gsc_fixture.h"
#include "g_cod1_script_damage_plan.h"
uint64_t G_Cod1ActorDamageIdentity(GscEntityRef);
/* Only APPLIED supplies a plan. IGNORED is a normal script return
 * with no change to health, pending death, events or handler state. */
enum { C1_DAMAGE_REFUSED=0,C1_DAMAGE_APPLIED=1,C1_DAMAGE_IGNORED=2 };
int G_Cod1ActorDamageApply(GscEntityRef,uint64_t,uint64_t,float,const float *,C1ScriptDamage *);
/* Reacquire both views after damage. -1 stale, 0 alive, 1 lethal. */
int G_Cod1ActorDamageAfterNotify(GscEntityRef,uint64_t);
int G_Cod1ActorDamageComplete(GscEntityRef,uint64_t,uint64_t,const float *,const C1ScriptDamage *,int);
int G_Cod1ActorDamageDeferredRead(GscEntityRef,uint64_t,int32_t *);
#endif
