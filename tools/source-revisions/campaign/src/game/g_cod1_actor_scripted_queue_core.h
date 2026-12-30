#ifndef G_COD1_ACTOR_SCRIPTED_QUEUE_CORE_H
#define G_COD1_ACTOR_SCRIPTED_QUEUE_CORE_H
/* R243 original2004E060/DF20 prospective state9 operations, using the exact
 * retained R189 reducer. Actual stack consumption, state callbacks, VM init,
 * THINK, root playback and phase6 are separate owners. This is not readiness.
 * Authority: gamex86.dll SHA27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577;
 * queue-native-first-ASAN and state9-prototype-first-ASAN receipts. */
#include "g_cod1_actor_critical_core.h"
static int Cod1ActorScriptedQueuePush(cod1ActorCriticalState_t *s) {
    return Cod1ActorPlanPush(s,9);
}
static int Cod1ActorScriptedQueuePop(cod1ActorCriticalState_t *s) {
    cod1ActorCriticalState_t staged;
    if(!Cod1ActorCriticalStackValid(s)||s->top<0)return COD1_CRITICAL_HELD;
    staged=*s;
    if(!Cod1ActorCriticalAppend(&staged,3,0))return COD1_CRITICAL_HELD;
    --staged.top;*s=staged;return 1;
}
#endif
