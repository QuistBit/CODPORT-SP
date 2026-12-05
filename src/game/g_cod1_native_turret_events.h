#ifndef G_COD1_NATIVE_TURRET_EVENTS_H
#define G_COD1_NATIVE_TURRET_EVENTS_H
#include "cod1_gsc/gsc_native_turret_events.h"
/* Server-private synchronous shot span. Zero preserves the unselected path;
 * -1 refuses before commit; 1 requires Arm immediately before G_Damage. */
int G_Cod1NativeTurretHitBegin(const GscEntityRef*,const GscEntityRef*);
int G_Cod1NativeTurretHitArm(void);
int G_Cod1NativeTurretHitEnd(void);
#endif
