/* Boundary choices only. Run the actual event-trigger constructor.
 * The CM header owner and feature switches are supplied, not tested. */
#define G_Cod1GscFeature47 test_feature
#define G_Cod1GscTestEntityEventsEnabled test_events
#include "g_trigger.c"
#include <assert.h>
int test_feature(c1cp47Feature feature){assert(feature==C1CP47_F_MODE);return 43;}
int test_events(void){return 1;}
void trigger_limit(uint64_t epoch){G_Cod1TriggerCacheEpoch(epoch);cod1TriggerModelCount=MAX_INLINE_MODELS;}
