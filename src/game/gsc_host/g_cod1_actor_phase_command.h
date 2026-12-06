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
/* Untagged node commands have a qualified command-only contract. Named
 * registration/cursor changes need their separate pre-phase qualification. */
static int ActorPhaseCommandMethod(const GscActorAnimationRequest*q){
 return q&&!q->notify[0]&&(q->method==GSC_ACTOR_ANIMATION_CLEAR||q->method==GSC_ACTOR_ANIMATION_SET||
  q->method==GSC_ACTOR_ANIMATION_KNOB||q->method==GSC_ACTOR_ANIMATION_KNOB_ALL||q->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART);
}
/* A registered general-clock provider also owns the named knob commands.
 * This class does not grant resource, actor, phase or notification authority;
 * the caller must prove that provider and retain the full phase transaction. */
static int ActorPhaseNamedCommandMethod(const GscActorAnimationRequest*q){
 return q&&q->notify[0]&&memchr(q->notify,0,sizeof(q->notify))&&
  (q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART||q->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB);
}
static int ActorPhaseCommandBegin(const C1GARecord*,int,C1ActorPhaseCommand*);
static int ActorPhaseCommandCurrent(const C1GARecord*,int,const C1ActorPhaseCommand*);
#endif
