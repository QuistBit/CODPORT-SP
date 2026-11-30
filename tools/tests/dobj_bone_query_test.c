#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../src/qcommon/cod1_dobj_bone_query.h"
#include "../../src/game/gsc_host/g_cod1_actor_tag_matrix584.h"
#include "../../src/qcommon/cod1_actor_prone_pose_apply14.h"

#define COD1_ACTOR_CAPACITY 2
#include "../../src/game/gsc_host/g_cod1_actor_dobj_bones.h"

#define CHECK(x) do { if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);} } while(0)
static c1DObjBones_t cache;
static c1ab14Accumulator_t accum[128],compact[128];
static c1at14Resource_t assembly;
static c1aw14Skeleton_t raw[3];
static c1ad14Resource_t synthetic;
static const float origin[3]={-512,43.5f,128},angles[3]={15,117.625f,-36};

static void setup(void){
    unsigned i,j,k,counts[3]={120,5,2};c1dtModelInput_t inputs[3];
    assembly.count=3;synthetic.assembly=&assembly;
    strcpy(assembly.tag[2],"body_42");
    for(i=0;i<3;i++){
        c1mrResource_t *part=assembly.part+i;
        sprintf(part->modelName,"model_%u",i);sprintf(part->partsName,"parts_%u",i);
        part->skeleton.boneCount=counts[i];part->skeleton.rootCount=1;
        for(j=0;j<counts[i];j++){
            sprintf(part->skeleton.boneName[j],"%s_%u",i?"attachment":"body",j+i*16);
            part->skeleton.parent[j]=j?(i?j-1:(j-1)/2):-1;
            for(k=0;k<3;k++)part->skeleton.local[j].p[k]=(float)((int)j-3*(int)k)*.03125f;
            raw[i].bindQ[j][3]=1;
        }
        if(i==1){
            strcpy(part->skeleton.boneName[0],"body_47");
            strcpy(part->skeleton.boneName[2],"body_85");
        }
        raw[i].source=part->skeleton;raw[i].magic=C1AW14_MAGIC;synthetic.raw[i]=raw+i;
        inputs[i].resource=part;inputs[i].tagName=assembly.tag[i];
    }
    CHECK(C1DT_Build(inputs,3,&assembly.topology)==C1DT_OK);
    CHECK(assembly.topology.boneCount==127&&assembly.topology.bones[122].duplicateBone==85);
    for(i=0;i<127;i++)if(i%5){
        accum[i].q[0]=.00125f*i;accum[i].q[2]=-.003f*(i%13);accum[i].q[3]=.9375f;
        accum[i].t[0]=i*.0625f;accum[i].t[1]=-.015625f*i;accum[i].t[2]=.0078125f*i;
        accum[i].weight=.5f;
    }
}

static void gather(const c1DObjBonePlan_t *plan,const c1ab14Accumulator_t *all){
    unsigned i;
    memset(compact,0,sizeof(compact));
    for(i=0;i<plan->count;i++){
        CHECK(plan->lane[plan->bone[i]]==i+1);
        compact[i]=all[plan->bone[i]];
    }
}

static unsigned compare_one(unsigned n,const c1ab14Accumulator_t *all,const c1aw14Pose_t *full){
    c1DObjBonePlan_t plan;float want[16],got[16];
    unsigned i;
    CHECK(C1DObjPlanBone(&cache,n,&plan));
    gather(&plan,all);
    CHECK(C1DObjBuildBones(&cache,&plan,plan.count?compact:NULL));
    for(i=0;i<plan.count;i++){
        unsigned j=plan.bone[i];
        CHECK(C1DObjBoneReady(&cache,j));
        CHECK(!memcmp(full->q[j],cache.pose.q[j],16));
        CHECK(!memcmp(full->matrix[j],cache.pose.matrix[j],64));
    }
    CHECK(C1AW584_TagMatrix(full,origin,angles,n,want)&&C1DObjWorldTag(&cache,n,origin,angles,got));
    CHECK(!memcmp(want,got,sizeof(got)));
    return plan.count;
}

/* The published GAME key distinguishes pose, controllers, composition and
 * resource generations independently of entity placement and the client. */
static void game_owner_checks(void){
    c1ad14Resource_t alias=synthetic;
    C1ActorBoneKey key={0};
    c1DObjBonePlan_t old;
    c1DObjBones_t *a,*b;
    uint64_t first;
    key.epoch=1;key.entityGeneration=3;key.treeOwner=4;key.pose=1;key.topology=7;
    a=ActorServerBonesFor(0,&synthetic,&key);CHECK(a);
    CHECK(C1DObjPlanBone(a,0,&old)&&old.count==1&&C1DObjBuildBones(a,&old,accum));
    first=a->generation;
    b=ActorServerBonesFor(1,&synthetic,&key);
    CHECK(a!=b && C1DObjBoneReady(a,0) && !C1DObjBoneReady(b,0));
    CHECK(ActorServerBonesFor(0,&synthetic,&key)==a && a->generation==first && C1DObjBoneReady(a,0));
    CHECK(C1DObjPlanBone(a,124,&old));
    key.controller[5]=2.5f;
    CHECK(ActorServerBonesFor(0,&synthetic,&key)==a && a->generation>first && !C1DObjBoneReady(a,0));
    CHECK(!C1DObjBuildBones(a,&old,accum));
    first=a->generation;key.pose++;
    CHECK(ActorServerBonesFor(0,&synthetic,&key)==a && a->generation==first+1);
    key.topology++;
    CHECK(ActorServerBonesFor(0,&alias,&key)==a && a->generation==first+2);
    CHECK(C1DObjPlanBone(a,124,&old));ActorFaceBonesRetire(0);
    CHECK(!a->resource && !C1DObjBuildBones(a,&old,accum));
    key.entityGeneration++;key.treeOwner++;key.epoch++;
    CHECK(ActorServerBonesFor(0,&synthetic,&key)==a && !C1DObjBoneReady(a,124));
    CHECK(!C1DObjBuildBones(a,&old,accum));
    ActorFaceBonesRetire(0);ActorFaceBonesRetire(1);
}
static void synthetic_checks(void){
    c1DObjBonePlan_t plan,old; c1aw14Pose_t full; unsigned i;
    uint32_t mask[4]; float invalid,unavailable[16]={0};
    uint32_t nan=UINT32_C(0x7fc00000);memcpy(&invalid,&nan,4);
    setup();CHECK(C1AD14_Build(&synthetic,accum,127,&full));
    CHECK(C1DObjBonesReset(&cache,&synthetic,99));
    CHECK(C1DObjPlanBone(&cache,126,&old));
    CHECK(compare_one(124,accum,&full)>1);
    CHECK(!C1DObjBoneReady(&cache,120)&&!C1DObjBoneReady(&cache,121));
    CHECK(C1DObjBoneReady(&cache,85)&&C1DObjBoneReady(&cache,122));
    CHECK(!C1DObjBuildBones(&cache,&old,compact));
    CHECK(compare_one(124,accum,&full)==0&&compare_one(85,accum,&full)==0);
    CHECK(C1DObjPlanBone(&cache,126,&plan)&&plan.count>1);
    gather(&plan,accum);memcpy(mask,cache.ready,sizeof(mask));compact[plan.count-1].weight=invalid;
    CHECK(!C1DObjBuildBones(&cache,&plan,compact)&&!memcmp(mask,cache.ready,sizeof(mask)));
    CHECK(!C1DObjWorldTag(&cache,126,origin,angles,unavailable));
    CHECK(!unavailable[0]&&!unavailable[15]);
    CHECK(!memcmp(full.matrix[85],cache.pose.matrix[85],64));
    CHECK(compare_one(126,accum,&full)>1);
    for(i=0;i<127;i++)compare_one((i*41+5)%127,accum,&full);
    for(i=0;i<127;i++)CHECK(C1DObjBoneReady(&cache,i));
    CHECK(C1DObjPlanBone(&cache,85,&old)&&!old.count);
    CHECK(C1DObjBonesReset(&cache,&synthetic,99));CHECK(!C1DObjBuildBones(&cache,&old,NULL));
    CHECK(!C1DObjBoneReady(&cache,85));
    CHECK(C1DObjPlanBone(&cache,85,&old)&&old.count);
    CHECK(C1DObjBonesReset(&cache,&synthetic,100));CHECK(!C1DObjBuildBones(&cache,&old,compact));
    CHECK(C1DObjPlanBone(&cache,85,&old));
    CHECK(C1DObjBonesReset(&cache,NULL,0)&&!C1DObjBuildBones(&cache,&old,compact));
    puts("127 physical bones: cold, warm, changed branches, duplicate source, explicit attachment, failed build, stale plans and reset match dense matrices");
}

/* Read only the model/pose prefix of the frozen live Training witness. */
typedef struct {
    unsigned magic,tick,slot,generation,kind,models,bone,bones;
    char name[128],model[8][128],parts[8][128],attachment[8][128];
    float origin[3],angles[3],world[16];
    c1ab14Accumulator_t accum[128];
    c1aw14Pose_t pose;
} WitnessPrefix;
static WitnessPrefix witness;

static void *read_asset(unsigned i,const char *kind,size_t *length){
    char name[32];long n;void *data;FILE *f;
    sprintf(name,"%u.%s",i,kind);f=fopen(name,"rb");CHECK(f);
    CHECK(!fseek(f,0,SEEK_END)&&(n=ftell(f))>0&&!fseek(f,0,SEEK_SET));
    data=malloc((size_t)n);CHECK(data&&fread(data,1,(size_t)n,f)==(size_t)n);
    fclose(f);*length=(size_t)n;return data;
}
static void controlled_eye(const c1ad14Resource_t *resource){
    const float controller[6]={1,0,.6f,0,.8f,3.5f};
    c1ab14Accumulator_t expected[128];
    c1aw14Pose_t reference;
    c1DObjBonePlan_t plan;
    float world[16],actual[16];
    memcpy(expected,witness.accum,sizeof(expected));
    memset(expected,0,sizeof(*expected));
    memcpy(expected[0].q,controller+1,sizeof(expected[0].q));
    expected[0].t[2]=3.5f;expected[0].weight=1;
    CHECK(C1AD14_Build(resource,expected,witness.bones,&reference));
    CHECK(C1DObjBonesReset(&cache,resource,witness.generation+1));
    CHECK(C1DObjPlanBone(&cache,witness.bone,&plan) && plan.lane[0]);
    gather(&plan,witness.accum);
    CHECK(C1APP14_Root(resource,controller,compact+plan.lane[0]-1));
    CHECK(C1DObjBuildBones(&cache,&plan,compact));
    CHECK(!memcmp(cache.pose.matrix[witness.bone],reference.matrix[witness.bone],64));
    CHECK(C1AW584_TagMatrix(&reference,witness.origin,witness.angles,witness.bone,world));
    CHECK(C1DObjWorldTag(&cache,witness.bone,witness.origin,witness.angles,actual));
    CHECK(!memcmp(world,actual,sizeof(actual)));
    CHECK(C1DObjPlanBone(&cache,witness.bone,&plan) && !plan.count);
    CHECK(C1APP14_Root(resource,controller,NULL));
}
static void real_checks(void){
    c1ad14Resource_t *resource=NULL;c1at14Input_t inputs[8]={0};
    unsigned n,i;float placed[16];FILE *f=fopen("witness.bin","rb");CHECK(f);
    CHECK(fread(&witness,sizeof(witness),1,f)==1);fclose(f);
    CHECK(witness.magic==0x31574154&&witness.models>0&&witness.models<=8);
    for(i=0;i<witness.models;i++){
        inputs[i].modelName=witness.model[i];inputs[i].partsName=witness.parts[i];inputs[i].tag=witness.attachment[i];
        inputs[i].model=read_asset(i,"model",&inputs[i].modelBytes);
        inputs[i].parts=read_asset(i,"parts",&inputs[i].partsBytes);
    }
    CHECK(C1AD14_Create(inputs,witness.models,&resource)&&resource->assembly->topology.boneCount==witness.bones);
    CHECK(C1DObjBonesReset(&cache,resource,witness.generation));
    n=compare_one(witness.bone,witness.accum,&witness.pose);
    CHECK(C1DObjWorldTag(&cache,witness.bone,witness.origin,witness.angles,placed));
    CHECK(!memcmp(placed,witness.world,sizeof(placed)));
    CHECK(compare_one(witness.bone,witness.accum,&witness.pose)==0);
    for(i=0;i<witness.bones;i++)compare_one(i,witness.accum,&witness.pose);
    printf("Training tick=%u owner=%u/%u %s index=%u: %u cold rows, 0 on repeat, %u/%u model rows and recorded world matrix bit-exact\n",
           witness.tick,witness.slot,witness.generation,witness.name,witness.bone,n,witness.bones,witness.bones);
    controlled_eye(resource);
    CHECK(C1DObjBonesReset(&cache,NULL,0));C1AD14_Free(resource);
    for(i=0;i<witness.models;i++){free((void*)inputs[i].model);free((void*)inputs[i].parts);}
}
int main(int argc,char **argv){
    synthetic_checks();game_owner_checks();
    if(argc==2&&!strcmp(argv[1],"--witness"))real_checks();
    return 0;
}
