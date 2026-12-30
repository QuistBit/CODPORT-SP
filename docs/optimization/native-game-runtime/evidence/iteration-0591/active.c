/* Observe the command passed by the real ClientThink_real to Pmove. */
#define Pmove observeMove
#include "g_active.c"
#undef Pmove
#include <assert.h>
int Pmove(pmove_t *);
int beforeMove(const pmove_t *);
int observeMove(pmove_t *m){
 assert(beforeMove(m));return Pmove(m);
}
