#ifndef G_COD1_ACTOR_READ_PHASE_H
#define G_COD1_ACTOR_READ_PHASE_H
#include <stdint.h>
/* GAME-private data receipt. This does not execute or advance a VM/actor. */
typedef struct {
 const void *instance;
 uint64_t epoch,session,generation;
 int64_t origin;
 int now,previousTime,gameFrame,logical,nativeStage;
} cod1ActorReadPhase_t;
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*);
#endif
