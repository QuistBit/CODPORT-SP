#ifndef COD1_SHARED_DOBJ_MG_H
#define COD1_SHARED_DOBJ_MG_H
#include "cod1_shared_dobj_export.h"
#include "cod1_actor_look_tree14_defs.h"

/* One generic_human definition. Fifty of its ordinals have an independent
 * numeric owner while mounted. Look and all common parents remain generic. */
typedef struct {
    int cell[C1ALT14_NODES],first[C1ALT14_NODES],next[C1ALT14_NODES];
    unsigned preorder[C1ALT14_NODES];
} c1spMGLayout_t;

static int C1SP_MGLayout(c1spMGLayout_t *p,const c1XAnimTree_t *tree,const unsigned map[2][25]) {
    unsigned i,g,k,n=0;
    int current=0;
    memset(p,0xff,sizeof(*p));
    for (i=0;i<C1ALT14_NODES;++i) {
        const c1alt14Definition_t *d=c1alt14Definitions+i;
        int *link;
        if (d->ordinal>=tree->count) return 0;
        if (!i) continue;
        if (d->parent<0 || d->parent>=(int)i || tree->defs[d->ordinal].parent!=c1alt14Definitions[d->parent].ordinal) return 0;
        link=p->first+d->parent;
        while (*link>=0 && tree->topology->order[c1alt14Definitions[*link].ordinal]<tree->topology->order[d->ordinal])
            link=p->next+*link;
        p->next[i]=*link;*link=(int)i;
    }
    for(g=0;g<2;++g) for(k=0;k<25;++k) {
        for(i=0;i<C1ALT14_NODES && c1alt14Definitions[i].ordinal!=map[g][k];++i) {}
        if (i==C1ALT14_NODES || p->cell[i]>=0) return 0;
        p->cell[i]=(int)(g*25+k);
        if (k>=4) {
            int leaf=c1alt14Definitions[i].leaf;
            if (leaf<0 || c1alt14Leaves[leaf].mgGroup!=(int)g || c1alt14Leaves[leaf].mgIndex!=(int)k-4) return 0;
        }
    }
    while (current>=0) {
        p->preorder[n++]=(unsigned)current;
        if (p->first[current]>=0) { current=p->first[current];continue; }
        while (current>=0 && p->next[current]<0) current=c1alt14Definitions[current].parent;
        if (current>=0) current=p->next[current];
    }
    return n==C1ALT14_NODES;
}

typedef struct {
    const c1atl14Node_t *server[2][25];
    const c1atl14Node_t *client[2]; /* most recent real six-field transfer */
    const float *frequency[2];
    unsigned loop[2];
    uint64_t identity;
} c1spMGClocks_t;

static int C1SP_MGClockPresent(const c1atl14Node_t *n) {
    return n->currentWeight || n->goalWeight || n->remaining || n->phase || n->oldPhase ||
        n->cycle || n->oldCycle || n->rate!=1.0f;
}

/* The producer validated the server pose while building its wire. A live
 * client registration or client-only leaf outside this profile also prevents
 * a full sidecar. Visit materialized nodes without scanning the entire ATR. */
static int C1SP_MGClosure(const c1XAnimTree_t *tree,float genericDt) {
    unsigned n=0;
    do {
        const c1XAnimRow_t *r=C1XAnimGet(tree,n);
        if(!r)return 0;
        if(!tree->defs[n].children && (r->flag.clientType || r->client.currentWeight || r->client.goalWeight ||
           r->server.currentWeight || r->server.goalWeight)) {
            unsigned lo=0,hi=C1ALT14_NODES;
            while(lo<hi) {
                unsigned mid=lo+(hi-lo)/2;
                if(c1alt14Definitions[mid].ordinal<n)lo=mid+1;else hi=mid;
            }
            if(lo==C1ALT14_NODES || c1alt14Definitions[lo].ordinal!=n) {
                c1atl14Node_t clock=r->server;
                if(r->flag.clientType || r->client.currentWeight || r->client.goalWeight ||
                   !C1ATL14_AdvanceWeight(&clock,genericDt) || clock.currentWeight || clock.goalWeight) return 0;
            }
        }
        if(r->firstChild!=C1SP_NONE){n=r->firstChild;continue;}
        while(n && r->nextSibling==C1SP_NONE) { n=tree->defs[n].parent;r=C1XAnimGet(tree,n);if(!r)return 0; }
        n=r->nextSibling;
    } while(n!=C1SP_NONE);
    return 1;
}

/* No input is mutated. A sample made ahead of the generic actor's tick
 * advances only its weights, exactly as G_Cod1ActorGenericSample does.
 * MG server clocks have already reached their own published sample tick. */
static unsigned C1SP_MGRows(const c1spMGLayout_t *p,const c1XAnimTree_t *tree,const c1spMGClocks_t *mg,
                           const c1atl14Node_t *generic,float genericDt,c1spRow_t *out,unsigned capacity) {
    unsigned char present[C1ALT14_NODES]={0};
    uint16_t slot[C1ALT14_NODES],last[C1ALT14_NODES];
    unsigned i,j,n=0;
    if (!mg->identity || !mg->client[0] || !mg->client[1] || !C1ATL14_Finite(genericDt) || genericDt<0) return 0;
    if(!C1SP_MGClosure(tree,genericDt))return 0;
    for(i=C1ALT14_NODES;i--;) {
        const c1alt14Definition_t *d=c1alt14Definitions+i;
        int cell=p->cell[i];
        if(cell>=0) {
            const c1atl14Node_t *s=mg->server[cell/25][cell%25],*c=mg->client[cell/25]+cell%25;
            if(!s) return 0;
            present[i]|=C1SP_MGClockPresent(s)||C1SP_MGClockPresent(c);
        } else present[i]|=C1XAnimGet(tree,d->ordinal)!=NULL;
        if(present[i] && i) present[d->parent]=1;
    }
    if (!present[0]) return 0;
    memset(last,0xff,sizeof(last));
    for(i=0;i<C1ALT14_NODES;++i) {
        const c1alt14Definition_t *d;
        const c1XAnimRow_t *physical;
        c1spRow_t *dest;
        int cell;
        j=p->preorder[i];if(!present[j]) continue;
        if(n==capacity) return 0;
        d=c1alt14Definitions+j;physical=C1XAnimGet(tree,d->ordinal);cell=p->cell[j];slot[j]=(uint16_t)n;
        dest=out+n++;memset(dest,0,sizeof(*dest));dest->ordinal=(uint16_t)d->ordinal;
        dest->firstChild=dest->nextSibling=C1SP_NONE;dest->parent=j ? slot[d->parent] : C1SP_NONE;
        if(j) {
            if(last[d->parent]==C1SP_NONE) out[dest->parent].firstChild=slot[j];
            else out[last[d->parent]].nextSibling=slot[j];
            last[d->parent]=slot[j];
        }
        dest->flags=(uint16_t)tree->defs[d->ordinal].flags;dest->leaf=d->leaf>=0;
        if(physical) { dest->clientType=physical->flag.clientType;dest->descendant=physical->flag.descendant; }
        if(cell>=0) {
            unsigned g=(unsigned)cell/25,k=(unsigned)cell%25;
            dest->provider=C1SP_MG_MOUNTED; /* survives transfer of ownership to the actor */
            dest->generation=mg->identity;
            dest->server=*mg->server[g][k];dest->client=mg->client[g][k];
            if(k>=4) {dest->frequency=mg->frequency[g][k-4];dest->loop=(uint16_t)mg->loop[g];}
        } else if(physical) {
            dest->generation=physical->generation;dest->server=physical->server;dest->client=physical->client;
            if(genericDt && !C1ATL14_AdvanceWeight(&dest->server,genericDt)) return 0;
            /* The 40 Look leaves in this profile are validated one-frame nonlooping clips. */
        } else {
            /* MG can activate before a generic parent was materialized. The
             * published read view supplies this actor's actual dormant row. */
            if(!generic || d->leaf>=0) return 0;
            dest->server=generic[d->ordinal];
            if(dest->server.currentWeight || dest->server.goalWeight) return 0;
        }
    }
    return n;
}
#endif
