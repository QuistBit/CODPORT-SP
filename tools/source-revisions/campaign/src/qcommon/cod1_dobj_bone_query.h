#ifndef COD1_DOBJ_BONE_QUERY_H
#define COD1_DOBJ_BONE_QUERY_H
#include "cod1_actor_dobj_pose14.h"

/* Borrow one ENGINE model without constructing an eight-model assembly.
 * The immutable topology owns the local positions. The resource pool keeps
 * the unnormalised bind quaternions under the same resource identity. */
typedef struct {
    const c1dtTopology_t *top;
    const float (*bindQ)[4];
    unsigned count;
} c1DObjSingle_t;

 /* GAME borrows the composed DObj resource for the lifetime of a pose.
 * Only rows whose bit is set are readable. Moving the actor changes the
 * world placement, not this model-space cache. Start from a zeroed cache. */
typedef struct {
    const c1ad14Resource_t *resource;
    const c1DObjSingle_t *single;
    uint64_t generation, revision;
    uint32_t ready[4];
    c1aw14Pose_t pose;
} c1DObjBones_t;

enum { C1DOBJ_PLAN_ALL = C1DT_MAX_BONES };

typedef struct {
    const c1DObjBones_t *owner;
    uint64_t generation, revision;
    unsigned target, count;
    unsigned char bone[128], lane[128];
} c1DObjBonePlan_t;

/* Topology and raw bind data were composed by C1AT14_Create/C1AD14_Create.
 * A reset also cancels outstanding plans when the same resource is reused. */
static int C1DObjBonesReset(c1DObjBones_t *cache,const c1ad14Resource_t *resource,uint64_t generation){
    if(!cache)return 0;
    cache->resource=NULL;
    cache->single=NULL;
    cache->generation=0;
    cache->pose.bones=0;
    memset(cache->ready,0,sizeof(cache->ready));
    if(cache->revision==UINT64_MAX)return 0;
    ++cache->revision;
    if(!resource)return generation==0;
    if(!generation || !resource->assembly || !resource->assembly->count ||
       resource->assembly->count>C1DT_MAX_MODELS ||
       resource->assembly->topology.modelCount!=resource->assembly->count ||
       !resource->assembly->topology.boneCount || resource->assembly->topology.boneCount>=128)return 0;
    cache->resource=resource;
    cache->generation=generation;
    cache->pose.bones=resource->assembly->topology.boneCount;
    return 1;
}

/* Borrow one immutable view per accepted model. A skipped attachment
 * has no row here. Every view is local to the same topology generation. */
static int C1DObjBonesResetViews(c1DObjBones_t *cache,const c1DObjSingle_t *views,
                                 unsigned count,uint64_t generation){
    const c1dtTopology_t *top;
    unsigned i,first=0;
    if(!C1DObjBonesReset(cache,NULL,0) || !views || !generation || !count ||
       count>C1DT_MAX_MODELS || !(top=views->top) || count!=top->modelCount ||
       !top->boneCount || top->boneCount>=C1DT_MAX_BONES)return 0;
    for(i=0;i<count;++i){
        const c1dtModel_t *model=top->models+i;
        const c1DObjSingle_t *v=views+i;
        if(!model->resource || model->firstBone!=first || !v->bindQ ||
           v->top!=top || !v->count || v->count!=model->boneCount ||
           v->count!=model->resource->skeleton.boneCount || v->count>top->boneCount-first)return 0;
        first+=v->count;
    }
    if(first!=top->boneCount)return 0;
    cache->single=views;
    cache->generation=generation;
    cache->pose.bones=top->boneCount;
    return 1;
}
static int C1DObjBonesResetSingle(c1DObjBones_t *cache,const c1DObjSingle_t *single,
                                    uint64_t generation){
    return C1DObjBonesResetViews(cache,single,1,generation);
}

static int C1DObjBoneReady(const c1DObjBones_t *cache,unsigned bone){
    return cache && (cache->resource || cache->single) && bone<cache->pose.bones &&
           (cache->ready[bone>>5] & (UINT32_C(1)<<(bone&31)))!=0;
}

static int C1DObjDependency(const c1dtTopology_t *top,unsigned ordinal){
    const c1dtBone_t *bone=top->bones+ordinal;
    return bone->duplicateBone>=0?bone->duplicateBone:bone->parentBone;
}

/* Trace the single dependency per model-space row. A duplicate copies the
 * referenced row, including when its physical attachment parent differs. */
static int C1DObjPlanBone(const c1DObjBones_t *cache,unsigned target,c1DObjBonePlan_t *out){
    c1DObjBonePlan_t plan={0};
    const c1dtTopology_t *top;
    int node;
    unsigned i;
    if(!cache||(!cache->resource&&!cache->single)||!out||target>=cache->pose.bones ||
       C1AB14_Overlap(cache,sizeof(*cache),out,sizeof(*out)))return 0;
    top=cache->resource?&cache->resource->assembly->topology:cache->single->top;
    plan.owner=cache;plan.generation=cache->generation;plan.revision=cache->revision;
    plan.target=target;
    for(node=(int)target;node>=0 && !C1DObjBoneReady(cache,(unsigned)node);){
        int dependency=C1DObjDependency(top,(unsigned)node);
        if(dependency< -1||dependency>=node)return 0;
        plan.bone[plan.count++]=(unsigned char)node;
        node=dependency;
    }
    for(i=0;i<plan.count/2;i++){
        unsigned j=plan.count-i-1;
        unsigned char tmp=plan.bone[i];plan.bone[i]=plan.bone[j];plan.bone[j]=tmp;
    }
    for(i=0;i<plan.count;i++)plan.lane[plan.bone[i]]=(unsigned char)(i+1);
    *out=plan;
    return 1;
}

/* Whole-object consumers need all physical rows, including model attachments.
 * A ready row remains owned by the existing cache and needs no channel work. */
static int C1DObjAllReady(const c1DObjBones_t *cache) {
    unsigned i, words = cache->pose.bones >> 5, tail = cache->pose.bones & 31;
    uint32_t mask = (UINT32_C(1) << tail) - 1;
    for (i = 0; i < words; ++i)
        if (cache->ready[i] != UINT32_MAX) return 0;
    return (cache->ready[words] & mask) == mask;
}

static int C1DObjPlanAll(const c1DObjBones_t *cache,c1DObjBonePlan_t *out) {
    c1DObjBonePlan_t plan = {0};
    unsigned bone;
    if (!cache || !cache->resource || !out || !cache->pose.bones ||
        cache->pose.bones >= C1DT_MAX_BONES ||
        C1AB14_Overlap(cache,sizeof(*cache),out,sizeof(*out))) return 0;
    plan.owner = cache;
    plan.generation = cache->generation;
    plan.revision = cache->revision;
    plan.target = C1DOBJ_PLAN_ALL;
    if (!C1DObjAllReady(cache)) {
        for (bone = 0; bone < cache->pose.bones; ++bone) {
            if (C1DObjBoneReady(cache,bone)) continue;
            plan.bone[plan.count++] = (unsigned char)bone;
            plan.lane[bone] = (unsigned char)plan.count;
        }
    }
    *out = plan;
    return 1;
}

static int C1DObjAllPlanValid(const c1DObjBones_t *cache,const c1DObjBonePlan_t *plan,
    const c1dtTopology_t *top) {
    unsigned bone, lane = 0;
    for (bone = 0; bone < cache->pose.bones; ++bone) {
        int dependency;
        if (C1DObjBoneReady(cache,bone)) {
            if (plan->lane[bone]) return 0;
            continue;
        }
        if (lane >= plan->count || plan->bone[lane] != bone || plan->lane[bone] != lane+1)
            return 0;
        dependency = C1DObjDependency(top,bone);
        if (dependency < -1 || dependency >= (int)bone) return 0;
        ++lane;
    }
    return lane == plan->count;
}

/* Same float stores and parent quaternion/axis functions as C1AD14_BuildInner.
 * The source DObj already owns the exact ordered topology. All inputs and
 * outputs use physical ordinals except the compact animation accumulator. */
static C1AB14_NOINLINE int C1DObjBuildBonesInner(c1DObjBones_t *cache,const c1DObjBonePlan_t *plan,
                                                 const c1ab14Accumulator_t *compact){
    const c1ad14Resource_t *resource=cache->resource;
    const c1dtTopology_t *top=resource?&resource->assembly->topology:cache->single->top;
    c1aw14Pose_t *pose=&cache->pose;
    uint32_t ready[4];
    unsigned i,k;
    if (plan->target == C1DOBJ_PLAN_ALL) {
        if (!C1DObjAllPlanValid(cache,plan,top)) return 0;
    } else {
        int required=(int)plan->target;
        for(i=plan->count;i;i--){
            unsigned n=plan->bone[i-1];
            if(required!=(int)n || n>=pose->bones || plan->lane[n]!=i || C1DObjBoneReady(cache,n))return 0;
            required=C1DObjDependency(top,n);
            if(required< -1 || required>=(int)n)return 0;
        }
        if(required>=0&&!C1DObjBoneReady(cache,(unsigned)required))return 0;
    }
    if(!compact||cache->revision==UINT64_MAX||
       C1AB14_Overlap(cache,sizeof(*cache),compact,plan->count*sizeof(*compact)))return 0;
    memcpy(ready,cache->ready,sizeof(ready));
    for(i=0;i<plan->count;i++){
        unsigned n=plan->bone[i];
        const c1dtBone_t *b=top->bones+n;
        const c1mrSkeleton_t *source;
        const float (*bindQ)[4];
        const c1ab14Accumulator_t *a=compact+i;
        int parent=b->parentBone;
        float q[4],local[3];
        if(resource){
            const c1aw14Skeleton_t *s;
            if(b->modelIndex>=resource->assembly->count ||
               !(s=resource->raw[b->modelIndex]) || s->magic!=C1AW14_MAGIC)return 0;
            source=&s->source;
            bindQ=s->bindQ;
        }else{
            const c1DObjSingle_t *view;
            if(b->modelIndex>=top->modelCount || b->modelIndex>=C1DT_MAX_MODELS)return 0;
            view=cache->single+b->modelIndex;
            if(view->top!=top || b->localBone>=view->count || !view->bindQ ||
               top->models[b->modelIndex].firstBone+b->localBone!=n)return 0;
            source=&top->models[b->modelIndex].resource->skeleton;
            bindQ=view->bindQ;
        }
        if(b->localBone>=source->boneCount || parent< -1 || parent>=(int)n)return 0;
        for(k=0;k<4;k++)if(!(a->q[k]>=-1000000&&a->q[k]<=1000000))return 0;
        for(k=0;k<3;k++)if(!(a->t[k]>=-1000000&&a->t[k]<=1000000))return 0;
        if(!(a->weight>=0&&a->weight<=128))return 0;
        if(b->duplicateBone>=0){
            memcpy(pose->q[n],pose->q[b->duplicateBone],sizeof(pose->q[n]));
            memcpy(pose->matrix[n],pose->matrix[b->duplicateBone],sizeof(pose->matrix[n]));
        }else{
            for(k=0;k<4;k++)q[k]=a->weight!=0?a->q[k]:bindQ[b->localBone][k];
            for(k=0;k<3;k++){
                local[k]=a->weight!=0?a->t[k]:0;
                if(parent>=0)local[k]=(float)((double)source->local[b->localBone].p[k]+local[k]);
            }
            if(parent>=0)C1AW14_Product(pose->q[parent],q,pose->q[n]);
            else memcpy(pose->q[n],q,sizeof(q));
            C1AW14_Axis(pose->q[n],pose->matrix[n]);
            for(k=0;k<3;k++){
                float value=parent<0?local[k]:(float)((double)pose->matrix[parent][8+k]*local[2]+
                    (double)pose->matrix[parent][4+k]*local[1]+(double)pose->matrix[parent][k]*local[0]+
                    pose->matrix[parent][12+k]);
                if(!(value>=-1000000&&value<=1000000))return 0;
                pose->matrix[n][12+k]=value;
            }
        }
        ready[n>>5]|=UINT32_C(1)<<(n&31);
    }
    memcpy(cache->ready,ready,sizeof(ready));
    ++cache->revision;
    return 1;
}

static int C1DObjBuildBones(c1DObjBones_t *cache,const c1DObjBonePlan_t *plan,
                            const c1ab14Accumulator_t *compact){
    int ok;
    if(!cache||(!cache->resource&&!cache->single)||!plan||plan->owner!=cache||plan->generation!=cache->generation||
       plan->revision!=cache->revision||!cache->pose.bones||cache->pose.bones>=C1DT_MAX_BONES||
       (plan->target>=cache->pose.bones&&plan->target!=C1DOBJ_PLAN_ALL)||plan->count>cache->pose.bones||
       C1AB14_Overlap(cache,sizeof(*cache),plan,sizeof(*plan)))return 0;
    if(!plan->count)return plan->target==C1DOBJ_PLAN_ALL?
        C1DObjAllReady(cache):C1DObjBoneReady(cache,plan->target);
#if defined(_MSC_VER) && defined(_M_IX86)
    unsigned char saved[108];uint32_t mx,nearestMx=0x1f80u;const unsigned short cw=0x027f;
    __asm fnsave saved
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearestMx
    ok=C1DObjBuildBonesInner(cache,plan,compact);
    __asm ldmxcsr mx
    __asm frstor saved
#else
    ok=C1DObjBuildBonesInner(cache,plan,compact);
#endif
    return ok;
}

/* Four original 584 transforms for the requested matrix. Other bones can
 * be absent. Re-evaluate placement even on a model-space cache hit. */
static int C1DObjWorldTag(const c1DObjBones_t *cache,unsigned bone,const float origin[3],
                          const float angles[3],float out[16]){
    const float zero[3]={0,0,0};
    float matrix[16];
    unsigned k;
    if(!origin||!angles||!out||!C1DObjBoneReady(cache,bone)||
       C1AB14_Overlap(cache,sizeof(*cache),out,sizeof(matrix)))return 0;
    memcpy(matrix,cache->pose.matrix[bone],sizeof(matrix));
    if(!C1NSO_Transform(origin,angles,cache->pose.matrix[bone]+12,matrix+12))return 0;
    for(k=0;k<3;k++)if(!C1NSO_Transform(zero,angles,cache->pose.matrix[bone]+4*k,matrix+4*k))return 0;
    memcpy(out,matrix,sizeof(matrix));
    return 1;
}
#endif
