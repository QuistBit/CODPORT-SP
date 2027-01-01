#ifndef G_COD1_NAVIGATION_ROUTE_H
#define G_COD1_NAVIGATION_ROUTE_H
#include "bg_cod1_path_navigation.h"
#include "cod1_gsc/gsc_session.h"
/* Private GAME route planning. The synchronous services and the path snapshot
 * belong to an enclosing Actor/physical-world transaction. This returns a
 * staged value and never writes an Actor, Sentient, or graph node. */
typedef struct {
 C1PNActorPath path;
 C1PNActorRouteRequest request;
 uint64_t graphReceipt;
 int extendPath;
} cod1ActorRouteGraphInput_t;
typedef struct {
 C1NRTrace sight;
 c1mmp14Query_t trace;
 int (*current)(void*);
 void *context;
} cod1ActorRouteGraphServices_t;
typedef struct {
 C1PNActorPath path;
 C1PNActorRouteResult result;
 uint64_t graphReceipt,topologyRevision;
} cod1ActorRouteGraphPlan_t;
int G_Cod1NodeGraphPlanActorPath(GscSession*,uint64_t,const cod1ActorRouteGraphInput_t*,
 const cod1ActorRouteGraphServices_t*,cod1ActorRouteGraphPlan_t*);

/* 52050 checks a prospective position on a scratch copy of Actor+374.
 * A completed search with no path is a normal negative answer. */
typedef struct {
 int verified,reachable;
 float previous[3];
} cod1FollowRouteResult_t;
cod1FollowRouteResult_t G_Cod1NodeGraphFollowRoute(uint64_t,unsigned,unsigned,
 const cod1ActorRouteGraphInput_t*,const cod1ActorRouteGraphServices_t*);

/* The native caller supplies the exact synchronous GAME operation fence.
 * The Actor/Sentient and structural attachment are resolved here. */
typedef struct {
 GscEntityRef actor;
 float goal[3],moveAllowanceSquared;
 int time,allowTraverse;
 unsigned nodeSlot; /* 52270 physical goal + 1, or zero for a position */
} cod1ActorRouteRequest_t;
int G_Cod1ActorRoutePublish(GscSession*,uint64_t,const cod1ActorRouteRequest_t*,
 int(*current)(void*),void*,C1PNActorRouteResult*);
struct cod1NativeGrenadeBounceTurn;
int G_Cod1GscActorGrenadeRoute(const struct cod1NativeGrenadeBounceTurn*,
 const cod1ActorRouteRequest_t*,int(*current)(void*),void*,C1PNActorRouteResult*);
#endif
