#include <stdio.h>
#include "bg_cod1_actor_gait14.h"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"check %s on line %d row=%u\n",#x,__LINE__,row);exit(2);}}while(0)
static unsigned row,refusals,accepted,restored;
static const unsigned short control[4]={0x027f,0x047f,0x0b7f,0x0f7f};
static const uint32_t vectorControl[4]={0x1f80,0x3f80,0x5f80,0xffc0};
static int protectedCall(unsigned mode,const unsigned char *p,const C1AG14Input *in,C1AG14Result *result){
    unsigned short a,b,flags,flags2,initial,cw=control[mode];
    uint32_t u,v,initialMx,mx=vectorControl[mode];
    int ok;
    __asm fnstcw initial
    __asm stmxcsr initialMx
    __asm fldcw cw
    __asm ldmxcsr mx
    __asm fnstcw a
    __asm fnstsw flags
    __asm stmxcsr u
    ok=C1AG14Decide(p,in,result);
    __asm fnstcw b
    __asm fnstsw flags2
    __asm stmxcsr v
    __asm fldcw initial
    __asm ldmxcsr initialMx
    CHECK(a==b && u==v && flags==flags2);
    ++restored;
    return ok;
}
static void reject(unsigned id,const unsigned char *source,const C1AG14Input *in){
    unsigned char space[C1PF_BYTES+24],old[sizeof(space)];
    C1AG14Input input=*in,copy;
    C1AG14Result result,expected;
    C1AG14Input *a=&input;
    C1AG14Result *dest=&result;
    unsigned char *p=space;
    uint32_t bad=0x7fc00000u;
    memset(space,0xf2,sizeof(space));memcpy(space,source,C1PF_BYTES);
    memset(&result,0x59,sizeof(result));expected=result;
    switch(id){
    case 0:p=NULL;break;
    case 1:a=NULL;break;
    case 2:dest=NULL;break;
    case 3:dest=(C1AG14Result*)space;break;
    case 4:dest=(C1AG14Result*)(space+C1PF_BYTES-4);break;
    case 5:dest=(C1AG14Result*)&input;break;
    case 6:a=(C1AG14Input*)space;break;
    case 7:input.now=-1;break;
    case 8:input.inRange=2;break;
    case 9:input.inRange=-1;break;
    case 10:input.nonzero11d0=2;break;
    case 11:input.nonzero11d0=-1;break;
    case 12:input.classified=-1;break;
    case 13:input.classified=3;break;
    case 14:input.classified=1;break;
    case 15:input.stationaryComplete=1;break;
    case 16:input.stationaryComplete=-1;break;
    case 17:C1PFSetShort(space,0x380,0);break;
    case 18:C1PFSetShort(space,0x380,-1);break;
    case 19:C1PFSetShort(space,0x380,33);break;
    case 20:C1PFSetShort(space,0x382,6);break;
    case 21:C1PFSetShort(space,0x382,33);break;
    case 22:C1PFSetShort(space,0x386,-1);break;
    case 23:C1PFSetShort(space,0x386,7);break;
    case 24:C1PFSetWord(space,0x38c,bad);break;
    case 25:C1PFSetWord(space,0x390,0x7f800000u);break;
    case 26:C1PFSetWord(space,0x394,1);break;
    case 27:C1PFSetWord(space,0x3b0,bad);break;
    case 28:C1PFSetWord(space,0x000,bad);break;
    case 29:memcpy(&input.walkdist,&bad,4);break;
    case 30:bad=0xff800000u;memcpy(input.velocity,&bad,4);break;
    case 31:bad=1;memcpy(input.velocity+1,&bad,4);break;
    case 32:memcpy(input.origin,&bad,4);break;
    case 33:input.origin[1]=1000001.0f;break;
    case 34:input.origin[2]=-1000001.0f;break;
    case 35:input.walkdist=1000001.0f;break;
    default:CHECK(0);
    }
    memcpy(old,space,sizeof(old));copy=input;
    CHECK(!protectedCall(id%4,p,a,dest));
    CHECK(!memcmp(old,space,sizeof(old)) && !memcmp(&input,&copy,sizeof(copy)) &&
          !memcmp(&result,&expected,sizeof(result)));
    ++refusals;
}
int main(int argc,char **argv){
    unsigned char base[C1PF_BYTES],path[C1PF_BYTES],before[C1PF_BYTES];
    uint32_t v[17],reply[5];
    C1AG14Input in,copy;
    C1AG14Result out,first;
    FILE *src,*dst;
    unsigned n;
    CHECK(argc==3 && sizeof(void*)==4 && sizeof(out)==20 && sizeof(in)==44);
    src=fopen(argv[1],"rb");dst=fopen(argv[2],"wb");
    CHECK(src && dst && fread(base,1,sizeof(base),src)==sizeof(base));
    while((n=(unsigned)fread(v,1,sizeof(v),src))!=0){
        CHECK(n==sizeof(v) && v[16]==row);
        memcpy(path,base,sizeof(path));
        memcpy(in.origin,v,12);memcpy(path+0x38c,v+3,12);
        memcpy(&in.walkdist,v+6,4);memcpy(in.velocity,v+7,8);
        in.now=(int)v[9];C1PFSetWord(path,0x3d4,v[10]);in.classified=(int)v[11];
        in.nonzero11d0=(int)v[12];in.inRange=(int)v[13];in.stationaryComplete=(int)v[14];
        C1PFSetShort(path,0x38a,(int)v[15]);
        if(!row){
            CHECK(!memcmp(path,base,sizeof(path)));
            for(unsigned k=0;k<36;++k)reject(k,path,&in);
        }
        memcpy(before,path,sizeof(before));copy=in;
        for(unsigned mode=0;mode<4;++mode){
            memset(&out,0x77,sizeof(out));
            CHECK(protectedCall(mode,path,&in,&out));
            CHECK(!memcmp(&copy,&in,sizeof(in)) && !memcmp(path,before,sizeof(path)));
            if(!mode)first=out;
            else CHECK(!memcmp(&first,&out,sizeof(first)));
            ++accepted;
        }
        CHECK(out.action==C1AG14_STOP || out.action==C1AG14_RUN || out.action==C1AG14_WALK);
        reply[0]=(unsigned)out.farBranch;
        reply[1]=out.action==C1AG14_STOP?0x202dfac0u:out.action==C1AG14_RUN?0x202dfab0u:0x202dfad0u;
        reply[2]=out.category;reply[3]=out.cell0269;reply[4]=out.cell0120;
        CHECK(fwrite(reply,1,sizeof(reply),dst)==sizeof(reply));
        ++row;
    }
    CHECK(feof(src) && !ferror(src) && !fclose(src) && !fclose(dst));
    CHECK(row && accepted==4*row && restored==accepted+refusals && refusals==36);
    printf("PASS rows=%u accepted=%u refused=%u restored=%u\n",row,accepted,refusals,restored);
    return 0;
}
