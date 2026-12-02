#ifndef CG_COD1_SHARED_POSE_ROWS_H
#define CG_COD1_SHARED_POSE_ROWS_H
#include "../qcommon/cod1_shared_dobj.h"
#include "../qcommon/cod1_actor_source_pose14.h"
#include "../qcommon/cod1_actor_scripted_bank14.h"

/* Row links belong to a particular published instance. Resource and sampler
 * ordinals belong to the immutable local animation catalog. */
static int CGSP_SourceNodes(const c1spRow_t *rows,unsigned count,int client,
                            c1asp14Decoded_t *out){
    uint16_t reachable[C1ASP14_MAX];
    unsigned n=0,at=0,i;
    uint16_t ordered[C1ASP14_MAX];
    if(!rows || !count || count>C1ASP14_CATALOG || rows[0].ordinal)return 0;
    reachable[n++]=0;
    while(at<n){
        const c1spRow_t *row=&rows[reachable[at++]];
        uint16_t child=row->firstChild;
        unsigned scanned=0;
        while(child!=C1SP_NONE){
            const c1atl14Node_t *state;
            if(child>=count || ++scanned>count || rows[child].parent!=(unsigned)(row-rows))return 0;
            state=client?&rows[child].client:&rows[child].server;
            if(!C1ASP14_Unit(state->currentWeight))return 0;
            if(C1ASP14_Positive(state->currentWeight)){
                if(n==C1ASP14_MAX)return 0;
                reachable[n++]=child;
            }
            child=rows[child].nextSibling;
        }
    }
    for(i=0;i<n;i++){
        unsigned j=i,ordinal=rows[reachable[i]].ordinal;
        if(ordinal>=C1ASP14_CATALOG)return 0;
        while(j&&rows[ordered[j-1]].ordinal>ordinal){ordered[j]=ordered[j-1];--j;}
        if(j&&rows[ordered[j-1]].ordinal==ordinal)return 0;
        ordered[j]=reachable[i];
    }
    out->count=n;out->leaves=0;
    for(i=0;i<n;i++){
        const c1spRow_t *row=rows+ordered[i];
        const c1atl14Node_t *state=client?&row->client:&row->server;
        const c1asp14Definition_t *def=c1asp14Definition+row->ordinal;
        c1ast14Node_t *node=out->node+i;
        unsigned lo=0,hi=i;
        while(lo<hi){
            unsigned mid=lo+(hi-lo)/2;
            if(rows[ordered[mid]].ordinal<def->parent)lo=mid+1;else hi=mid;
        }
        if(i && (lo>=i||ordered[lo]!=row->parent))return 0;
        node->ordinal=row->ordinal;node->parent=i?(int)lo:-1;
        node->currentWeight=state->currentWeight;node->phase=0;node->leaf=-1;
        if(!def->children){
            if(def->leaf<0||!C1ASP14_Unit(state->phase))return 0;
            node->phase=state->phase;node->leaf=(int)out->leaves;
            out->resource[out->leaves++]=(unsigned)def->leaf;
        }
    }
    return out->node[0].currentWeight==1;
}

/* The fixed-profile tree retains each slot, even when a pool row is absent.
 * Zero-weight leaves cannot contribute. The route overlay can own the phase
 * lanes at the end of the scripted transport for this frame. */
static int CGSP_FixedNodes(const c1spRow_t *rows,unsigned count,int client,
                           int overlayOwnsHighPhases,unsigned slots,c1ast14Node_t *out){
    static uint16_t byOrdinal[C1ASP14_CATALOG];
    static c1ast14Node_t layout[C1ASB14_NODES];
    static int ready;
    unsigned i;
    if(!rows||!count||count>C1ASP14_CATALOG||(slots!=C1AUT14_NODES && slots!=C1AFU14_NODES && slots!=C1ASB14_NODES))return 0;
    if(!ready){
        for(i=0;i<C1ASB14_NODES;i++){
            const c1afu14Definition_t *def=C1ASB14_Definition(i);
            byOrdinal[def->ordinal]=(uint16_t)(i+1);
            layout[i].ordinal=def->ordinal;layout[i].parent=def->parent;layout[i].leaf=def->leaf;
        }
        ready=1;
    }
    memcpy(out,layout,slots*sizeof(*out));
    for(i=0;i<count;i++){
        const c1atl14Node_t *state;
        const c1afu14Definition_t *def;
        unsigned slot;
        if(rows[i].ordinal>=C1ASP14_CATALOG)return 0;
        slot=(unsigned)byOrdinal[rows[i].ordinal]-1u;
        if(slot>=slots)continue;
        state=client?&rows[i].client:&rows[i].server;def=C1ASB14_Definition(slot);
        out[slot].currentWeight=state->currentWeight;
        if(slot<C1ASB14_BASE_NODES){
            if(def->phase>=0 && (def->phase<32 || (!overlayOwnsHighPhases && state->currentWeight>0)))
                out[slot].phase=state->phase;
        }else if(state->currentWeight>0)out[slot].phase=state->phase;
    }
    return out[0].currentWeight==1;
}
#endif
