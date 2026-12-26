/* SELECT has returned. This storage is owned by the phase-six operation. */
#include "g_cod1_map_clock.h"
/* Provisional model history for a single VM wake, never persisted across
 * animation steps. A new accepted topology can become the input of another
 * attachment operation in the same VM callback. */
typedef struct {
 cod1ActorRecord_t actor;
 gentity_t entity;
} C1MapMethodBefore;
typedef struct {
 cod1ActorDObjState_t dobj;
 cod1ActorAssignedModel_t assigned;
 cod1ActorModelComposition_t models;
 cod1ActorRegisteredAttachments_t parts;
 C1MapMethodBefore*before;
} C1MapMethodWake;
typedef struct {
 C1MCRequest frame;
 C1MCPrepared owner;
 c1XAnimTree_t before;
 C1NormalRecord record;
 const C1NormalRecord*address;
 uint64_t selection,aux;
 cod1ActorGoalSnapshot_t goal;
 uint64_t goalGraph,initialGoal;
 C1MapMethodWake*wake;
 int mapped;
} C1MapControllerStep;
