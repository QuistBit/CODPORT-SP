#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../src/qcommon/cod1_shared_dobj_clock.h"

typedef struct {
    c1spRow_t input;
    c1atl14Node_t after;
    int present;
    unsigned count;
    c1anc14Note_t notes[32];
} testRow_t;
typedef struct { unsigned token,type; float fraction; } testEvent_t;
typedef struct {
    const char *name;
    float dt;
    unsigned count,eventCount;
    const testRow_t *rows;
    const testEvent_t *events;
    int continuation;
} testCase_t;

/* Generated from original GAME-independent machine-code observations. */
#include "shared_dobj_clock_fixtures.inc"

static int lookup(void *context,unsigned ordinal,const c1anc14Note_t **notes,unsigned *count) {
    const testCase_t *tc = (const testCase_t *)context;
    unsigned i;
    for (i=0; i<tc->count; ++i) if (tc->rows[i].input.ordinal==ordinal) {
        if (!tc->rows[i].input.leaf) return 0;
        *count=tc->rows[i].count;
        *notes=tc->rows[i].notes;
        return 1;
    }
    return 0;
}

static void fail(const testCase_t *tc,const char *field,unsigned i) {
    fprintf(stderr,"%s: %s %u\n",tc->name,field,i);
    exit(1);
}

static int reachable(const c1spRow_t *rows,unsigned index) {
    unsigned child;
    if (!index) return 1;
    if (!reachable(rows,rows[index].parent)) return 0;
    for (child=rows[rows[index].parent].firstChild; child!=C1SP_NONE; child=rows[child].nextSibling)
        if (child==index) return 1;
    return 0;
}

static void run(const testCase_t *tc) {
    static c1spRow_t rows[32];
    static c1spClientEvent_t events[128];
    static c1spEventQueue_t queue={events,128,123};
    unsigned i;
    if (tc->count>32 || tc->eventCount>128) fail(tc,"fixture capacity",0);
    if (!tc->continuation)
        for (i=0;i<tc->count;++i) rows[i]=tc->rows[i].input;
    if (!C1SP_AdvanceClient(rows,tc->count,tc->dt,lookup,(void *)tc,&queue)) fail(tc,"advance",0);
    for (i=0;i<tc->count;++i) {
        if (memcmp(&rows[i].client,&tc->rows[i].after,sizeof(rows[i].client))) {
            const c1atl14Node_t *got=&rows[i].client,*want=&tc->rows[i].after;
            fprintf(stderr,"phase/old/cycle/old/weight/remain: got %g %g %u %u %g %g; expected %g %g %u %u %g %g\n",
                got->phase,got->oldPhase,got->cycle,got->oldCycle,got->currentWeight,got->remaining,
                want->phase,want->oldPhase,want->cycle,want->oldCycle,want->currentWeight,want->remaining);
            fail(tc,"client clock",i);
        }
        if (memcmp(&rows[i].server,&tc->rows[i].input.server,sizeof(rows[i].server))) fail(tc,"server changed",i);
        if (tc->rows[i].present!=reachable(rows,i)) fail(tc,"retained links",i);
    }
    if (queue.count!=tc->eventCount) fail(tc,"event count",queue.count);
    for (i=0;i<queue.count;++i) {
        const testEvent_t *want=tc->events+i;
        c1spClientEvent_t *got=events+i;
        unsigned id=got->leaf==C1SP_NONE && !got->token ? 77 : got->token;
        if (id!=want->token || got->type!=want->type ||
            memcmp(&got->fraction,&want->fraction,sizeof(float))) {
            fprintf(stderr,"got (%u,%u,%.9g); expected (%u,%u,%.9g)\n",id,got->type,got->fraction,
                    want->token,want->type,want->fraction);
            fail(tc,"event",i);
        }
        if (got->leaf!=C1SP_NONE && got->leaf!=got->ordinal) fail(tc,"source leaf",i);
    }
}

static void failures(void) {
    const testCase_t *tc=&cases[0];
    c1spRow_t rows[32];
    c1spClientEvent_t event;
    c1spEventQueue_t queue={&event,1,12};
    unsigned i;
    for (i=0;i<tc->count;++i) rows[i]=tc->rows[i].input;
    if (C1SP_AdvanceClient(rows,tc->count,tc->dt,lookup,(void*)tc,&queue) || queue.count)
        fail(tc,"overflow",0);
    for (i=0;i<tc->count;++i) rows[i]=tc->rows[i].input;
    if (C1SP_AdvanceClient(rows,tc->count,tc->dt,NULL,NULL,&queue) || queue.count)
        fail(tc,"missing clip resource",0);
    for (i=0;i<tc->count;++i) { rows[i]=tc->rows[i].input; rows[i].clientType=0; }
    if (!C1SP_AdvanceClient(rows,tc->count,tc->dt,NULL,NULL,&queue) || queue.count)
        fail(tc,"unregistered leaf",0);
    rows[0].firstChild=0;
    if (C1SP_AdvanceClient(rows,tc->count,tc->dt,NULL,NULL,&queue) || queue.count)
        fail(tc,"cyclic link",0);
    if (!C1SP_AdvanceClient(NULL,0,0,NULL,NULL,&queue) || queue.count) fail(tc,"empty DObj",0);
}

int main(void) {
    unsigned i,rows=0,events=0;
    for (i=0;i<sizeof(cases)/sizeof(*cases);++i) {
        run(cases+i); rows+=cases[i].count; events+=cases[i].eventCount;
    }
    failures();
    printf("%u original DObj steps, %u complete clock comparisons, %u ordered cosmetic events.\n",
           i,rows,events);
    return 0;
}
