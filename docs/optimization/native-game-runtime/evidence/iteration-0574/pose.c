/* Independent pre-playback input to GAME, using the single-model server bone plan. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <assert.h>
#include <string.h>
#include <math.h>
#include <io.h>
#include <fcntl.h>
#include "cod1_actor_world14.h"
#include "cod1_dobj_bone_query.h"
static c1DObjBones_t bones;
static c1dtTopology_t topology;
static c1mrResource_t model;
int main(void){
    unsigned char head[80],parts[124];
    c1aw14Skeleton_t*raw=NULL;
    c1dtModelInput_t in={0};
    c1DObjSingle_t one={0};
    c1DObjBonePlan_t plan={0};
    c1ab14Accumulator_t compact[128]={0};
    _set_error_mode(_OUT_TO_STDERR);
    assert(_setmode(_fileno(stdin),_O_BINARY)>=0&&_setmode(_fileno(stdout),_O_BINARY)>=0);
    assert(fread(head,1,sizeof(head),stdin)==80&&fread(parts,1,sizeof(parts),stdin)==124);
    assert(C1MR_DecodeResource("xmodel/chessgame_animnode",head,80,"chessgame_animnode1",parts,124,&model));
    assert(C1AW14_Decode(parts,124,&raw));
    in.resource=&model;in.tagName="";
    assert(C1DT_Build(&in,1,&topology)==C1DT_OK&&topology.boneCount==3);
    one.top=&topology;one.bindQ=raw->bindQ;one.count=topology.boneCount;
    int index=C1DT_FindBone(&topology,"tag_crate");assert(index==2);
    assert(C1DObjBonesResetSingle(&bones,&one,7));
    assert(C1DObjPlanBone(&bones,index,&plan)&&plan.count==2);
    assert(C1DObjBuildBones(&bones,&plan,compact));
    assert(fwrite(bones.pose.matrix[index],4,16,stdout)==16);
    C1AW14_Free(raw);
    return 0;
}
