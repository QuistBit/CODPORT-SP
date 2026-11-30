#ifndef CG_COD1_SHARED_MOUNTED_UNIFIED_H
#define CG_COD1_SHARED_MOUNTED_UNIFIED_H

#include "../qcommon/cod1_shared_dobj.h"
#include "../qcommon/cod1_actor_look_tree14.h"

/* Rows are the joint publication of the actual generic and mounted owners.
 * MG Look weighting needs 42 moving phases. The other 40 leaves are
 * single-frame assets. Absent nodes retain zero weight at their source slot. */
static int CGSP_MountedNodesUnified(const c1spRow_t *rows,unsigned count,int client,c1ast14Node_t *out){
    static c1ast14Node_t layout[C1ALT14_NODES];
    static unsigned char byOrdinal[C1ASP14_CATALOG],mg[C1ALT14_NODES];
    static int ready;
    unsigned i;
    if(!rows||!out||!count||count>C1ALT14_NODES)return 0;
    if(!ready){
        for(i=0;i<C1ALT14_NODES;i++){
            const c1alt14Definition_t *d=&c1alt14Definitions[i];
            byOrdinal[d->ordinal]=(unsigned char)(i+1);
            layout[i].ordinal=d->ordinal;layout[i].parent=d->parent;layout[i].leaf=d->leaf;
            if(d->leaf>=0&&c1alt14Leaves[d->leaf].mgGroup>=0){
                mg[i]=1;mg[d->parent]=1;mg[c1alt14Definitions[d->parent].parent]=1;
            }
        }
        ready=1;
    }
    memcpy(out,layout,sizeof(layout));
    for(i=0;i<count;i++){
        const c1spRow_t *r=rows+i;
        const c1atl14Node_t *state=client?&r->client:&r->server;
        unsigned slot;
        if(r->ordinal>=C1ASP14_CATALOG||!byOrdinal[r->ordinal])return 0;
        slot=byOrdinal[r->ordinal]-1u;
        if((mg[slot]?C1SP_MG_MOUNTED:C1SP_MG_NONE)!=r->provider||!(state->currentWeight>=0&&state->currentWeight<=1))return 0;
        out[slot].currentWeight=state->currentWeight;
        if(mg[slot]&&out[slot].leaf>=0){
            if(!(state->phase>=0&&state->phase<=1))return 0;
            out[slot].phase=state->phase;
        }
    }
    return out[0].currentWeight==1;
}
#endif

