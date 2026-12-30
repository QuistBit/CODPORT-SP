#ifndef COD1_ACTOR_SAMPLE_BONES14_H
#define COD1_ACTOR_SAMPLE_BONES14_H
/* Included after C1AST14_Merge. Leaf bindings are decoded, immutable clips
 * and their physical bone maps. The caller selects the physical dependency
 * closure and owns the output. No pointers escape this numerical operation. */
typedef struct {
    const c1ast14Bank_t *bank;
    const c1ast14Node_t *node;
    const unsigned char *lane;
    unsigned count;
    int allowAbsent;
    unsigned char child[C1AST14_NODES],sibling[C1AST14_NODES];
} c1ast14Requested_t;

static int C1AST14_RequestedTopology(c1ast14Requested_t *s,unsigned n){
    unsigned char depth[C1AST14_NODES]={0};
    unsigned i,j,highest=0;
    if(s->node[0].ordinal || s->node[0].parent!=-1 || s->node[0].leaf!=-1)return 0;
    for(i=0;i<n;i++){
        const c1ast14Node_t *node=s->node+i;
        unsigned parent;unsigned char *link;
        if(!(node->currentWeight>=0 && node->currentWeight<=1 && node->phase>=0 && node->phase<=1) ||
           node->leaf < -1 || node->leaf >= (int)s->bank->count)return 0;
        if(!i)continue;
        if(!node->ordinal || node->parent<0 || (unsigned)node->parent>=i)return 0;
        parent=(unsigned)node->parent;
        if(s->node[parent].leaf!=-1 || depth[parent]>=32)return 0;
        depth[i]=(unsigned char)(depth[parent]+1);
        if(node->ordinal>highest)highest=node->ordinal;
        else for(j=0;j<i;j++)if(s->node[j].ordinal==node->ordinal)return 0;
        if(!node->currentWeight)continue;
        link=s->child+parent;
        while(*link && s->node[*link].ordinal>node->ordinal)link=s->sibling+*link;
        s->sibling[i]=*link;*link=(unsigned char)i;
    }
    return 1;
}

static int C1AST14_RequestOutput(const c1ast14Bank_t *bank,const c1ab14Accumulator_t *out,size_t bytes){
    unsigned i,j;
    for(i=0;i<bank->count;i++){
        const c1ab14Clip_t *clip=bank->clip[i];
        if(!clip || clip->magic!=C1AB14_MAGIC || !clip->bones || clip->bones>=128)return 0;
        if(clip->packedBytes){
            /* Map-owned packed clips put every track allocation inside this range. */
            if(clip->packedBytes<sizeof(*clip) || C1AB14_Overlap(clip,clip->packedBytes,out,bytes))return 0;
        }else{
            if(C1AB14_Overlap(clip,sizeof(*clip),out,bytes))return 0;
            for(j=0;j<clip->bones;j++){
                const c1ab14Bone_t *b=clip->bone+j;
                if(C1AB14_Overlap(b->q,b->nq*sizeof(*b->q),out,bytes) ||
                   C1AB14_Overlap(b->qi,b->nq*sizeof(*b->qi),out,bytes) ||
                   C1AB14_Overlap(b->t,b->nt*sizeof(*b->t),out,bytes) ||
                   C1AB14_Overlap(b->ti,b->nt*sizeof(*b->ti),out,bytes))return 0;
            }
        }
    }
    return 1;
}

static int C1AST14_RequestedLeaf(const c1ast14Requested_t *s,unsigned leaf,float phase,float weight,
                                c1ab14Accumulator_t *dst,int clear){
    unsigned char seen[128]={0};
    const c1ab14Clip_t *clip=s->bank->clip[leaf];
    const uint32_t scaleBits=0x38000100u;float qscale,frameValue;
    unsigned i,frame;
    if(clear)memset(dst,0,s->count*sizeof(*dst));
    memcpy(&qscale,&scaleBits,sizeof(qscale));qscale=(float)((double)weight*qscale);
    frameValue=(float)((double)clip->intervals*phase);frame=(unsigned)((double)clip->intervals*phase);
    for(i=0;i<clip->bones;i++){
        unsigned physical=s->bank->map[leaf][i],lane;
        const c1ab14Bone_t *track;
        if(physical==127 && s->allowAbsent)continue;
        if(physical>=s->bank->bones || seen[physical])return 0;
        seen[physical]=1;lane=s->lane[physical];if(!lane)continue;
        track=clip->bone+i;
        if((track->nq && (!track->qi || !track->q)) || (track->nt && (!track->ti || !track->t)) ||
           !C1AR14_ValidTrack(track->qi,track->nq,clip->intervals) ||
           !C1AR14_ValidTrack(track->ti,track->nt,clip->intervals) ||
           !C1AB14_AccumulateTrack(track,clip->intervals,phase,frame,frameValue,weight,qscale,dst+lane-1))return 0;
    }
    return 1;
}

static int C1AST14_RequestedNode(const c1ast14Requested_t*,unsigned,float,c1ab14Accumulator_t*,int,int);
/* Only a real blend needs independent working channels. Single-child chains
 * forward their inherited weight and reuse the output without a scratch pose. */
static C1AB14_NOINLINE int C1AST14_RequestedBlend(const c1ast14Requested_t *s,unsigned first,
                                  float weight,c1ab14Accumulator_t *dst,int clear,int top){
    /* SampleBonesInner admits count <= bank->bones < 128. */
    c1ab14Accumulator_t local[127];
    unsigned child;
    for(child=first;child;child=s->sibling[child])
        if(!C1AST14_RequestedNode(s,child,s->node[child].currentWeight,local,child==first,0))return 0;
    return C1AST14_Merge(local,dst,s->count,weight,clear,top);
}

static int C1AST14_RequestedNode(const c1ast14Requested_t *s,unsigned index,float weight,
                                c1ab14Accumulator_t *dst,int clear,int top){
    const c1ast14Node_t *node;unsigned child;
    for(;;){
        node=s->node+index;
        if(node->leaf>=0)return C1AST14_RequestedLeaf(s,(unsigned)node->leaf,node->phase,weight,dst,clear);
        child=s->child[index];
        if(!child){if(clear)memset(dst,0,s->count*sizeof(*dst));return 1;}
        if(s->sibling[child])return C1AST14_RequestedBlend(s,child,weight,dst,clear,top);
        index=child;
    }
}

static C1AB14_NOINLINE int C1AST14_SampleBonesInner(const c1ast14Bank_t *bank,const c1ast14Node_t *nodes,
        unsigned n,const unsigned char lane[128],unsigned count,c1ab14Accumulator_t *compact,unsigned capacity,int allowAbsent){
    c1ab14Accumulator_t staged[128];
    c1ast14Requested_t s={0};unsigned char used[128]={0};
    size_t bytes;unsigned i,assigned=0;
    if(!bank || !nodes || !lane || !compact || !n || n>C1AST14_NODES || !bank->bones || bank->bones>=128 ||
       !bank->count || bank->count>C1AST14_LEAVES || !count || count>bank->bones || capacity<count)return 0;
    bytes=count*sizeof(*compact);
    if(C1AB14_Overlap(bank,sizeof(*bank),compact,bytes) || C1AB14_Overlap(nodes,n*sizeof(*nodes),compact,bytes) ||
       C1AB14_Overlap(lane,128,compact,bytes))return 0;
    for(i=0;i<128;i++)if(lane[i]){
        if(i>=bank->bones || lane[i]>count || used[lane[i]])return 0;
        used[lane[i]]=1;assigned++;
    }
    if(assigned!=count || !C1AST14_RequestOutput(bank,compact,bytes))return 0;
    s.allowAbsent=allowAbsent;s.bank=bank;s.node=nodes;s.lane=lane;s.count=count;
    if(!C1AST14_RequestedTopology(&s,n) || !C1AST14_RequestedNode(&s,0,1,staged,1,1))return 0;
    memcpy(compact,staged,bytes);return 1;
}

static int C1AST14_SampleBonesMode(const c1ast14Bank_t *bank,const c1ast14Node_t *nodes,unsigned n,
        const unsigned char lane[128],unsigned count,c1ab14Accumulator_t *compact,unsigned capacity,int allowAbsent){
    int ok;
#if defined(_MSC_VER) && defined(_M_IX86)
    unsigned char saved[108];uint32_t mx,nearestMx=0x1f80u;const unsigned short cw=0x027f;
    __asm fnsave saved
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearestMx
#endif
    ok=C1AST14_SampleBonesInner(bank,nodes,n,lane,count,compact,capacity,allowAbsent);
#if defined(_MSC_VER) && defined(_M_IX86)
    __asm ldmxcsr mx
    __asm frstor saved
#endif
    return ok;
}
static int C1AST14_SampleBones(const c1ast14Bank_t *bank,const c1ast14Node_t *nodes,unsigned n,
        const unsigned char lane[128],unsigned count,c1ab14Accumulator_t *compact,unsigned capacity){
    return C1AST14_SampleBonesMode(bank,nodes,n,lane,count,compact,capacity,0);
}
#endif
