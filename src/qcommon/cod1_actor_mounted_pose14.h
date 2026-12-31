#ifndef COD1_ACTOR_MOUNTED_POSE14_H
#define COD1_ACTOR_MOUNTED_POSE14_H
#include "cod1_actor_turret_tree14.h"
#include "cod1_xanim_instance.h"

/* A view of one SetTurretAnim group. The compiler builds sibling chains in
 * native order. Neither the placement descriptor nor a clip filename tells
 * GAME which yaw index is first. */
typedef struct {
    unsigned width, node[25];
} c1amp14Group_t;

static int C1AMP14_Group(const c1XAnimTree_t *tree,unsigned family,unsigned group,c1amp14Group_t *out) {
    c1amp14Group_t g={0};
    const c1agf14Topology_t *t;
    const c1agt14Definition_t *d;
    unsigned row,r,leaf,c,mode;
    if (!tree || !out || !(t=tree->topology) || !(d=tree->defs) || t->count!=tree->count ||
        t->count>C1AGF14_MAX || !family || !group || family>=t->count || group>=t->count ||
        d[group].parent!=family || d[group].children!=3 ||
        (d[group].flags!=13 && d[group].flags!=14)) return 0;
    g.node[0]=group;
    mode=d[group].flags&3u;
    row=t->first[group];
    for (r=0;r<3;r++) {
        if (row>=t->count || !row || d[row].parent!=group || d[row].flags!=mode) return 0;
        if (!r) g.width=d[row].children;
        if ((g.width!=5 && g.width!=7) || g.width!=d[row].children) return 0;
        g.node[1+r]=row;
        leaf=t->first[row];
        for (c=0;c<g.width;c++) {
            if (leaf>=t->count || !leaf || d[leaf].parent!=row || d[leaf].children ||
                d[leaf].flags || t->first[leaf]!=C1AGF14_NONE) return 0;
            g.node[4+r*g.width+c]=leaf;
            leaf=t->next[leaf];
        }
        if (leaf!=C1AGF14_NONE) return 0;
        row=t->next[row];
    }
    if (row!=C1AGF14_NONE) return 0;
    *out=g;
    return 1;
}

/* The sparse actor tree owns the server clock. Read the selected group
 * after GSC has set its knob. Stage only its height/yaw children in a
 * private journal. The selected knob keeps its exact flag, registration
 * generation and cursor. Disposal on failure belongs to the caller. */
static int C1AMP14_Select(c1XAnimTxn_t *tx,unsigned family,const c1amp14Group_t *expected,
                        const c1ar14Root_t *const bank[21],float yaw,float increment,
                        float desired,const float restart[3],c1att14Selection_t *out) {
    c1att14Tree_t t={0};
    c1att14Selection_t result;
    c1amp14Group_t g;
    unsigned i,n,count;
    const c1XAnimRow_t *row;
    if (!tx || !bank || !expected || !out || tx->failed || tx->count ||
        !C1AMP14_Group(tx->tree,family,expected->node[0],&g) ||
        memcmp(&g,expected,sizeof(g))) return 0;
    count=4+3*g.width;
    t.magic=C1ATT14_MAGIC;
    t.loop=tx->tree->defs[g.node[0]].flags&1u;
    for (i=0;i<count;i++) {
        n=g.node[i];
        row=C1XAnimRead(tx,n);
        if (!row) {
            if ((!i && !restart) || tx->tree->slots[n]) return 0;
            t.node[i].rate=1;
        } else {
            if (row->ordinal!=n || (i && (row->flag.token || row->registrationGeneration))) return 0;
            t.node[i]=row->server;
        }
        if (i>=4) {
            const c1ar14Root_t *clip=bank[i-4];
            if (!clip || clip->magic!=C1AR14_MAGIC || !(clip->flags&2u) ||
                (clip->flags&1u)!=t.loop) return 0;
            t.bank[i-4]=clip;
        }
    }
    if (restart) {
        /* A named restart needs the phase-zero children to choose its
         * notification source, even on first use. Preview the new parent
         * locally. Only the subsequent ordinary command owns its clock,
         * sibling fade, restart, cursor and registration. */
        c1atl14Node_t clock={0};
        clock.currentWeight=t.node[0].currentWeight;
        if (!C1ATL14_SetGoal(&clock,restart[0],restart[1],restart[2],0) ||
            !clock.goalWeight) return 0;
        t.node[0]=clock;
    }
    if (!C1ATT14_SelectWidth(g.width,&t,yaw,increment,desired,&result)) return 0;
    for (i=1;i<count;i++) {
        c1XAnimRow_t *edit;
        n=g.node[i];
        row=C1XAnimRead(tx,n);
        if (row ? !memcmp(&row->server,t.node+i,sizeof(row->server)) :
            (!t.node[i].goalWeight && !t.node[i].currentWeight)) continue;
        edit=C1XAnimEnsure(tx,n,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
        if (!edit) return 0;
        edit->server=t.node[i];
    }
    *out=result;
    return 1;
}
static int C1AMP14_Stage(c1XAnimTxn_t *tx,unsigned family,const c1amp14Group_t *expected,
                        const c1ar14Root_t *const bank[21],float yaw,float increment,
                        float desired,c1att14Selection_t *out) {
    return C1AMP14_Select(tx,family,expected,bank,yaw,increment,desired,NULL,out);
}
#endif
