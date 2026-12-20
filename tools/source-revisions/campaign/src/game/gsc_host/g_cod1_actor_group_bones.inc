/* The unmounted, dismount and mounted generic samplers all produce the
 * same composed C1AD14 model space. The mounted BODY-only CGTA14 path
 * assembles attachment binds differently and retains its own control. */
#include "../../qcommon/cod1_actor_unmounted_tree14.h"

enum {C1BONE_UNMOUNTED=3,C1BONE_DISMOUNT=4,C1BONE_MOUNTED_GENERIC=5};
typedef struct {
    c1ast14Bank_t bank;
    uint64_t lookRevision,turretReceipt,turretEpoch;
} C1GroupTagBinding;
typedef struct {
    float weights[98],phases[2][21];
    cod1ActorLease_t lease;
    GscEntityRef gun;
    uint64_t gunTree,turretReceipt,turretEpoch,revision;
} C1GroupTagInputs;
static C1GroupTagInputs cod1GroupTagInputs[COD1_ACTOR_CAPACITY];

static int ActorGroupTagPrivate(const void *p,size_t size){
    return ActorOverlap(p,size,cod1GroupTagInputs,sizeof(cod1GroupTagInputs));
}
static void ActorGroupBonesForget(unsigned first,unsigned last){
    unsigned i;
    for(i=0;i<COD1_ACTOR_CAPACITY;i++)if(cod1ActorServerBones[i].key.provider>=first &&
        cod1ActorServerBones[i].key.provider<=last)ActorFaceBonesRetire(i);
}

static const c1ast14Bank_t *ActorGroupTagBank(C1GroupTagBinding **slot,const c1ad14Resource_t *full,
                                            unsigned provider,const c1al14Bank_t *look){
    C1GroupTagBinding *binding=*slot;
    int mg=provider!=C1BONE_UNMOUNTED;
    uint64_t receipt=mg?cod1TurretAnimationReceipt:0,epoch=mg?cod1TurretBankEpoch:0;
    if(!binding || binding->lookRevision!=cod1GenericLookRevision ||
       binding->turretReceipt!=receipt || binding->turretEpoch!=epoch){
        c1ast14Bank_t bank;
        if(mg){
            const c1ab14Clip_t *clips[2][21];unsigned g,i;
            for(g=0;g<2;g++)for(i=0;i<21;i++)clips[g][i]=cod1TurretBodies[g][20-i];
            if(!C1ALT14_Bank(full,clips,look,&bank))return NULL;
        }else if(!C1AUT14_Bank(full,&cod1GenericUnmountedBank,&bank))return NULL;
        if(!binding){binding=malloc(sizeof(*binding));if(!binding)return NULL;*slot=binding;}
        binding->bank=bank;binding->lookRevision=cod1GenericLookRevision;
        binding->turretReceipt=receipt;binding->turretEpoch=epoch;
    }
    return &binding->bank;
}

static c1DObjBones_t *ActorGroupPrepareBones(const cod1ActorLease_t *lease,uint64_t topology,
    const c1ad14Resource_t *full,C1GroupTagBinding **slot,unsigned provider,const c1al14Bank_t *look,
    const float weights[98],const float phases[2][21],const GscEntityRef *gun,uint64_t gunTree,
    unsigned bone,uint64_t physicalFrame){
    c1DObjBones_t *bones;
    C1GroupTagInputs *previous=cod1GroupTagInputs+lease->actorIndex;
    C1ActorBoneKey key={0};GscEntityRef noGun={0};
    C1GARecord *record=cod1GenericActors+lease->actorIndex;
    c1DObjBonePlan_t plan;
    const c1ast14Bank_t *bank;
    C1GroupTagBinding *binding;
    if(!look || !record->used || !record->notify)return NULL;
    if(!gun)gun=&noGun;
    bank=ActorGroupTagBank(slot,full,provider,look);
    if(!bank)return NULL;
    binding=*slot;
    key.epoch=lease->entity.epoch;key.entityGeneration=lease->entity.generation;
    key.topology=topology;key.treeOwner=record->notify->ownerIdentity;
    key.provider=provider;key.look=cod1GenericLookRevision;key.physicalFrame=physicalFrame;
    /* These providers use precisely these input weights and both clock
     * groups. A same-tick gun command can change the phase independently of
     * the generic actor's tree revision. World placement is applied later. */
    if(!previous->revision || memcmp(&previous->lease,lease,sizeof(*lease)) ||
       previous->turretEpoch!=binding->turretEpoch ||
       previous->turretReceipt!=binding->turretReceipt ||
       previous->gunTree!=gunTree || memcmp(&previous->gun,gun,sizeof(*gun)) ||
       memcmp(previous->weights,weights,sizeof(previous->weights)) ||
       memcmp(previous->phases,phases,sizeof(previous->phases))){
        if(previous->revision==UINT64_MAX)return NULL;
        ++previous->revision;
        memcpy(previous->weights,weights,sizeof(previous->weights));
        memcpy(previous->phases,phases,sizeof(previous->phases));
        previous->lease=*lease;previous->gun=*gun;previous->gunTree=gunTree;
        previous->turretReceipt=binding->turretReceipt;previous->turretEpoch=binding->turretEpoch;
    }
    key.pose=previous->revision;
    bones=ActorServerBonesFor(lease->actorIndex,full,&key);
    if(!bones || !(bone==C1DOBJ_PLAN_ALL?C1DObjPlanAll(bones,&plan):
                   C1DObjPlanBone(bones,bone,&plan)))return NULL;
    if(plan.count){
        c1ast14Node_t nodes[C1ALT14_NODES];
        c1ab14Accumulator_t compact[128];
        unsigned count;
        if(provider==C1BONE_UNMOUNTED){
            if(!C1AUT14_Nodes(weights,phases,nodes))return NULL;
            count=C1AUT14_NODES;
        }else{
            if(!C1ALT14_Nodes(weights,phases,nodes))return NULL;
            count=C1ALT14_NODES;
        }
        if(!C1AST14_SampleBones(bank,nodes,count,plan.lane,plan.count,compact,128)||
           !C1DObjBuildBones(bones,&plan,compact))return NULL;
    }
    return bones;
}

static int ActorGroupQueryBones(const cod1ActorLease_t *lease,uint64_t topology,
    const c1ad14Resource_t *full,C1GroupTagBinding **slot,unsigned provider,const c1al14Bank_t *look,
    const float weights[98],const float phases[2][21],const GscEntityRef *gun,uint64_t gunTree,
    unsigned bone,const float origin[3],const float angles[3],float out[16]){
    c1DObjBones_t *bones=ActorGroupPrepareBones(lease,topology,full,slot,provider,look,
        weights,phases,gun,gunTree,bone,0);
    return bones && C1DObjWorldTag(bones,bone,origin,angles,out);
}
