#ifndef COD1_SHARED_DOBJ_TRANSFER_H
#define COD1_SHARED_DOBJ_TRANSFER_H

#include "cod1_shared_dobj.h"

/* The tree owns physical XAnim rows. Rebuilding just the DObj composition
 * can retain the same tree. The caller also checks the connection session. */
static int C1SP_ClientSameTree(const c1spObject_t *a, const c1spObject_t *b) {
    /* A bare MG actor has its own serial domain, separate from generic XAnim. */
    return (a->version==1)==(b->version==1) && a->key.tree && a->key.tree==b->key.tree && a->key.epoch==b->key.epoch &&
        a->key.slot==b->key.slot && a->key.generation==b->key.generation;
}

typedef struct {
    uint16_t previousPlusOne, nextLive;
    unsigned char reachable, seen, pruned;
} c1spClientMatch_t;

/* seed is the ENGINE's latest committed preorder. Previous is the private
 * client tree of the same allocation, possibly with locally pruned links.
 * dst is independent storage for count rows. Only publish it on success.
 * Scratch has one entry per source ordinal and holds no persistent state. */
static int C1SP_ClientRebaseRows(c1spRow_t *dst,const c1spRow_t *seed,unsigned count,
        const c1spRow_t *previous,unsigned oldCount,int transfer,
        c1spClientMatch_t *scratch,unsigned ordinalCapacity) {
    unsigned i;
    if (!dst || !seed || !count || count>C1SP_NONE || oldCount>C1SP_NONE ||
        (oldCount && (!previous || previous==dst)) || !scratch || !ordinalCapacity ||
        ordinalCapacity>C1SP_NONE) return 0;
    for (i=0;i<oldCount;++i) {
        if (previous[i].ordinal>=ordinalCapacity) return 0;
        memset(scratch+previous[i].ordinal,0,sizeof(*scratch));
    }
    for (i=0;i<count;++i) {
        if (seed[i].ordinal>=ordinalCapacity) return 0;
        memset(scratch+seed[i].ordinal,0,sizeof(*scratch));
    }
    for (i=0;i<oldCount;++i) {
        unsigned ordinal=previous[i].ordinal;
        if (scratch[ordinal].previousPlusOne) return 0;
        scratch[ordinal].previousPlusOne=(uint16_t)(i+1);
    }
    if (oldCount) {
        if (previous[0].ordinal) return 0;
        scratch[0].reachable=1;
    }
    for (i=0;i<oldCount;++i) {
        unsigned last=i, child;
        if (!scratch[previous[i].ordinal].reachable) continue;
        for (child=previous[i].firstChild; child!=C1SP_NONE; child=previous[child].nextSibling) {
            if (child<=last || child>=oldCount || previous[child].parent!=i) return 0;
            scratch[previous[child].ordinal].reachable=1;
            last=child;
        }
    }
    for (i=0;i<count;++i) {
        const c1spRow_t *s=seed+i,*old;
        c1spClientMatch_t *m;
        if ((!i && (s->ordinal || s->parent!=C1SP_NONE || s->nextSibling!=C1SP_NONE)) ||
            (i && s->parent>=i) || (s->firstChild!=C1SP_NONE &&
              (s->firstChild<=i || s->firstChild>=count || seed[s->firstChild].parent!=i)) ||
            (s->nextSibling!=C1SP_NONE && (s->nextSibling<=i || s->nextSibling>=count ||
              seed[s->nextSibling].parent!=s->parent))) return 0;
        m=scratch+s->ordinal;
        if (m->seen) return 0;
        m->seen=1;
        dst[i]=*s;
        if (!m->previousPlusOne || !s->generation) continue;
        old=previous+m->previousPlusOne-1;
        if (s->provider!=old->provider || s->generation!=old->generation) continue;
        if (!m->reachable) {
            m->pruned=!s->server.currentWeight && !s->server.goalWeight &&
                (!transfer || (!s->client.currentWeight && !s->client.goalWeight));
        } else if (transfer) {
            /* 47B031..47B054 exchanged six fields. +10/+16 of the
             * physical row still hold the previous client phase/cycle. */
            dst[i].client.oldPhase=old->client.oldPhase;
            dst[i].client.oldCycle=old->client.oldCycle;
        } else {
            /* No server clock handoff occurred between these two reads. */
            dst[i].client=old->client;
        }
    }
    /* A private .93 can have released dormant leaves. Do not relink a
     * locally removed row from an unchanged server view. A new descendant
     * or a subsequently activated bank needs its ancestor again. */
    for (i=count;i--;) {
        c1spRow_t *d=dst+i;
        c1spClientMatch_t *m=scratch+d->ordinal;
        if (d->nextSibling!=C1SP_NONE) d->nextSibling=scratch[dst[d->nextSibling].ordinal].nextLive;
        if (d->firstChild!=C1SP_NONE) d->firstChild=scratch[dst[d->firstChild].ordinal].nextLive;
        m->nextLive=m->pruned && d->firstChild==C1SP_NONE ? d->nextSibling : (uint16_t)i;
    }
    return 1;
}
#endif
