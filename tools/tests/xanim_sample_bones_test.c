#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../src/qcommon/cod1_actor_sparse_tree14.h"

#define CHECK(x) do { if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);} } while(0)
enum { LEAVES=3, BONES=7, TRACKS=5 };
typedef struct { uint16_t qi[3],ti[3];int16_t q[3][4];float t[3][3]; } Keys;
typedef struct { c1ab14Clip_t clip;Keys keys[TRACKS]; } Packed;
static Packed packed[LEAVES];
static c1ab14Clip_t unpacked[LEAVES];
static Keys separate[LEAVES][TRACKS];
static c1ast14Node_t nodes[]={
    {0,-1,-1,1,0},{73,0,-1,.6f,0},{22,0,-1,.4f,0},{81,1,2,.35f,0},
    {29,2,1,.63f,0},{91,1,0,.65f,0},{27,2,2,.37f,0}
};
static unsigned projections;

static void create_bank(c1ast14Bank_t *bank,int usePacked){
    unsigned i,j,k,t;
    bank->bones=BONES;bank->count=LEAVES;
    for(i=0;i<LEAVES;i++){
        c1ab14Clip_t *clip=usePacked?&packed[i].clip:&unpacked[i];
        clip->magic=C1AB14_MAGIC;clip->bones=TRACKS;clip->intervals=10;
        clip->packedBytes=usePacked?sizeof(packed[i]):0;
        bank->clip[i]=clip;
        for(j=0;j<TRACKS;j++){
            c1ab14Bone_t *track=clip->bone+j;
            Keys *keys=usePacked?&packed[i].keys[j]:&separate[i][j];
            bank->map[i][j]=(unsigned char)((2*j+i)%BONES);
            keys->qi[0]=keys->ti[0]=0;keys->qi[1]=4;keys->ti[1]=6;keys->qi[2]=keys->ti[2]=10;
            track->nq=3;track->nt=3;track->simple=j&1u;
            track->qi=keys->qi;track->ti=keys->ti;track->q=keys->q;track->t=keys->t;
            for(t=0;t<3;t++){
                for(k=0;k<4;k++)keys->q[t][k]=(int16_t)((k==3?29200:300)+(int)(711*i+103*j+89*k+67*t));
                for(k=0;k<3;k++)keys->t[t][k]=(float)((int)(29*i+7*j+13*t)-9*(int)k)*.03125f;
            }
        }
    }
}

static void check_projection(const c1ast14Bank_t *bank,const unsigned char lane[128],unsigned count){
    c1ab14Accumulator_t full[128],out[128],canary[128];unsigned i;
    memset(canary,0xb9,sizeof(canary));memcpy(out,canary,sizeof(out));
    CHECK(C1AST14_Sample(bank,nodes,7,full,128));
    CHECK(C1AST14_SampleBones(bank,nodes,7,lane,count,out,count));
    for(i=0;i<BONES;i++)if(lane[i])CHECK(!memcmp(&out[lane[i]-1],full+i,sizeof(*out)));
    CHECK(!memcmp(out+count,canary+count,sizeof(out)-count*sizeof(*out)));
    projections++;
}

static void check_full_tree(c1ast14Bank_t *bank,int usePacked){
    c1ast14Node_t tree[34];
    c1ab14Accumulator_t out[BONES],ref[BONES],canary[BONES];
    unsigned char lane[128]={0};
    unsigned i,count=bank->count;
    c1ab14Clip_t *clip=usePacked?&packed[0].clip:&unpacked[0];
    uint32_t infinity=0x7f800000u;
    float saved=clip->bone[0].t[0][0];
    for(i=0;i<BONES;i++)lane[i]=(unsigned char)(i+1);
    /* Full trees accept a forward parent. Compact inputs are parent-first.
     * Moving a branch in storage cannot change the descending blend order. */
    CHECK(C1AST14_SampleBones(bank,nodes,7,lane,BONES,ref,BONES));
    memcpy(tree,nodes,sizeof(nodes));
    tree[1]=nodes[6];tree[6]=nodes[1];
    tree[3].parent=tree[5].parent=6;
    CHECK(C1AST14_Sample(bank,tree,7,out,BONES));
    CHECK(!memcmp(out,ref,sizeof(out)));
    CHECK(!C1AST14_SampleBones(bank,tree,7,lane,BONES,out,BONES));
    /* A chain forwards the inherited weight. At depth 32 the pre-clip
     * initialization call has no leaves and must return cleared channels. */
    tree[0]=(c1ast14Node_t){0,-1,-1,1,0};
    for(i=1;i<34;i++)tree[i]=(c1ast14Node_t){i,(int)i-1,-1,.3f,0};
    bank->count=0;memset(out,0xa7,sizeof(out));memset(ref,0,sizeof(ref));
    CHECK(C1AST14_Node(bank,tree,33,0,1,out,1,1,0));
    CHECK(!memcmp(out,ref,sizeof(ref)));
    CHECK(!C1AST14_Node(bank,tree,34,0,1,out,1,1,0));
    bank->count=count;
    tree[32].leaf=0;
    CHECK(C1AST14_Sample(bank,tree,33,out,BONES));
    tree[1].leaf=0;
    CHECK(C1AST14_Sample(bank,tree,2,ref,BONES));
    CHECK(!memcmp(out,ref,sizeof(out)));
    tree[1].leaf=tree[32].leaf=-1;tree[33].leaf=0;
    memset(out,0x21,sizeof(out));memcpy(canary,out,sizeof(out));
    CHECK(!C1AST14_Sample(bank,tree,34,out,BONES));
    /* A second active leaf must reject a nonfinite input left by the
     * first one. No result or unused track may be overwritten on refusal. */
    tree[1]=(c1ast14Node_t){3,0,0,.4f,0};
    tree[2]=(c1ast14Node_t){1,0,0,.6f,0};
    memcpy(&clip->bone[0].t[0][0],&infinity,4);
    CHECK(!C1AST14_Sample(bank,tree,3,out,BONES));
    clip->bone[0].t[0][0]=saved;
    CHECK(!memcmp(out,canary,sizeof(out)));
    CHECK(!C1AST14_Sample(bank,tree,3,(c1ab14Accumulator_t*)bank->clip[2]->bone[1].ti,BONES));
    CHECK(C1AST14_Sample(bank,tree,3,out,BONES));
}

static void exercise(c1ast14Bank_t *bank,int usePacked){
    static const float phases[]={0,.125f,.49999997f,.99999994f,1};
    c1ab14Accumulator_t out[8],before[8];unsigned i,j;
    unsigned char lane[128]={0};
    c1ab14Clip_t *clip;
    create_bank(bank,usePacked);
    check_full_tree(bank,usePacked);
    for(i=0;i<5;i++){
        for(j=0;j<7;j++)if(nodes[j].leaf>=0)nodes[j].phase=phases[(i+j)%5];
        for(j=0;j<BONES;j++){lane[j]=1;check_projection(bank,lane,1);lane[j]=0;}
        lane[0]=2;lane[3]=3;lane[6]=1;check_projection(bank,lane,3);memset(lane,0,sizeof(lane));
    }
    lane[0]=2;lane[1]=1;
    nodes[1].currentWeight=nodes[2].currentWeight=0;check_projection(bank,lane,2);
    nodes[1].currentWeight=.6f;nodes[2].currentWeight=.4f;
#if defined(_MSC_VER) && defined(_M_IX86)
    { unsigned short cw,changed,got;uint32_t mx,changedMx,gotMx;
      __asm fnstcw cw
      __asm stmxcsr mx
      changed=(unsigned short)((cw&~0xc00u)|0xc00u);changedMx=(mx&~0x6000u)|0x4000u;
      __asm fldcw changed
      __asm ldmxcsr changedMx
      check_projection(bank,lane,2);
      __asm fnstcw got
      __asm stmxcsr gotMx
      CHECK(got==changed&&gotMx==changedMx);
      __asm fldcw cw
      __asm ldmxcsr mx
    }
#endif
    memset(out,0x53,sizeof(out));memcpy(before,out,sizeof(out));
    CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,out,1));
    lane[2]=2;CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,out,8));lane[2]=0;
    nodes[6].ordinal=81;CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,out,8));nodes[6].ordinal=27;
    nodes[6].parent=6;CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,out,8));nodes[6].parent=2;
    clip=usePacked?&packed[0].clip:&unpacked[0];
    clip->bone[0].qi[1]=0;CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,out,8));clip->bone[0].qi[1]=4;
    CHECK(!memcmp(out,before,sizeof(out)));
    CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,(c1ab14Accumulator_t*)bank,8));
    CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,(c1ab14Accumulator_t*)nodes,8));
    CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,(c1ab14Accumulator_t*)lane,8));
    CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,(c1ab14Accumulator_t*)clip,8));
    /* Output overlaps an omitted track. Protection applies to both layouts. */
    CHECK(lane[bank->map[0][1]]==0);
    CHECK(!C1AST14_SampleBones(bank,nodes,7,lane,2,(c1ab14Accumulator_t*)clip->bone[1].q,8));
}
int main(void){
    c1ast14Bank_t bank={0};
    exercise(&bank,0);exercise(&bank,1);
    printf("%u packed/unpacked projections, phase endpoints, unsorted siblings, zero weights, refusals, canaries and aliases passed\n",projections);
    return 0;
}
