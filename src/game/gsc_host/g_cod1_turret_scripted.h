#ifndef G_COD1_TURRET_SCRIPTED_H
#define G_COD1_TURRET_SCRIPTED_H
#include "../cod1_precache.h"
#include "../bg_cod1_turret_constructor14.h"
#include "../bg_cod1_turret_target.h"

/* A copy for a single type-10 due turn. The factory owns the real record.
 * Entity/target identity is never projected into an address-sized GAME word. */
typedef struct {
 GscEntityRef owner,target;
 cod1ModelResourceReference_t resource;
 int pool,modelIndex,first;
 C1TS14Record record;
 c1ttState_t tracking;
 float pitchRate,yawRate;
 /* Filled only by a factory that owns a playable projectile rifle. */
 uint64_t playerSerial;
 int playerItem,playerSpeed,playerFireMs;
 float playerReach;
} cod1TurretStep_t;
int G_Cod1ScriptedTurretOccupant(const GscEntityRef*,uint64_t,GscEntityRef*);
/* Only the active factory allocation can supply this immutable muzzle and
 * ammunition snapshot. The caller publishes the returned shot after the
 * physical ray and its map events have both committed. */
typedef struct {
 cod1TurretStep_t step;
 int damage,rifle,fireMs;
 float accuracy;
 uint32_t serial;
} cod1TurretFire_t;
void G_Cod1ScriptedTurretSample(const cod1TurretStep_t*);
int G_Cod1ScriptedTurretStop(const GscEntityRef*,uint32_t,int(*)(void*),void*);
int G_Cod1ScriptedTurretStep(cod1TurretStep_t*,int(*)(void*),void*);
int G_Cod1TurretFactoryTurn(const GscEntityRef*,int*);
#endif
