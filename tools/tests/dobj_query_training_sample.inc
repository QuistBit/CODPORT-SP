#include <windows.h>
#define REQUIRE(x) do{if(!(x)){fprintf(stderr,"FAILED line %d: %s\n",__LINE__,#x);return 0;}}while(0)
static unsigned projects;
static int projected(const c1ast14Bank_t *bank,const c1ast14Node_t *nodes,unsigned n,
        const unsigned char lane[128],unsigned count){
    c1ab14Accumulator_t reference[128],part[128],canary[128];unsigned i;
    memset(part,0xa5,sizeof(part));memcpy(canary,part,sizeof(part));
    REQUIRE(C1AST14_Sample(bank,nodes,n,reference,128));
    REQUIRE(C1AST14_SampleBones(bank,nodes,n,lane,count,part,count));
    for(i=0;i<bank->bones;i++)if(lane[i])REQUIRE(!memcmp(part+lane[i]-1,reference+i,sizeof(part[0])));
    REQUIRE(!memcmp(part+count,canary+count,(128-count)*sizeof(part[0])));
    projects++;return 1;
}
static int sparseChecks(c1ast14Bank_t *bank,c1asp14Decoded_t *d,const c1ad14Resource_t *r) {
    c1ab14Accumulator_t out[128],previous[128];
    c1ast14Node_t nodes[128];
    unsigned char lane[128]={0};
    unsigned i,j,k,count=0,state=0xfedc1234,eye=saved.bone;
    int p=(int)eye;
    LARGE_INTEGER a,b,hz;double sumFull=0,sumPart=0;unsigned repeats=400;
    unsigned short cw,custom;uint32_t mx,customMx;
    for(i=0;i<bank->bones;i++){lane[i]=1;REQUIRE(projected(bank,d->node,d->count,lane,1));lane[i]=0;}
    for(i=0;i<bank->bones;i++)lane[i]=(unsigned char)(bank->bones-i);
    REQUIRE(projected(bank,d->node,d->count,lane,bank->bones));
    for(j=0;j<32;j++){
        memset(lane,0,sizeof(lane));count=0;
        for(i=0;i<bank->bones;i++){state=1664525u*state+1013904223u;if(state&0x10000000u)lane[i]=(unsigned char)++count;}
        REQUIRE(count && projected(bank,d->node,d->count,lane,count));
    }
    memset(lane,0,sizeof(lane));count=0;
    while(p>=0){const c1dtBone_t *bone=&r->assembly->topology.bones[p];lane[p]=(unsigned char)++count;
        p=bone->duplicateBone>=0?bone->duplicateBone:bone->parentBone;}
    memcpy(nodes,d->node,d->count*sizeof(*nodes));
    for(j=0;j<5;j++){
        float phase[]={0,1,0.125f,0.49999997f,0.99999994f};
        for(i=0;i<d->count;i++)if(nodes[i].leaf>=0)nodes[i].phase=phase[j];
        REQUIRE(projected(bank,nodes,d->count,lane,count));
    }
    /* Preserve caller-visible x87 and MXCSR under mixed rounding settings. */
    __asm fnstcw cw
    __asm stmxcsr mx
    custom=(unsigned short)((cw&~0x0c00u)|0x0c00u);
    customMx=(mx&~0x6000u)|0x4000u;
    __asm fldcw custom
    __asm ldmxcsr customMx
    {unsigned short got;uint32_t gotMx;
     REQUIRE(projected(bank,d->node,d->count,lane,count));
     __asm fnstcw got
     __asm stmxcsr gotMx
     REQUIRE(got==custom && gotMx==customMx);}
    __asm fldcw cw
    __asm ldmxcsr mx
    memset(out,0xed,sizeof(out));memcpy(previous,out,sizeof(out));
    REQUIRE(!C1AST14_SampleBones(bank,d->node,d->count,lane,count,out,count-1) && !memcmp(out,previous,sizeof(out)));
    lane[127]=1;
    REQUIRE(!C1AST14_SampleBones(bank,d->node,d->count,lane,count,out,128) && !memcmp(out,previous,sizeof(out)));lane[127]=0;
    memcpy(nodes,d->node,d->count*sizeof(*nodes));nodes[1].parent=1;
    REQUIRE(!C1AST14_SampleBones(bank,nodes,d->count,lane,count,out,128) && !memcmp(out,previous,sizeof(out)));
    {
      c1ast14Node_t permuted[]={{0,-1,-1,1,0},{51,0,-1,.7f,0},{17,0,-1,.3f,0},
          {58,1,2,.2f,.25f},{22,2,0,.8f,.75f},{89,1,3,.4f,.50001f},{19,2,1,.2f,.333f},{55,1,4,.4f,1}};
      REQUIRE(projected(bank,permuted,8,lane,count));
      permuted[6].ordinal=58;
      REQUIRE(!C1AST14_SampleBones(bank,permuted,8,lane,count,out,128) && !memcmp(out,previous,sizeof(out)));
    }
    REQUIRE(!C1AST14_SampleBones(bank,d->node,d->count,lane,count,(c1ab14Accumulator_t*)bank,128));
    REQUIRE(!C1AST14_SampleBones(bank,d->node,d->count,lane,count,(c1ab14Accumulator_t*)lane,128));
    REQUIRE(!C1AST14_SampleBones(bank,d->node,d->count,lane,count,(c1ab14Accumulator_t*)d->node,128));
    REQUIRE(!C1AST14_SampleBones(bank,d->node,d->count,lane,count,(c1ab14Accumulator_t*)bank->clip[0],128));
    { const c1ab14Clip_t *clip=bank->clip[0];int exercised=0;
      for(i=0;i<clip->bones;i++)if(clip->bone[i].nq && !lane[bank->map[0][i]]){
        REQUIRE(!C1AST14_SampleBones(bank,d->node,d->count,lane,count,(c1ab14Accumulator_t*)clip->bone[i].q,128));
        exercised=1;break;
      }REQUIRE(exercised);}
    memcpy(nodes,d->node,d->count*sizeof(*nodes));for(i=1;i<d->count;i++)nodes[i].currentWeight=0;
    REQUIRE(projected(bank,nodes,d->count,lane,count));
    QueryPerformanceFrequency(&hz);
    for(j=0;j<8;j++)for(k=0;k<2;k++){
        int sparse=((j+k)&1)!=0;
        QueryPerformanceCounter(&a);
        if(sparse)for(i=0;i<repeats;i++)REQUIRE(C1AST14_SampleBones(bank,d->node,d->count,lane,count,out,128));
        else for(i=0;i<repeats;i++)REQUIRE(C1AST14_Sample(bank,d->node,d->count,out,128));
        QueryPerformanceCounter(&b);if(sparse)sumPart+=b.QuadPart-a.QuadPart;else sumFull+=b.QuadPart-a.QuadPart;
    }
    printf("sample_projections=%u requested_eye_dependency_lanes=%u benchmark_samples_per_kernel=%u packed=%u full_us=%.3f partial_us=%.3f\n",
         projects,count,8*repeats,bank->clip[0]->packedBytes!=0,sumFull*1e6/hz.QuadPart/(8*repeats),sumPart*1e6/hz.QuadPart/(8*repeats));
    return 1;
}
