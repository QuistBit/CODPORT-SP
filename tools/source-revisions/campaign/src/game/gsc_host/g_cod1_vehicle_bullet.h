#ifndef G_COD1_VEHICLE_BULLET_H
#define G_COD1_VEHICLE_BULLET_H
#include "../cod1_gsc/gsc_fixture.h"

/* A vehicle is the terminal non-sentient contact. The shot may also
 * carry an earlier player hit, with its own generation and damage. */
typedef struct {
 GscEntityRef owner;
 uint64_t serial,topology;
 int now,definition,links,flags,before,after,incident,damage;
} cod1VehicleBullet_t;
int G_Cod1VehicleBulletRead(const GscEntityRef*,int,cod1VehicleBullet_t*);
int G_Cod1VehicleBulletCurrent(const cod1VehicleBullet_t*);
int G_Cod1VehicleBulletStage(int(*)(void*),void*,const GscActorLookRequest*,const cod1VehicleBullet_t*);
#endif
