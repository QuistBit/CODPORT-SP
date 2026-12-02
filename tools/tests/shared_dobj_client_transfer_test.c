#include "../../src/qcommon/cod1_shared_dobj_transfer.h"
#include "../../src/qcommon/cod1_shared_dobj_clock.h"
#include <assert.h>
#include <stdio.h>

typedef struct { const char *op; float value; unsigned cycle,present; c1atl14Node_t expected; } Observation;
#include "retail_client_transfers.inc"

static void node(c1spRow_t *r,unsigned ordinal,uint64_t gen) {
    memset(r,0,sizeof(*r));
    r->ordinal=(uint16_t)ordinal; r->generation=gen;
    r->parent=r->firstChild=r->nextSibling=C1SP_NONE;
    r->server.rate=r->client.rate=1;
    r->server.currentWeight=r->client.currentWeight=1;
    r->server.goalWeight=r->client.goalWeight=1;
}

static void reordered(void) {
    c1spRow_t previous[2],seed[3],out[3];
    c1spClientMatch_t scratch[20];
    c1spObject_t a={0},b={0};
    node(previous,0,21); node(previous+1,19,23);
    previous[0].firstChild=1;previous[1].parent=0;
    previous[1].client.oldPhase=.75f;previous[1].client.oldCycle=54;
    seed[0]=previous[0];node(seed+1,5,24);seed[1].parent=0;seed[1].nextSibling=2;
    seed[2]=previous[1];seed[2].client.oldPhase=.03125f;seed[2].client.oldCycle=2;
    assert(C1SP_ClientRebaseRows(out,seed,3,previous,2,1,scratch,20));
    assert(out[1].ordinal==5 && out[1].client.oldPhase==0 && out[1].nextSibling==2);
    assert(out[2].ordinal==19 && out[2].client.oldPhase==.75f && out[2].client.oldCycle==54);
    assert(C1SP_ClientRebaseRows(out,seed,3,NULL,0,1,scratch,20));
    assert(out[2].client.oldPhase==.03125f && out[2].client.oldCycle==2);
    /* An independently faded-out local row is absent. The archived seed
     * can still contain positive client weight until another real transfer. */
    previous[0].firstChild=C1SP_NONE;
    seed[2].server.goalWeight=seed[2].server.currentWeight=0;
    seed[2].client.goalWeight=0;seed[2].client.currentWeight=.25f;
    assert(C1SP_ClientRebaseRows(out,seed,3,previous,2,0,scratch,20));
    assert(out[0].firstChild==1 && out[1].nextSibling==C1SP_NONE);
    a.key.tree=b.key.tree=5; a.key.topology=5;b.key.topology=6;
    assert(C1SP_ClientSameTree(&a,&b));++b.key.generation;assert(!C1SP_ClientSameTree(&a,&b));
    --b.key.generation;++b.key.tree;assert(!C1SP_ClientSameTree(&a,&b));
}

int main(void) {
    c1spRow_t seed[2],buffers[2][2],*previous=NULL,*dst;
    c1spClientMatch_t scratch[128],marker;
    c1spEventQueue_t queue={0};
    unsigned i;
    memset(scratch,0xA5,sizeof(scratch));marker=scratch[113];
    node(seed,0,40);node(seed+1,17,41);seed[0].firstChild=1;seed[1].parent=0;
    seed[1].leaf=seed[1].loop=1;seed[1].frequency=1;
    seed[1].client.oldPhase=.03125f;seed[1].client.oldCycle=2;
    for(i=0;i<sizeof(obs)/sizeof(*obs);++i) {
        const Observation *q=obs+i;
        if (!strcmp(q->op,"draw")) {
            assert(previous && C1SP_AdvanceClient(previous,2,q->value,NULL,NULL,&queue));
        } else {
            int transfer=strcmp(q->op,"alias") && strcmp(q->op,"alias_pruned") && strcmp(q->op,"recompose");
            if (transfer) {
                float weight=strcmp(q->op,"deactivate") ? 1.0f : 0;
                if (!strcmp(q->op,"reuse")) {
                    ++seed[1].generation;seed[1].client.oldPhase=.0625f;seed[1].client.oldCycle=4;
                }
                seed[1].server.oldPhase=seed[1].client.phase=q->value;
                seed[1].server.oldCycle=seed[1].client.cycle=q->cycle;
                seed[1].server.goalWeight=seed[1].client.goalWeight=weight;
                seed[1].server.currentWeight=seed[1].client.currentWeight=weight;
            }
            dst=previous==buffers[0] ? buffers[1] : buffers[0];
            assert(C1SP_ClientRebaseRows(dst,seed,2,previous,previous?2:0,transfer,scratch,128));
            previous=dst;
        }
        assert((previous[0].firstChild!=C1SP_NONE)==q->present);
        if(q->present) assert(!memcmp(&previous[1].client,&q->expected,sizeof(q->expected)));
        assert(!memcmp(scratch+113,&marker,sizeof(marker))); /* wholly absent ordinal */
    }
    reordered();
    puts("PASS 13 retail observations, independent client history, skipped draw, local release, generation reuse, reordered siblings, untouched absent ordinals");
    return 0;
}
