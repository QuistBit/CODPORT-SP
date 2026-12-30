/* Focused byte-span contract of the actual production integer backends.
 * No GAME records, replacement kernels, feature-cache writes or FP arithmetic. */
#include <windows.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../src/qcommon/cod1_exact_bytes_r242.h"

#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL exact bytes line=%d: %s\n",__LINE__,#x);exit(1);}}while(0)
#define CAPACITY 13376
typedef int(*ExactFunction)(const void*,const void*,size_t);
#define MAX_RECORD 19300
static unsigned char a[MAX_RECORD+128],b[MAX_RECORD+128],beforeA[MAX_RECORD+128],beforeB[MAX_RECORD+128];
static uint64_t comparisons,calls[3],featureCases,guardCases,fpCases;
static uint32_t randomState=UINT32_C(0x5e17c0d1);
static int hasAvx;
static int Avx(const void *p,const void *q,size_t n){return R325_Avx2Equal((const unsigned char*)p,(const unsigned char*)q,n);}
static ExactFunction volatile functions[3]={R242ExactATRBytesEqual,R242ExactSSEBytesEqual,Avx};
static uint32_t Random(void){randomState^=randomState<<13;randomState^=randomState>>17;randomState^=randomState<<5;return randomState;}
static void Pattern(unsigned char *p,size_t n){size_t i;for(i=0;i<n;++i)p[i]=(unsigned char)Random();}
static void CheckAll(const void *p,const void *q,size_t n,int expected){unsigned k;int oracle=memcmp(p,q,n)==0;CHECK(oracle==expected);
    for(k=0;k<(hasAvx?3u:2u);++k){int x=functions[k](p,q,n),y=functions[k](q,p,n);calls[k]+=2;comparisons+=2;CHECK(x==oracle&&y==oracle);}}

/* FXSAVE/FXRSTOR preserve the caller's full state. Only documented control/
 * status fields are used as the oracle, never changing instruction pointers.
 * Flags are planted as raw bits while every exception is masked. */
static void SaveFP(void *p){
    __asm{
        mov eax,p
        fxsave [eax]
    }
}
static void RestoreFP(const void *p){
    __asm{
        mov eax,p
        fxrstor [eax]
    }
}
static void FPCase(ExactFunction function,unsigned backend,int cold,unsigned setting,int unequal){
    __declspec(align(16)) unsigned char saved[512],hostile[512];
    unsigned short cw,sw,afterCW,afterSW,newCW,newSW;uint32_t mx,afterMX,mask,newMX;int result;
    static const uint32_t payload[]={0,UINT32_C(0x80000000),UINT32_C(0x7f800001),UINT32_C(0xff800001),UINT32_C(0x7fc12345),UINT32_C(0x7f800000),1,UINT32_C(0x80000001)};
    size_t i;for(i=0;i<CAPACITY;i+=sizeof(payload))memcpy(a+i,payload,(CAPACITY-i)<sizeof(payload)?CAPACITY-i:sizeof(payload));memcpy(b,a,CAPACITY);
    if(unequal)b[CAPACITY-1]^=1;
    SaveFP(saved);memcpy(hostile,saved,sizeof(hostile));memcpy(&newCW,saved,2);memcpy(&newSW,saved+2,2);memcpy(&mask,saved+28,4);
    if(!mask)mask=UINT32_C(0xffbf);
    newCW=(unsigned short)((newCW&~0x0f00u)|0x003fu|(setting<<10)|((setting==0?0u:setting==1?2u:3u)<<8));
    newSW=(unsigned short)((newSW&~0x00ffu)|0x0024u); /* invalid clear, divzero/precision sticky */
    newMX=(UINT32_C(0x1f80)|(setting<<13)|UINT32_C(0x8044))&mask;
    memcpy(hostile,&newCW,2);memcpy(hostile+2,&newSW,2);memcpy(hostile+24,&newMX,4);
    RestoreFP(hostile);
    __asm fnstcw cw
    __asm fnstsw sw
    __asm stmxcsr mx
    result=function(a,b,CAPACITY);
    __asm fnstcw afterCW
    __asm fnstsw afterSW
    __asm stmxcsr afterMX
    RestoreFP(saved);
    CHECK(result==!unequal&&cw==afterCW&&sw==afterSW&&mx==afterMX);
    CHECK(cw==newCW&&sw==newSW&&mx==newMX);++fpCases;++calls[backend];++comparisons;
    if(cold)CHECK(fpCases==1&&comparisons==1);
}
static void Features(void){unsigned maximum,ecx,xcr,ebx;
    for(maximum=0;maximum<=8;++maximum)for(ecx=0;ecx<4;++ecx)for(xcr=0;xcr<8;++xcr)for(ebx=0;ebx<2;++ebx){
        unsigned bits=((ecx&1)?UINT32_C(0x08000000):0)|((ecx&2)?UINT32_C(0x10000000):0);
        int expected=maximum>=7&&ecx==3&&(xcr==6||xcr==7)&&ebx==1;
        CHECK(R325_Avx2Bits(maximum,bits,xcr,ebx?32:0)==expected);++featureCases;
        CHECK(R325_Avx2Bits(maximum,bits|UINT32_C(0x40000001),(uint64_t)xcr|UINT64_C(0x100),ebx?UINT32_C(0x80000021):UINT32_C(0x80000001))==expected);++featureCases;
    }
}
static void BytePairs(void){unsigned x,y;for(x=0;x<256;++x)for(y=0;y<256;++y){a[0]=(unsigned char)x;b[0]=(unsigned char)y;CheckAll(a,b,1,x==y);}}
static void RawPatterns(void){static const uint32_t values[]={0,UINT32_C(0x80000000),UINT32_C(0x7f800000),UINT32_C(0xff800000),UINT32_C(0x7fc00000),UINT32_C(0x7fc00001),UINT32_C(0x7f800001),UINT32_C(0xff800001),1,UINT32_C(0x80000001)};
    unsigned x,y;for(x=0;x<10;++x)for(y=0;y<10;++y){memcpy(a,values+x,4);memcpy(b,values+y,4);CheckAll(a,b,4,x==y);
        memset(a,0xa7,1025);memcpy(b,a,1025);memcpy(a+501,values+x,4);memcpy(b+501,values+y,4);CheckAll(a,b,1025,x==y);}}
static void Lengths(void){size_t n,i;unsigned bit;
    for(n=0;n<=1025;++n){size_t positions[5]={0,n/4,n/2,n? n-1:0,n>1?n-2:0};Pattern(a,n);memcpy(b,a,n);CheckAll(a,b,n,1);CheckAll(a,a,n,1);
        if(n)for(i=0;i<5;++i)for(bit=0;bit<8;++bit){b[positions[i]]^=(unsigned char)(1u<<bit);CheckAll(a,b,n,0);b[positions[i]]^=(unsigned char)(1u<<bit);}}
}
static void ActualSizes(const size_t *lengths,size_t count){unsigned bit;size_t k,i,n;
    for(k=0;k<count;++k){n=lengths[k];memset(a,0xa7,sizeof(a));memset(b,0xa7,sizeof(b));Pattern(a+37,n);memcpy(b+53,a+37,n);
        memcpy(beforeA,a,sizeof(a));memcpy(beforeB,b,sizeof(b));CheckAll(a+37,b+53,n,1);
        for(i=0;i<n;++i)for(bit=0;bit<8;++bit){b[53+i]^=(unsigned char)(1u<<bit);CheckAll(a+37,b+53,n,0);b[53+i]^=(unsigned char)(1u<<bit);}
        CHECK(!memcmp(a,beforeA,sizeof(a))&&!memcmp(b,beforeB,sizeof(b)));}
}
static const size_t boundaries[]={0,1,15,16,17,31,32,33,63,64,65,255,256,257,1023,1024,1025,3128,13376};
static void Alignment(const size_t *edges,size_t count){unsigned x,y;size_t k,n;for(k=0;k<count;++k){n=edges[k];
    for(x=0;x<32;++x)for(y=0;y<32;++y){memset(a,0xa7,sizeof(a));memset(b,0xa7,sizeof(b));Pattern(a+32+x,n);memcpy(b+32+y,a+32+x,n);
        memcpy(beforeA,a,sizeof(a));memcpy(beforeB,b,sizeof(b));CheckAll(a+32+x,b+32+y,n,1);
        if(n){b[32+y+n-1]^=0x80;CheckAll(a+32+x,b+32+y,n,0);b[32+y+n-1]^=0x80;}
        CHECK(!memcmp(a,beforeA,sizeof(a))&&!memcmp(b,beforeB,sizeof(b)));}}
}
static void RandomCases(void){unsigned trial;for(trial=0;trial<1024;++trial){size_t n=Random()%(CAPACITY+1u),x=Random()%32u,y=Random()%32u;Pattern(a+x,n);memcpy(b+y,a+x,n);CheckAll(a+x,b+y,n,1);
    if(n){size_t at=Random()%n;b[y+at]^=(unsigned char)(1u<<(Random()%8));CheckAll(a+x,b+y,n,0);}}
}
typedef struct {unsigned char *allocation,*data,*span;size_t bytes;} Guard;
static Guard AllocateGuard(size_t n,int atEnd){SYSTEM_INFO info;Guard g;size_t page;GetSystemInfo(&info);page=info.dwPageSize;g.bytes=((n?n:1)+page-1)/page*page;
    g.allocation=VirtualAlloc(NULL,g.bytes+2*page,MEM_RESERVE,PAGE_NOACCESS);CHECK(g.allocation);g.data=VirtualAlloc(g.allocation+page,g.bytes,MEM_COMMIT,PAGE_READWRITE);CHECK(g.data);
    g.span=atEnd?g.data+g.bytes-n:g.data;return g;}
static void Protect(Guard *g,DWORD protection){DWORD old;CHECK(VirtualProtect(g->data,g->bytes,protection,&old));}
static void Guards(const size_t *edges,size_t count){unsigned x,y;size_t k;for(k=0;k<count;++k)for(x=0;x<2;++x)for(y=0;y<2;++y){size_t n=edges[k];Guard p=AllocateGuard(n,x),q=AllocateGuard(n,y);
    Pattern(p.span,n);memcpy(q.span,p.span,n);Protect(&p,PAGE_READONLY);Protect(&q,PAGE_READONLY);CheckAll(p.span,q.span,n,1);++guardCases;
    if(n){Protect(&q,PAGE_READWRITE);q.span[n-1]^=1;Protect(&q,PAGE_READONLY);CheckAll(p.span,q.span,n,0);++guardCases;
        Protect(&q,PAGE_READWRITE);q.span[n-1]^=1;q.span[0]^=0x80;Protect(&q,PAGE_READONLY);CheckAll(p.span,q.span,n,0);++guardCases;}
    CHECK(VirtualFree(p.allocation,0,MEM_RELEASE)&&VirtualFree(q.allocation,0,MEM_RELEASE));}}
int main(int argc,char **argv){unsigned k,setting,unequal;(void)argv;if(argc!=1)return 2;
    static const size_t original[]={13376,3128},additional[]={14536,MAX_RECORD};
    /* Absolutely first dispatcher/backend or Has call of this fresh process. */
    FPCase(R242ExactATRBytesEqual,0,1,3,0);hasAvx=R325_HasAvx2();CHECK(C1EXACT242_VECTOR_PATH==1);
    for(k=0;k<(hasAvx?3u:2u);++k)for(setting=0;setting<4;++setting)for(unequal=0;unequal<2;++unequal)FPCase(functions[k],k,0,setting,unequal);
    /* Preserve the random stream, including the original page boundaries. */
    Features();BytePairs();RawPatterns();Lengths();
    ActualSizes(original,_countof(original));Alignment(boundaries,_countof(boundaries));
    RandomCases();Guards(boundaries,_countof(boundaries));
    ActualSizes(additional,_countof(additional));Alignment(additional,_countof(additional));
    Guards(additional,_countof(additional));
    printf("EXACT_BYTES_RESULT {\"schema\":1,\"passed\":true,\"comparisons\":%" PRIu64 ",\"dispatcher_calls\":%" PRIu64 ",\"sse_calls\":%" PRIu64 ",\"avx_calls\":%" PRIu64 ",\"feature_cases\":%" PRIu64 ",\"guard_cases\":%" PRIu64 ",\"fp_cases\":%" PRIu64 ",\"lengths_tested\":1026,\"actual_lengths\":[13376,3128,14536,19300],\"alignment_pairs\":1024,\"vector_path\":%d,\"has_avx2\":%s,\"cold_dispatch_first\":true,\"guard_pages\":true,\"fp_preserved\":true,\"seed\":1578614993}\n",
        comparisons,calls[0],calls[1],calls[2],featureCases,guardCases,fpCases,C1EXACT242_VECTOR_PATH,hasAvx?"true":"false");
    puts("PASS exact bytes");return 0;}
