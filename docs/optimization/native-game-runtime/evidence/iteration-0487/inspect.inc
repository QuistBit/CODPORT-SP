#include <assert.h>
extern int wide,fault;
static unsigned observed,changed,seen,rechecks,valid,rows,weights,names,dependencies,spill,untouched;
static int(*expiry)(void*);
static void*expiryCtx;
static void inspect_command(C1ActorMapCommand*m){
    expiry=m->current;expiryCtx=m->ctx;
    assert(!cod1MapReview&&m->q->method==GSC_ACTOR_ANIMATION_SET);
    valid=ActorMapReviewSet(m);
    assert(!cod1MapReview);
}
