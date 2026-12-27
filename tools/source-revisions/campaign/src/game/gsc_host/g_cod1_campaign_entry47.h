#ifndef COD1_CAMPAIGN_ENTRY47_H
#define COD1_CAMPAIGN_ENTRY47_H
#include <string.h>
#include "g_cod1_campaign_features47.h"
/* The descriptor associates the exact BSP identity, original VFS root and
 * the existing provider configuration selected at fresh map admission. */
typedef enum {
 C1CP47_NONE,
#define C1CP47_ID(id,name,startup) C1CP47_##id,
 C1CP47_CAMPAIGN_ENTRIES(C1CP47_ID)
#undef C1CP47_ID
 C1CP47_ACTOR_BENCHMARK,
} c1cp47Entry;
typedef struct {c1cp47Entry id;const char *map,*root;c1cp47Profile profile;} c1cp47Route;
static const c1cp47Route c1cp47Routes[]={
#define C1CP47_ROUTE(id,name,startup) {C1CP47_##id,#name,"maps/" #name ".gsc",C1CP47_PROFILE_##id},
 C1CP47_CAMPAIGN_ENTRIES(C1CP47_ROUTE)
#undef C1CP47_ROUTE
};
#define C1CP47_HAS_BENCHMARK 1
/* The harness has world startup semantics but is not a campaign destination. */
static const c1cp47Route c1cp47Benchmark={
 C1CP47_ACTOR_BENCHMARK,"actor_benchmark","maps/actor_benchmark.gsc",C1CP47_PROFILE_ACTOR_BENCHMARK
};
static const c1cp47Route *C1CP47_FindMap(const char *map){
 unsigned i;if(!map)return NULL;
 for(i=0;i<sizeof(c1cp47Routes)/sizeof(c1cp47Routes[0]);i++)if(!strcmp(map,c1cp47Routes[i].map))return c1cp47Routes+i;
 return !strcmp(map,c1cp47Benchmark.map)?&c1cp47Benchmark:NULL;
}
static inline const c1cp47Route *C1CP47_FindProfile(c1cp47Profile profile){
 /* This lookup is also on the active feature path every frame. */
 if((unsigned)profile-1u>=sizeof(c1cp47Routes)/sizeof(c1cp47Routes[0]))
  return profile==C1CP47_PROFILE_ACTOR_BENCHMARK?&c1cp47Benchmark:NULL;
 return c1cp47Routes+((unsigned)profile-1u);
}
static int C1CP47_IsRoot(c1cp47Entry id,const char *path){
 const c1cp47Route *route=C1CP47_FindProfile((c1cp47Profile)id);
 return path&&route&&route->id==id&&!strcmp(path,route->root);
}
/* Exactly the previous explicit-mode transition predicates. The caller still
 * owns fresh SP, Session, save and mode admission. No fallback on bad input. */
static const c1cp47Route *C1CP47_LegacyTransition(const char *map,const char *selectedRoot){
 const c1cp47Route *route=C1CP47_FindMap(map);
 if(!route)return NULL;
 if(route->id==C1CP47_US_INTRO&&C1CP47_IsRoot(C1CP47_TRAINING,selectedRoot))return route;
 if(route->id==C1CP47_PATHFINDER&&C1CP47_IsRoot(C1CP47_PATHFINDER,selectedRoot))return route;
 return NULL;
}
#endif
