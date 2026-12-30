#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
#include "source_pose_wire.h"
#include "scripted_wire.h"
#include "bg_cod1_turret_actor_wire.h"
#include "bg_cod1_face_unmounted_actor_wire.h"
#include "bg_cod1_unmounted_actor_wire.h"
typedef struct{entityState_t currentState;}centity_t;
static int selected;
static int CGTA2_Entity(const entityState_t*a,qboolean initial){assert(a&&!initial);selected=1;return 101;}
static int CGUA3_Entity(centity_t*a){assert(a);selected=2;return 102;}
static int CGFA4_Entity(centity_t*a){assert(a);selected=3;return 103;}
#include "actual_detached_declaration.inc"
static int dispatch(centity_t*cent){
#include "actual_routing_prefix.inc"
 return -1;
}
#include "actual_detached_definition.inc"
int main(void){centity_t c;int(*predicate)(const entityState_t*)=CGTA2_Detached;memset(&c,0,sizeof(c));assert(!dispatch(NULL)&&!dispatch(&c));c.currentState.cod1TurretActorVersion=COD1_UNMOUNTED_ACTOR_WIRE_VERSION;c.currentState.cod1TurretActorFlags=COD1_UNMOUNTED_MG_FLAGS;assert(predicate(&c.currentState)&&dispatch(&c)==101&&selected==1);c.currentState.cod1TurretActorFlags^=1;assert(!predicate(&c.currentState));c.currentState.cod1TurretActorVersion=COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION;assert(dispatch(&c)==101);c.currentState.cod1TurretActorVersion=3;assert(dispatch(&c)==102&&selected==2);c.currentState.cod1TurretActorVersion=COD1_SOURCE_POSE_WIRE_VERSION;assert(dispatch(&c)==103&&selected==3);puts("PASS DETACHED_CLOSURE typed_real_definition_and_routing_prefix=PASS");return 0;}
