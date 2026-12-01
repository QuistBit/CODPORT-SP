#ifndef COD1_SHARED_DOBJ_MG_BODY_H
#define COD1_SHARED_DOBJ_MG_BODY_H

#include "cod1_shared_dobj_mg.h"

/* CGTA14 samples the two real synchronized groups below an implicit unit
 * root. This root is a traversal boundary only. It owns no gameplay state. */
static unsigned C1SP_MGBodyRows(const uint16_t ordinals[2][25],const c1spMGClocks_t *mg,
                                c1spRow_t *out,unsigned capacity) {
    /* The fixed three-by-seven controller already stores its rows in native
     * sibling order. Visit each height followed by its seven leaves. */
    static const unsigned char preorder[25]={0,1,4,5,6,7,8,9,10,2,11,12,13,14,15,16,17,3,18,19,20,21,22,23,24};
    static const unsigned char parent[25]={0,0,0,0,1,1,1,1,1,1,1,2,2,2,2,2,2,2,3,3,3,3,3,3,3};
    unsigned group,k,row,count=1,previousGroup=C1SP_NONE;
    unsigned char live[25];
    if(!capacity || !mg->identity || !mg->client[0] || !mg->client[1])return 0;
    memset(out,0,sizeof(*out));
    out->server.rate=out->server.currentWeight=out->server.goalWeight=1;
    out->client=out->server;out->generation=mg->identity;
    out->firstChild=out->nextSibling=out->parent=C1SP_NONE;
    for(group=0;group<2;++group) {
        unsigned position[25],last[4];
        memset(last,0xff,sizeof(last));memset(live,0,sizeof(live));
        for(k=25;k--;) {
            const c1atl14Node_t *server=mg->server[group][k];
            if(!server || !ordinals[group][k] || ordinals[group][k]==C1SP_NONE)return 0;
            live[k]|=C1SP_MGClockPresent(server)||C1SP_MGClockPresent(mg->client[group]+k);
            if(live[k]&&k)live[parent[k]]=1;
        }
        for(row=0;row<25;++row) {
            c1spRow_t *node;
            k=preorder[row];
            if(!live[k])continue;
            if(count>=capacity)return 0;
            position[k]=count;node=out+count++;memset(node,0,sizeof(*node));
            node->parent=k?(uint16_t)position[parent[k]]:0;
            node->nextSibling=node->firstChild=C1SP_NONE;
            if(!k) {
                if(previousGroup==C1SP_NONE)out[0].firstChild=(uint16_t)position[k];
                else out[previousGroup].nextSibling=(uint16_t)position[k];
                previousGroup=position[k];
            }else {
                unsigned previous=last[parent[k]];
                if(previous==UINT_MAX)out[node->parent].firstChild=(uint16_t)position[k];
                else out[previous].nextSibling=(uint16_t)position[k];
                last[parent[k]]=position[k];
            }
            node->generation=mg->identity;node->provider=C1SP_MG_MOUNTED;
            node->ordinal=ordinals[group][k];node->server=*mg->server[group][k];node->client=mg->client[group][k];
            /* TurretAnimationLoad validates COMPLETE+NONLOOPSYNC (aim) and
             * COMPLETE+LOOPSYNC (fire), and plain rows/leaves, in the ATR. */
            if(!k)node->flags=4u|(group?1u:2u);
            if(k>=4) {node->leaf=1;node->frequency=mg->frequency[group][k-4];node->loop=(uint16_t)mg->loop[group];}
        }
    }
    return count;
}
#endif
