/* Reuse the production DObj tests' composed topology and Training inputs. */
#define main run_single_bone_controls
#include "candidate-src/tools/tests/dobj_bone_query_test.c"
#undef main

static void all_rows(const c1ad14Resource_t *resource,const c1ab14Accumulator_t *all,
    const c1aw14Pose_t *dense,unsigned sparseTarget,uint64_t generation) {
    c1DObjBonePlan_t cold,fill,bad,warm;
    unsigned i,sparse;
    uint64_t revision;
    uint32_t ready[4];

    CHECK(C1DObjBonesReset(&cache,resource,generation));
    CHECK(C1DObjPlanAll(&cache,&cold) && cold.count==dense->bones);
    sparse=compare_one(sparseTarget,all,dense);
    CHECK(sparse && sparse<dense->bones);
    memcpy(ready,cache.ready,sizeof(ready));
    revision=cache.revision;
    CHECK(!C1DObjBuildBones(&cache,&cold,all));
    CHECK(C1DObjPlanAll(&cache,&fill) && fill.count==dense->bones-sparse);
    for(i=0;i<dense->bones;++i)
        CHECK((fill.lane[i]>0) != C1DObjBoneReady(&cache,i));
    gather(&fill,all);
    bad=fill;
    bad.bone[0]=bad.bone[bad.count-1];
    CHECK(!C1DObjBuildBones(&cache,&bad,compact));
    bad=fill;
    bad.count=0;
    CHECK(!C1DObjBuildBones(&cache,&bad,NULL));
    compact[fill.count-1].weight=-1;
    CHECK(!C1DObjBuildBones(&cache,&fill,compact));
    CHECK(!memcmp(cache.ready,ready,sizeof(ready)) && cache.revision==revision);
    gather(&fill,all);
    CHECK(C1DObjBuildBones(&cache,&fill,compact));
    CHECK(!memcmp(cache.pose.q,dense->q,sizeof(dense->q[0])*dense->bones));
    CHECK(!memcmp(cache.pose.matrix,dense->matrix,sizeof(dense->matrix[0])*dense->bones));
    CHECK(!C1DObjBuildBones(&cache,&fill,compact));
    revision=cache.revision;
    CHECK(C1DObjPlanAll(&cache,&warm) && !warm.count);
    CHECK(C1DObjBuildBones(&cache,&warm,NULL) && revision==cache.revision);
    CHECK(C1DObjBonesReset(&cache,resource,generation));
    CHECK(!C1DObjBuildBones(&cache,&warm,NULL));
    CHECK(C1DObjPlanAll(&cache,&cold) && cold.count==dense->bones);
    gather(&cold,all);
    CHECK(C1DObjBuildBones(&cache,&cold,compact));
    CHECK(!memcmp(cache.pose.q,dense->q,sizeof(dense->q[0])*dense->bones));
    CHECK(!memcmp(cache.pose.matrix,dense->matrix,sizeof(dense->matrix[0])*dense->bones));
    CHECK(C1DObjBonesReset(&cache,NULL,0));
    CHECK(!C1DObjPlanAll(&cache,&warm));
    printf("MASK rows=%u initial_sparse=%u additional=%u repeat=0\n",
        dense->bones,sparse,dense->bones-sparse);
}

static void live_input(void) {
    c1at14Input_t inputs[8]={0};
    c1ad14Resource_t *resource=NULL;
    unsigned i;
    FILE *f=fopen("witness.bin","rb");
    CHECK(f && fread(&witness,sizeof(witness),1,f)==1 && !fclose(f));
    for(i=0;i<witness.models;i++){
        inputs[i].modelName=witness.model[i]; inputs[i].partsName=witness.parts[i];
        inputs[i].tag=witness.attachment[i];
        inputs[i].model=read_asset(i,"model",&inputs[i].modelBytes);
        inputs[i].parts=read_asset(i,"parts",&inputs[i].partsBytes);
    }
    CHECK(C1AD14_Create(inputs,witness.models,&resource));
    all_rows(resource,witness.accum,&witness.pose,witness.bone,witness.generation);
    C1AD14_Free(resource);
    for(i=0;i<witness.models;i++){
        free((void *)inputs[i].model);
        free((void *)inputs[i].parts);
    }
}

int main(int argc,char **argv) {
    c1aw14Pose_t dense;
    CHECK(run_single_bone_controls(argc,argv)==0);
    CHECK(C1AD14_Build(&synthetic,accum,127,&dense));
    all_rows(&synthetic,accum,&dense,124,99);
    if(argc==2 && !strcmp(argv[1],"--witness")) live_input();
    return 0;
}
