/* Actual old/new GAME provider bodies on the archived Foley composition.
 * Sample values are controlled inputs; the captured actor did not mount
 * an MG in Training. Compare all 104 bones on every new pose. */
#define main DObjBaselineMain
#include "dobj_bone_query_test.c"
#undef main
#include "../../src/qcommon/cod1_actor_look_tree14.h"
#include "../../src/qcommon/cod1_actor_unmounted_tree14.h"
#include "../../src/game/cod1_gsc/gsc_fixture.h"
typedef struct {GscEntityRef entity;unsigned actorIndex;} cod1ActorLease_t;
typedef struct {uint64_t ownerIdentity;} TestNotify;
typedef struct {int used;TestNotify *notify;} C1GARecord;
static C1GARecord cod1GenericActors[COD1_ACTOR_CAPACITY];
static TestNotify notify[COD1_ACTOR_CAPACITY];
static uint64_t cod1GenericLookRevision=1,cod1TurretAnimationReceipt=2,cod1TurretBankEpoch=3;
static c1aut14Bank_t cod1GenericUnmountedBank;
static c1ab14Clip_t *cod1TurretBodies[2][21];
#define ActorOverlap C1AB14_Overlap
#include "../../src/game/gsc_host/g_cod1_actor_dobj_bones.h"
#include "../../src/game/gsc_host/g_cod1_actor_group_bones.inc"

static C1GroupTagBinding *binding[3];
static cod1ActorLease_t lease[2];
static GscEntityRef gun;
static float sampledWeights[98],sampledPhases[2][21];
static c1ad14Resource_t *resource;

static void clip_names(void){
    unsigned i;
    for(i=0;i<42;i++)puts(c1aut14Names[i]);
    for(i=0;i<42;i++)puts(c1alt14Leaves[i].name);
}
static void resources(void){
    unsigned i;c1at14Input_t inputs[8]={0};
    FILE *f=fopen("witness.bin","rb");CHECK(f&&fread(&witness,sizeof(witness),1,f)==1);fclose(f);
    for(i=0;i<witness.models;i++){
        inputs[i].modelName=witness.model[i];inputs[i].partsName=witness.parts[i];inputs[i].tag=witness.attachment[i];
        inputs[i].model=read_asset(i,"model",&inputs[i].modelBytes);
        inputs[i].parts=read_asset(i,"parts",&inputs[i].partsBytes);
    }
    CHECK(C1AD14_Create(inputs,witness.models,&resource));
    for(i=0;i<witness.models;i++){free((void*)inputs[i].model);free((void*)inputs[i].parts);}
    for(i=0;i<84;i++){
        size_t len;void *data=read_asset(i,"clip",&len);
        if(i<42)CHECK(C1AUT14_Add(&cod1GenericUnmountedBank,i,data,len));
        else{
            const c1alt14Leaf_t *l=c1alt14Leaves+i-42;
            CHECK(l->mgGroup>=0&&C1AB14_Decode(data,len,&cod1TurretBodies[l->mgGroup][20-l->mgIndex]));
        }
        free(data);
    }
    for(i=0;i<2;i++){
        cod1GenericActors[i].used=1;cod1GenericActors[i].notify=notify+i;notify[i].ownerIdentity=i+1;
        lease[i].entity.epoch=3;lease[i].entity.slot=170+i;lease[i].entity.generation=99;lease[i].actorIndex=i;
    }
    gun.epoch=3;gun.slot=250;gun.generation=17;
}
static void inputs_for(unsigned provider){
    unsigned i,g;
    memset(sampledWeights,0,sizeof(sampledWeights));memset(sampledPhases,0,sizeof(sampledPhases));
    if(provider==C1BONE_UNMOUNTED){
        for(i=0;i<C1AUT14_NODES;i++){
            int leaf=c1aut14Definitions[i].leaf;
            sampledWeights[i]=leaf<0?1:leaf<2?.3f:leaf==4?.5f:0;
        }
        sampledPhases[0][0]=.43f;sampledPhases[0][1]=.12f;
    }else{
        for(i=0;i<C1ALT14_NODES;i++){
            int leaf=c1alt14Definitions[i].leaf;
            sampledWeights[i]=leaf<0?1:leaf<42&&leaf%21==8?.8f:leaf==44?.3f:0;
        }
        for(g=0;g<2;g++)for(i=0;i<21;i++)sampledPhases[g][i]=(float)(i+2*g)*.023f;
    }
}
static void control(unsigned provider,c1aw14Pose_t *pose){
    c1ast14Bank_t bank;c1ast14Node_t nodes[98];c1ab14Accumulator_t all[128];unsigned n,i,g;
    if(provider==C1BONE_UNMOUNTED){
        CHECK(C1AUT14_Bank(resource,&cod1GenericUnmountedBank,&bank));
        CHECK(C1AUT14_Nodes(sampledWeights,sampledPhases,nodes));n=C1AUT14_NODES;
    }else{
        const c1ab14Clip_t *clips[2][21];
        for(g=0;g<2;g++)for(i=0;i<21;i++)clips[g][i]=cod1TurretBodies[g][20-i];
        CHECK(C1ALT14_Bank(resource,clips,&cod1GenericUnmountedBank.look,&bank));
        CHECK(C1ALT14_Nodes(sampledWeights,sampledPhases,nodes));n=C1ALT14_NODES;
    }
    CHECK(C1AST14_Sample(&bank,nodes,n,all,128)&&C1AD14_Build(resource,all,bank.bones,pose));
}
static int query(unsigned owner,unsigned provider,unsigned n,const float pos[3],float out[16]){
    return ActorGroupQueryBones(lease+owner,4,resource,&binding[provider-C1BONE_UNMOUNTED],provider,
        &cod1GenericUnmountedBank.look,sampledWeights,sampledPhases,provider==C1BONE_MOUNTED_GENERIC?&gun:NULL,
        provider==C1BONE_MOUNTED_GENERIC?11:0,n,pos,angles,out);
}
static void compare_all(unsigned provider,c1aw14Pose_t *dense){
    unsigned i;float expected[16],result[16];control(provider,dense);
    for(i=0;i<dense->bones;i++){
        unsigned n=(witness.bone+i)%dense->bones;
        CHECK(query(0,provider,n,origin,result));
        CHECK(C1AW584_TagMatrix(dense,origin,angles,n,expected));
        CHECK(!memcmp(result,expected,64));
        CHECK(!memcmp(cod1ActorServerBones[0].bones.pose.q[n],dense->q[n],16));
        CHECK(!memcmp(cod1ActorServerBones[0].bones.pose.matrix[n],dense->matrix[n],64));
    }
}
int main(int argc,char **argv){
    c1aw14Pose_t dense,old; unsigned i,provider,g,poses=0,changed=0;float result[16],want[16],other[3]={52,16,-41};
    if(argc==2&&!strcmp(argv[1],"--names")){clip_names();return 0;}
    resources();
    for(provider=C1BONE_UNMOUNTED;provider<=C1BONE_MOUNTED_GENERIC;provider++){
        uint64_t serial;C1GroupTagBinding *shared;
        inputs_for(provider);compare_all(provider,&dense);++poses;
        serial=cod1ActorServerBones[0].serial;shared=binding[provider-C1BONE_UNMOUNTED];
        CHECK(query(0,provider,witness.bone,other,result)&&serial==cod1ActorServerBones[0].serial);
        CHECK(C1AW584_TagMatrix(&dense,other,angles,witness.bone,want)&&!memcmp(want,result,64));
        CHECK(query(1,provider,witness.bone,origin,result)&&shared==binding[provider-C1BONE_UNMOUNTED]);
        CHECK(!C1DObjBoneReady(&cod1ActorServerBones[1].bones,103));
        for(g=0;g<(provider==C1BONE_UNMOUNTED?1u:2u);g++){
            old=dense;
            if(provider==C1BONE_UNMOUNTED)sampledPhases[0][0]=.875f;
            else for(i=0;i<21;i++)sampledPhases[g][i]=.875f;
            compare_all(provider,&dense);++poses;
            CHECK(cod1ActorServerBones[0].serial>serial);serial=cod1ActorServerBones[0].serial;
            if(provider==C1BONE_MOUNTED_GENERIC&&g==1)
                for(i=0;i<dense.bones;i++)if(memcmp(old.matrix[i],dense.matrix[i],64))++changed;
        }
        if(provider==C1BONE_MOUNTED_GENERIC){
            gun.generation++;CHECK(query(0,provider,witness.bone,origin,result));
            CHECK(cod1ActorServerBones[0].serial>serial);serial=cod1ActorServerBones[0].serial;
        }
        lease[0].entity.generation++;CHECK(query(0,provider,witness.bone,origin,result));
        CHECK(cod1ActorServerBones[0].serial>serial);serial=cod1ActorServerBones[0].serial;
        ++cod1GenericLookRevision;CHECK(query(0,provider,witness.bone,origin,result));
        CHECK(cod1ActorServerBones[0].serial>serial);
        CHECK(ActorGroupTagPrivate(cod1GroupTagInputs,sizeof(cod1GroupTagInputs[0])));
        ActorGroupBonesForget(provider,provider);CHECK(!cod1ActorServerBones[0].bones.resource);
    }
    CHECK(changed!=0);
    printf("3 GAME providers, %u poses x %u physical bones, 84 stock clips: bit-exact model q/matrices and world tags; fire-only phase changed %u matrices with identical generic weights\n",poses,dense.bones,changed);
    for(i=0;i<3;i++)free(binding[i]);
    C1AUT14_Free(&cod1GenericUnmountedBank);
    for(g=0;g<2;g++)for(i=0;i<21;i++)C1AB14_Free(cod1TurretBodies[g][i]);
    C1AD14_Free(resource);
    return 0;
}
