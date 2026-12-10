#ifndef G_COD1_ACTOR_PHASE_COMMAND_H
#define G_COD1_ACTOR_PHASE_COMMAND_H
#include "../g_cod1_actor_read_phase.h"
/* A command owns an unpublished numeric stage, not the animation clock.
 * This is separate from the readonly query capability. */
typedef struct {
 cod1ActorReadPhase_t phase;
 C1GARecord header;
 uint64_t identity,frame,resources[5];
 int gameFrame,scripted,done;
} C1ActorPhaseCommand;
/* Command methods belong to the typed provider. This receipt authenticates
 * only phase and row lifetime; it grants no method, resource or notify owner. */
static int ActorPhaseCommandBegin(const C1GARecord*,int,C1ActorPhaseCommand*);
static int ActorPhaseCommandCurrent(const C1GARecord*,int,const C1ActorPhaseCommand*);
#endif
