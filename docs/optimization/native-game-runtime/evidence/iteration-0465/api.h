/* Private GAME calls shared by the entity and script translation units. */
#ifndef G_COD1_ACTOR_DAMAGE_OWNER_H
#define G_COD1_ACTOR_DAMAGE_OWNER_H
#include "../cod1_gsc/gsc_fixture.h"
#include "g_cod1_script_damage_plan.h"
uint64_t G_Cod1ActorDamageIdentity(GscEntityRef);
int G_Cod1ActorDamageApply(GscEntityRef,uint64_t,float,const float *,float,C1ScriptDamage *);
int G_Cod1ActorDamageDeferredRead(GscEntityRef,uint64_t,int32_t *);
#endif
