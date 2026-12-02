/* Included into the archived x86 harness with its full-pose and GAME oracles. */
#include "cod1_dobj_bone_query.h"

static unsigned queryPlans, queryHits, queryRows, queryEyeRows, queryDuplicates;
static double queryNativeQuat, queryNativeAxis, queryNativePos, queryGameTag, queryMovedTag;

static void CheckNear(const float *actual,const float *expected,unsigned count,double tolerance,double *maximum){
    unsigned i;
    for(i=0;i<count;i++){
        double error=fabs((double)actual[i]-expected[i]);
        CHECK(error<=tolerance);
        if(error>*maximum)*maximum=error;
    }
}

static void PopulateQuery(c1DObjBones_t *bones,const c1ast14Bank_t *bank,
                          const c1ast14Node_t *nodes,unsigned nodeCount,unsigned target,
                          const c1ab14Accumulator_t *full,const c1aw14Pose_t *pose,const c1aw14Pose_t *retail){
    const c1dtTopology_t *top=&bones->resource->assembly->topology;
    c1DObjBonePlan_t plan;
    c1ab14Accumulator_t compact[128];
    unsigned char needed[128]={0};
    unsigned ordinal,i,count=0;
    int at=(int)target;
    while(at>=0&&!C1DObjBoneReady(bones,(unsigned)at)){
        const c1dtBone_t *bone=top->bones+at;
        CHECK(!needed[at]);
        needed[at]=1;count++;
        at=bone->duplicateBone>=0?bone->duplicateBone:bone->parentBone;
    }
    CHECK(C1DObjPlanBone(bones,target,&plan)&&plan.count==count);
    for(ordinal=0;ordinal<128;ordinal++){
        if(needed[ordinal]){
            unsigned lane=plan.lane[ordinal];
            CHECK(lane>=1 && lane<=count && plan.bone[lane-1]==ordinal);
        }else CHECK(!plan.lane[ordinal]);
    }
    if(!count){
        uint64_t revision=bones->revision;
        CHECK(C1DObjBuildBones(bones,&plan,NULL)&&revision==bones->revision);
        queryHits++;return;
    }
    memset(compact,0xcd,sizeof(compact));
    CHECK(C1AST14_SampleBones(bank,nodes,nodeCount,plan.lane,count,compact,count));
    for(i=0;i<count;i++){
        ordinal=plan.bone[i];
        CHECK(!memcmp(compact+i,full+ordinal,sizeof(*compact)));
    }
    if(count<128){
        unsigned char sentinel[sizeof(*compact)];
        memset(sentinel,0xcd,sizeof(sentinel));
        CHECK(!memcmp(compact+count,sentinel,sizeof(sentinel)));
    }
    CHECK(C1DObjBuildBones(bones,&plan,compact));
    queryPlans++;queryRows+=count;
    for(i=0;i<count;i++){
        ordinal=plan.bone[i];
        CHECK(C1DObjBoneReady(bones,ordinal));
        CHECK(!memcmp(bones->pose.q[ordinal],pose->q[ordinal],sizeof(pose->q[ordinal])));
        CHECK(!memcmp(bones->pose.matrix[ordinal],pose->matrix[ordinal],sizeof(pose->matrix[ordinal])));
        CheckNear(bones->pose.q[ordinal],retail->q[ordinal],4,1e-5,&queryNativeQuat);
        CheckNear(bones->pose.matrix[ordinal],retail->matrix[ordinal],12,1e-5,&queryNativeAxis);
        CheckNear(bones->pose.matrix[ordinal]+12,retail->matrix[ordinal]+12,4,.001,&queryNativePos);
    }
}

static void TestBoneQuery(unsigned sample,const c1ad14Resource_t *resource,const c1ast14Bank_t *bank,
                          const c1ast14Node_t *nodes,unsigned nodeCount,const c1ab14Accumulator_t *full,
                          const c1aw14Pose_t *pose,const c1aw14Pose_t *retail,const c1aw14Pose_t *placed,
                          const float origin[3],const float angles[3],const float game[16],unsigned eye){
    const c1dtTopology_t *top=&resource->assembly->topology;
    c1DObjBones_t bones={0};
    c1DObjBonePlan_t eyePlan;
    c1aw14Pose_t moved;
    float matrix[16],second[16],newOrigin[3],newAngles[3];
    unsigned i,duplicates=0,canonical=0,eyeBits=0;
    uint64_t revision;
    CHECK(top->boneCount==98 && pose->bones==98);
    CHECK(C1DObjBonesReset(&bones,resource,(uint64_t)sample+1));
    CHECK(C1DObjPlanBone(&bones,eye,&eyePlan)&&eyePlan.count>0&&eyePlan.count<top->boneCount);
    PopulateQuery(&bones,bank,nodes,nodeCount,eye,full,pose,retail);
    for(i=0;i<top->boneCount;i++){
        int ready=C1DObjBoneReady(&bones,i);
        CHECK(!!ready==!!eyePlan.lane[i]);
        eyeBits+=!!ready;
    }
    CHECK(eyePlan.count==eyeBits);queryEyeRows+=eyeBits;
    CHECK(C1DObjWorldTag(&bones,eye,origin,angles,matrix));
    CheckNear(matrix,game,12,1e-5,&queryGameTag);
    CheckNear(matrix+12,game+12,4,.001,&queryGameTag);
    CheckNear(matrix,placed->matrix[eye],12,1e-5,&queryMovedTag);
    CheckNear(matrix+12,placed->matrix[eye]+12,4,.001,&queryMovedTag);
    revision=bones.revision;
    PopulateQuery(&bones,bank,nodes,nodeCount,eye,full,pose,retail);
    CHECK(C1DObjWorldTag(&bones,eye,origin,angles,second)&&!memcmp(matrix,second,sizeof(matrix)));
    for(i=0;i<3;i++){
        newOrigin[i]=origin[i]+(float)((int)i*6+1);
        newAngles[i]=angles[i]+(float)((int)i*13+5);
    }
    CHECK(C1AW14_Place(retail,newOrigin,newAngles,&moved));
    CHECK(C1DObjWorldTag(&bones,eye,newOrigin,newAngles,second)&&memcmp(matrix,second,sizeof(matrix)));
    CheckNear(second,moved.matrix[eye],12,1e-5,&queryMovedTag);
    CheckNear(second+12,moved.matrix[eye]+12,4,.001,&queryMovedTag);
    CHECK(revision==bones.revision);
    for(i=0;i<top->boneCount;i++){
        const c1dtBone_t *b=top->bones+i;
        const char *name=top->models[b->modelIndex].resource->skeleton.boneName[b->localBone];
        int result=C1AT14_Find(resource->assembly,name);
        if(b->duplicateBone>=0){CHECK(result==b->duplicateBone);duplicates++;continue;}
        CHECK(result==(int)i);canonical++;
        if(i!=eye)PopulateQuery(&bones,bank,nodes,nodeCount,i,full,pose,retail);
    }
    CHECK(canonical==94 && duplicates==4);
    for(i=0;i<top->boneCount;i++)if(top->bones[i].duplicateBone>=0){
        PopulateQuery(&bones,bank,nodes,nodeCount,i,full,pose,retail);
        CHECK(!memcmp(bones.pose.matrix[i],bones.pose.matrix[top->bones[i].duplicateBone],64));
    }
    for(i=0;i<top->boneCount;i++)CHECK(C1DObjBoneReady(&bones,i));
    queryDuplicates+=duplicates;
    if(sample+1==capturedTagCount){
        CHECK(sample+1==150 && queryRows==150*98 && queryDuplicates==150*4);
        printf("REQUESTED cases=%u eyeRows=%u allRows=%u builtPlans=%u hits=%u duplicateRows=%u "
               "nativeQ=%.9g nativeAxis=%.9g nativePos=%.9g gameTag=%.9g placedTag=%.9g\n",
               sample+1,queryEyeRows,queryRows,queryPlans,queryHits,queryDuplicates,
               queryNativeQuat,queryNativeAxis,queryNativePos,queryGameTag,queryMovedTag);
    }
}
