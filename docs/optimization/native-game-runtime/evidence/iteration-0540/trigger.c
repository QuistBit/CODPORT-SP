/* Observe the dispatch boundary before the Session. No target execution. */
#define G_Cod1GscTestEntityTouchEvent receive_event
#include "g_trigger.c"
#include <assert.h>
int received;
int receive_event(gentity_t*owner,gentity_t*player){
    assert(owner==g_entities+144&&player==g_entities);
    ++received;return 1;
}
