#ifndef CG_COD1_SHARED_MG_BODY_H
#define CG_COD1_SHARED_MG_BODY_H
#include "../qcommon/cod1_shared_dobj.h"
#include "../qcommon/cod1_actor_look_tree14_defs.h"
#include "../qcommon/cod1_actor_source_pose_profile14.h"

static int CGSP_BodyInputs(const c1spRow_t *rows,unsigned count,int client,float w[2][25],float phase[2][21]) {
    static unsigned char slot[C1ASP14_CATALOG];
    static int assigned;
    unsigned i,seen[2]={0};
    if(!rows || !count || count>51 || rows[0].ordinal || rows[0].provider ||
       (client?rows[0].client:rows[0].server).currentWeight!=1) return 0;
    if(!assigned) {
        for(i=0;i<C1ALT14_NODES;++i) {
            const c1alt14Definition_t *d=c1alt14Definitions+i;
            const c1alt14Leaf_t *leaf;
            unsigned g,k;
            if(d->leaf<0)continue;
            leaf=c1alt14Leaves+d->leaf;if(leaf->mgGroup<0)continue;
            g=(unsigned)leaf->mgGroup;k=(unsigned)leaf->mgIndex;
            slot[d->ordinal]=(unsigned char)(1+25*g+4+k);
            slot[c1alt14Definitions[d->parent].ordinal]=(unsigned char)(1+25*g+1+k/7);
            slot[c1alt14Definitions[c1alt14Definitions[d->parent].parent].ordinal]=(unsigned char)(1+25*g);
        }
        assigned=1;
    }
    memset(w,0,50*sizeof(float));memset(phase,0,42*sizeof(float));
    for(i=1;i<count;++i) {
        const c1spRow_t *r=rows+i;
        const c1atl14Node_t *clock=client?&r->client:&r->server;
        unsigned n,g,k;
        if(r->provider!=C1SP_MG_MOUNTED || r->ordinal>=C1ASP14_CATALOG || !slot[r->ordinal])return 0;
        n=slot[r->ordinal]-1;g=n/25;k=n%25;
        if((seen[g]&(1u<<k)) || !(clock->currentWeight>=0&&clock->currentWeight<=1))return 0;
        seen[g]|=1u<<k;w[g][k]=clock->currentWeight;
        if(k>=4) {
            if(!r->leaf || !(clock->phase>=0 && clock->phase<=1))return 0;
            phase[g][k-4]=clock->phase;
        }
    }
    return 1;
}
#endif
