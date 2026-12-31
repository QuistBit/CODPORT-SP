#ifndef GSC_NATIVE_TURRET_EVENTS_H
#define GSC_NATIVE_TURRET_EVENTS_H
#include "gsc_fixture.h"
struct GscSession;
/* Private synchronous SHOOT capability. Context is an opaque nonwrapping
 * handle, never a borrowed VM/Session stack address. No scheduler entry. */
enum {GSC_NATIVE_TURRET_DAMAGE=1,GSC_NATIVE_TURRET_DEATH=2};
enum { GSC_TURRET_RAY_LIMIT=13 };
typedef struct {
 GscEntityRef victim,release;
 int take,killed;
 unsigned segment; /* 1..13 for an actor on the penetrating ray, zero otherwise */
} GscTurretRayHit;
typedef struct {
 void *context;uint64_t token;
 int (*current)(void *,uint64_t);
 int (*begin)(void *,uint64_t,const GscEntityRef *,const GscEntityRef *);
 int (*emit)(void *,uint64_t,int,int);
 int (*end)(void *,uint64_t);
 /* Map Actor damage may release a different, physically occupied gun. */
 int (*release)(void *,uint64_t,const GscEntityRef*);
 int (*ray)(void*,uint64_t,const GscEntityRef*,const GscTurretRayHit*,unsigned);
 int (*brush)(void*,uint64_t,const GscEntityRef*,const GscEntityRef*,int,int);
} GscNativeTurretEvents;
int gsc_runtime_select_native_turret_events(GscRuntime *);
int gsc_session_select_native_turret_events(struct GscSession *,char *,size_t);
/* 0 legacy/not selected, 1 exact active SHOOT capability, -1 refused. */
int gsc_runtime_native_turret_events(GscRuntime *,int(*)(void*),void*,GscNativeTurretEvents*);
int gsc_session_native_turret_events(struct GscSession *,uint64_t,int(*)(void*),void*,GscNativeTurretEvents*);
#endif
