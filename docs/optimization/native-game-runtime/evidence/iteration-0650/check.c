#include <stdio.h>
#include "bg_cod1_actor_gait14.h"
#include "bg_cod1_actor_filter14.h"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"check %s on line %d row=%u\n",#x,__LINE__,row);exit(2);}}while(0)
static unsigned row,refusals,accepted,restored;
static const unsigned short control[4]={0x027f,0x047f,0x0b7f,0x0f7f};
static const uint32_t vectorControl[4]={0x1f80,0x3f80,0x5f80,0xffc0};
static int protectedCall(unsigned mode,int resolve,const unsigned char *p,const C1AF14Frame *in,C1AF14Stage *result){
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
    ok=resolve?C1AF14Resolve(p,in,result):C1AF14Scan(p,in,result);
    __asm fnstcw b
    __asm fnstsw flags2
    __asm stmxcsr v
    __asm fldcw initial
    __asm ldmxcsr initialMx
    CHECK(a==b && u==v && flags==flags2);
    ++restored;
    return ok;
}

static void reject(unsigned id,const unsigned char *source,const C1AF14Frame *in){
    unsigned char space[C1PF_BYTES+48],old[sizeof(space)];
    C1AF14Frame input=*in,copy;
    C1AF14Stage result,expected;
    C1AF14Frame *a=&input;
    C1AF14Stage *dest=&result;
    unsigned char *p=space;
    uint32_t bad=0x7fc00000u;
    memset(space,0xf2,sizeof(space));memcpy(space,source,C1PF_BYTES);
    memset(&result,0x59,sizeof(result));expected=result;
    switch(id){
    case 0:p=NULL;break;
    case 1:a=NULL;break;
    case 2:dest=NULL;break;
    case 3:dest=(C1AF14Stage*)space;break;
    case 4:dest=(C1AF14Stage*)(space+C1PF_BYTES-4);break;
    case 5:dest=(C1AF14Stage*)&input;break;
    case 6:a=(C1AF14Frame*)space;break;
    case 7:input.now=-1;break;
    case 8:input.owner=36;break;
    case 9:input.owner=-1;break;
    case 10:input.nonzero11d0=2;break;
    case 11:input.nonzero11d0=-1;break;
    case 12:input.deadline=-1;break;
    case 13:input.timeout=-1;break;
    case 14:input.nonzero11d0=1;input.now=INT32_MAX-49;break;
    case 15:input.empty778=0;break;
    case 16:input.empty778=-1;break;
    case 17:input.members[35].kind=0;break;
    case 18:input.members[35].kind=3;break;
    case 19:input.members[input.owner].kind=C1AF14_OTHER;break;
    case 20:input.members[1].team=4;break;
    case 21:input.members[1].team=-1;break;
    case 22:input.members[1].slot=2046;break;
    case 23:input.members[1].slot=-1;break;
    case 24:input.members[2].slot=input.members[1].slot;break;
    case 25:input.members[2].slot=input.members[0].slot;break;
    case 26:for(int j=3;j<=32;j++){input.members[j]=input.members[1];input.members[j].slot=j;}break;
    case 27:memcpy(&input.interval,&bad,4);break;
    case 28:memcpy(input.members[1].trBase+2,&bad,4);break;
    case 29:memcpy(input.origin,&bad,4);break;
    case 30:bad=0xff800000u;memcpy(input.delta,&bad,4);break;
    case 31:input.interval=-1;break;
    case 32:input.category=2;break;
    case 33:C1PFSetShort(space,0x380,0);break;
    case 34:C1PFSetShort(space,0x384,-1);break;
    case 35:C1PFSetShort(space,0x384,1);break;
    case 36:C1PFSetShort(space,0x38a,-1);break;
    case 37:C1PFSetShort(space,0x38a,2048);break;
    case 38:C1PFSetWord(space,0x398,0);C1PFSetWord(space,0x39c,0);break;
    case 39:C1PFSetWord(space,0x3a4,bad);break;
    default:CHECK(0);
    }
    memcpy(old,space,sizeof(old));copy=input;
    for(int resolve=0;resolve<2;resolve++){
        CHECK(!protectedCall(id%4,resolve,p,a,dest));
        CHECK(!memcmp(old,space,sizeof(old)) && !memcmp(&input,&copy,sizeof(copy)) &&
              !memcmp(&result,&expected,sizeof(result)));
        ++refusals;
    }
}
int main(int argc,char **argv){
    unsigned char base[C1PF_BYTES],path[C1PF_BYTES],before[C1PF_BYTES];
    uint32_t v[230];
    C1AF14Frame in,copy;
    C1AF14Stage out,first,checked,blank;
    C1AG14Input controls;
    C1AG14Result gait,old;
    FILE *src,*dst;
    unsigned n,pending=0,passed=0,wait=0;
    CHECK(argc==3 && sizeof(void*)==4 && sizeof(out)==44 && sizeof(C1AF14Member)==24);
    src=fopen(argv[1],"rb");dst=fopen(argv[2],"wb");
    CHECK(src && dst && fread(base,1,sizeof(base),src)==sizeof(base));
    while((n=(unsigned)fread(v,1,sizeof(v),src))!=0){
        CHECK(n==sizeof(v));
        memcpy(path,base,sizeof(path));memset(&in,0,sizeof(in));
        in.now=24750;in.empty778=1;
        in.owner=(int)v[0];in.category=(int)v[1];in.nonzero11d0=(int)v[2];
        in.timeout=(int)v[3];in.deadline=(int)v[4];in.mask=v[5];
        memcpy(in.origin,v+6,12);memcpy(in.delta,v+9,8);memcpy(&in.interval,v+11,4);
        C1PFSetWord(path,0x3b0,v[12]);C1PFSetShort(path,0x38a,(int)v[13]);
        memcpy(in.members,v+14,sizeof(in.members));
        if(!row){
            CHECK(!memcmp(path,base,sizeof(path)));
            for(unsigned k=0;k<40;++k)reject(k,path,&in);
        }
        memcpy(before,path,sizeof(before));copy=in;
        memset(&blank,0x55,sizeof(blank));
        for(unsigned mode=0;mode<4;++mode){
            memset(&out,0x76,sizeof(out));checked=blank;
            CHECK(protectedCall(mode,0,path,&in,&out));
            CHECK(protectedCall(mode,1,path,&in,&checked)==(out.classified>=0));
            if(out.classified<0)CHECK(!memcmp(&checked,&blank,sizeof(checked)));
            else CHECK(!memcmp(&checked,&out,sizeof(checked)));
            CHECK(!memcmp(&copy,&in,sizeof(in)) && !memcmp(path,before,sizeof(path)));
            if(!mode)first=out;
            else CHECK(!memcmp(&first,&out,sizeof(first)));
            ++accepted;
        }
        CHECK(fwrite(&out,1,sizeof(out),dst)==sizeof(out));
        /* No neighbour update or 53330 is fabricated here. Class 1 and
         * unresolved contacts must leave the request untouched. */
        memset(&controls,0,sizeof(controls));memcpy(controls.origin,in.origin,12);
        controls.walkdist=128;controls.now=in.now;controls.nonzero11d0=in.nonzero11d0;
        controls.classified=out.classified;
        memset(&gait,0x77,sizeof(gait));old=gait;
        if(out.classified>=0 && out.store6fe)C1PFSetShort(path,0x38a,out.tail);
        if(out.classified==0){
            CHECK(C1AG14Decide(path,&controls,&gait));
            CHECK(gait.category==1 && gait.cell0120==2 && !gait.cell0269);
            if(!row)CHECK(gait.action==C1AG14_RUN);
            ++passed;
        }else{
            CHECK(!C1AG14Decide(path,&controls,&gait) && !memcmp(&old,&gait,sizeof(gait)));
            if(out.classified==1)++wait;
            else {CHECK(out.classified==-1 && out.nearIndex<36);++pending;}
        }
        ++row;
    }
    CHECK(feof(src) && !ferror(src) && !fclose(src) && !fclose(dst));
    CHECK(row==857 && accepted==4*row && restored==2*accepted+refusals && refusals==80);
    CHECK(passed==413 && pending==364 && wait==80);
    printf("PASS rows=%u accepted=%u refused=%u restored=%u class0=%u pending=%u class1=%u\n",
           row,accepted,refusals,restored,passed,pending,wait);
    return 0;
}
