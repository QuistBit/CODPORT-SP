#ifndef CG_COD1_SHARED_MOUNTED_ROWS_H
#define CG_COD1_SHARED_MOUNTED_ROWS_H

#include "../qcommon/cod1_shared_dobj.h"
#include "../qcommon/cod1_actor_look_tree14.h"
#include "cod1_turret_actor_pose14.h"

/* The two synchronized MG groups own their roots, height rows and leaves.
 * The remaining table entries, including the ancestors above both groups,
 * belong to the actor's generic instance. */
typedef struct {
    c1ast14Node_t nodes[C1ALT14_NODES];
    unsigned groupSlot[2][25];
} cgspMountedProfile_t;

static int CGSP_MountedProfile(cgspMountedProfile_t *profile){
    unsigned group,index,i;
    unsigned used[2]={0,0};
    memset(profile,0,sizeof(*profile));
    for(i=0;i<C1ALT14_NODES;i++){
        const c1alt14Definition_t *d=c1alt14Definitions+i;
        const c1alt14Leaf_t *leaf;
        c1ast14Node_t *out=profile->nodes+i;
        out->ordinal=d->ordinal;out->parent=d->parent;out->leaf=d->leaf;
        if(d->leaf<0)continue;
        leaf=c1alt14Leaves+d->leaf;
        if(leaf->mgGroup<0)continue;
        group=(unsigned)leaf->mgGroup;index=(unsigned)leaf->mgIndex;
        if(group>=2||index>=21||(used[group]&(1u<<index))||
           d->parent<0||c1alt14Definitions[d->parent].parent<0)return 0;
        used[group]|=1u<<index;
        profile->groupSlot[group][0]=(unsigned)c1alt14Definitions[d->parent].parent;
        profile->groupSlot[group][1+index/7]=(unsigned)d->parent;
        profile->groupSlot[group][4+index]=i;
    }
    return used[0]==0x1fffffu&&used[1]==0x1fffffu;
}

static int CGSP_MountedNodes(const cgspMountedProfile_t *profile,
                             const c1spRow_t *rows,unsigned count,int client,
                             const c1atl14Node_t *const groups[2],c1ast14Node_t *out){
    unsigned i,group;
    if(!profile||!rows||!count||!groups||!groups[0]||!groups[1]||!out)return 0;
    memcpy(out,profile->nodes,sizeof(profile->nodes));
    for(i=0;i<count;i++){
        unsigned lo=0,hi=C1ALT14_NODES;
        const c1atl14Node_t *state=client?&rows[i].client:&rows[i].server;
        while(lo<hi){
            unsigned mid=(lo+hi)/2;
            if(c1alt14Definitions[mid].ordinal<rows[i].ordinal)lo=mid+1;else hi=mid;
        }
        if(lo==C1ALT14_NODES||c1alt14Definitions[lo].ordinal!=rows[i].ordinal){
            if(rows[i].leaf&&(state->currentWeight||state->goalWeight))return 0;
            continue;
        }
        if(!(state->currentWeight>=0 && state->currentWeight<=1))return 0;
        out[lo].currentWeight=state->currentWeight;
    }
    for(group=0;group<2;group++){
        for(i=0;i<25;i++){
            const c1atl14Node_t *state=groups[group]+i;
            c1ast14Node_t *target=out+profile->groupSlot[group][i];
            if(!(state->currentWeight>=0&&state->currentWeight<=1))return 0;
            target->currentWeight=state->currentWeight;
            if(i>=4){
                if(!(state->phase>=0&&state->phase<=1))return 0;
                target->phase=state->phase;
            }
        }
    }
    return out[0].currentWeight==1;
}

/* Wire 1 submits only the base body. Its renderer attaches the other models
 * after submission and owns their remap. Both MG groups supply all inputs. */
static int CGSP_MountedBody(const cgta14Bank_t *bank,const c1aw14Skeleton_t *body,
                            const c1atl14Node_t *const groups[2],c1aw14Pose_t *pose){
    c1ab14Accumulator_t accumulated[128];
    float weights[2][25],phases[2][21];
    unsigned g,i;
    if(!bank||!body||!groups||!groups[0]||!groups[1]||!pose)return 0;
    for(g=0;g<2;g++)for(i=0;i<25;i++){
        weights[g][i]=groups[g][i].currentWeight;
        if(i>=4)phases[g][i-4]=groups[g][i].phase;
    }
    return CGTA14_Sample(bank,weights,phases,accumulated,128)&&C1AW14_Build(body,accumulated,bank->bones,pose);
}
#endif

