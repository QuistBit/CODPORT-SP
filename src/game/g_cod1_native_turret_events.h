#ifndef G_COD1_NATIVE_TURRET_EVENTS_H
#define G_COD1_NATIVE_TURRET_EVENTS_H
#include "cod1_gsc/gsc_native_turret_events.h"
/* Server-private synchronous shot span. Zero preserves the unselected path;
 * -1 refuses before commit. Arm precedes a single physical damage commit. */
int G_Cod1NativeTurretBrush(const GscEntityRef*,const GscEntityRef*,int,int);
int G_Cod1NativeTurretRay(const GscEntityRef*,const GscTurretRayHit*,unsigned);
int G_Cod1NativeTurretHitBegin(const GscEntityRef*,const GscEntityRef*);
int G_Cod1NativeTurretHitArm(void);
int G_Cod1NativeTurretHitActor(const GscEntityRef*,const GscEntityRef*,int,int,const GscEntityRef*);
int G_Cod1NativeTurretHitEnd(void);
#endif
