/* Exercise the GAME active-row root collector against the dense ENGINE112
 * projection, including signed root translation, loop wrap and mixed weights. */
#include <assert.h>
#include <stdio.h>
#include "cod1_actor_general_root_interval14.h"
#include "cod1_xanim_instance.h"
enum { COUNT=121, CLIPS=8 };
static c1agt14Definition_t cod1GenericDefinitions[COUNT];
static c1agf14Topology_t cod1GenericTopology;
static c1ar14Root_t clips[CLIPS];
static const c1ar14Root_t *roots[COUNT];
static const c1ar14Root_t *ActorLocomotionRoot(unsigned n){return roots[n];}
#include "game_root_nodes.inc"

int main(void){
    c1atl14Node_t nodes[COUNT]={0};
    unsigned order[COUNT],i,trial,goal,hits=0,misses=0;
    for(i=0;i<CLIPS;i++){
        c1ar14Root_t *r=clips+i;
        r->magic=C1AR14_MAGIC;r->flags=2+(i&1);r->frames=4;r->serializedFrames=4+(i&1);
        r->intervals=r->serializedFrames-1;r->rotationKeys=r->translationKeys=2;
        r->rotationIndex[1]=r->translationIndex[1]=(uint16_t)r->intervals;
        r->rotation[0][1]=32767;r->rotation[1][0]=(int16_t)(311*i);
        r->rotation[1][1]=31621;r->translation[1][0]=3.5f*i-13;
        r->translation[1][1]=1.75f*i;r->translation[1][2]=6.25f-i;
    }
    for(i=0;i<COUNT;i++){
        unsigned parent=i?(i-1)/3:0;order[i]=COUNT-1-i;
        cod1GenericDefinitions[i].parent=parent;
        if(i)cod1GenericDefinitions[parent].children++;
    }
    assert(C1AGF14_Build(cod1GenericDefinitions,COUNT,order,&cod1GenericTopology));
    for(trial=0;trial<140;trial++){
        c1XAnimTree_t tree={0};c1XAnimTxn_t tx;
        assert(C1XAnimInit(&tree,cod1GenericDefinitions,&cod1GenericTopology));
        assert(C1XAnimStart(&tx,&tree));
        for(i=0;i<COUNT;i++){
            c1atl14Node_t *n=nodes+i;unsigned seed=trial*13+i*7+i/5;
            memset(n,0,sizeof(*n));n->rate=1;
            n->goalWeight=seed%7<4?(float)(1+seed%5)/5:0;
            n->currentWeight=seed%11<6?(float)(1+seed%3)/3:0;
            n->phase=(seed%13)/12.f;n->oldPhase=(seed%9)/8.f;
            roots[i]=cod1GenericDefinitions[i].children || (trial%17==0&&i%9==0)?NULL:clips+(i%CLIPS);
            if(n->goalWeight||n->currentWeight||!i){
                c1XAnimRow_t *row=C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
                assert(row);row->server=*n;
            }
        }
        assert(C1XAnimCommit(&tx));
        for(goal=0;goal<2;goal++){
            c1agr14Projection_t old={0},fresh={0};c1ari14Result_t a,b;
            int control=C1AGR14_Project(cod1GenericDefinitions,nodes,roots,COUNT,goal,&old);
            int native=MotionActiveRootNodes(nodes,&tree,0,-1,0,goal,&fresh)&&fresh.leaves;
            assert(control==native);
            if(!control){misses++;continue;}
            assert(old.leaves==fresh.leaves&&old.count==fresh.count);
            assert(C1ARI14_Interval(old.roots,old.leaves,old.nodes,old.count,goal,&a));
            assert(C1ARI14_Interval(fresh.roots,fresh.leaves,fresh.nodes,fresh.count,goal,&b));
            assert(!memcmp(&a,&b,sizeof(a)));hits++;
        }
        C1XAnimDestroy(&tree);
    }
    assert(hits>0&&misses>0);
    printf("GAME root interval: %u bit-exact displacements and rotations, %u equivalent refusals\n",hits,misses);
    return 0;
}
