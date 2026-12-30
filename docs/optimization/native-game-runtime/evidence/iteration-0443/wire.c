#include <assert.h>
#include <stddef.h>
#include "q_shared.h"
#include "qcommon.h"
#include "msg.inc"
cvar_t *cl_shownet;
short LittleShort(short n){return n;}
int LittleLong(int n){return n;}
void QDECL Com_Printf(const char *fmt,...){(void)fmt;}
void QDECL Com_Error(int n,const char *fmt,...){abort();}
#ifndef Com_Memset
void Com_Memset(void *out,const int value,const size_t count){memset(out,value,count);}
void Com_Memcpy(void *out,const void *src,const size_t count){memcpy(out,src,count);}
#endif
extern int verify_record(const playerState_t *ps);
static int transfers,records;
static void check(playerState_t *prior,playerState_t *ps){
    byte data[32768]={0};
    playerState_t dest;
    msg_t msg;
    int bitCount;
    MSG_Init(&msg,data,sizeof(data));
    MSG_WriteDeltaPlayerstate(&msg,prior,ps);
    bitCount=msg.bit;
    assert(!msg.overflowed && bitCount>0);
    MSG_BeginReading(&msg);
    memset(&dest,0x43,sizeof(dest));
    MSG_ReadDeltaPlayerstate(&msg,prior,&dest);
    assert(msg.bit==bitCount && msg.readcount<=msg.cursize);
    assert(dest.cod1LinkMode==ps->cod1LinkMode && dest.pm_type==ps->pm_type);
    assert(!memcmp(dest.cod1LinkAngles,ps->cod1LinkAngles,sizeof(vec3_t)));
    assert(!memcmp(dest.origin,ps->origin,sizeof(vec3_t)));
    assert(dest.cod1EyeHeight==ps->cod1EyeHeight && dest.cod1EyeTarget==ps->cod1EyeTarget);
    records+=verify_record(&dest);
    transfers++;
}
int main(void){
    playerState_t ps,previous={0};
    int j=0,mode[6]={0},nonzero=0;
    FILE *f=fopen("joint/paired-plain/ps.bin","rb");
    assert(f && sizeof(ps)==1560);
    while(fread(&ps,1,sizeof(ps),f)==sizeof(ps)){
        assert(ps.cod1LinkMode>=0 && ps.cod1LinkMode<6);
        ++mode[ps.cod1LinkMode];
        nonzero+=ps.cod1LinkAngles[0]!=0 || ps.cod1LinkAngles[1]!=0 || ps.cod1LinkAngles[2]!=0;
        check(NULL,&ps);check(&previous,&ps);check(&ps,&ps);
        previous=ps;++j;
    }
    assert(feof(f) && j==42 && mode[1] && mode[2] && mode[5] && nonzero);
    fclose(f);
    for(j=0;j<6;j++){
        ps.cod1LinkMode=j;
        VectorSet(ps.cod1LinkAngles,180-j,-170.75f+j,4097.25f+j);
        check(NULL,&ps);check(&previous,&ps);previous=ps;
    }
    printf("frames=42 modes=%d/%d/%d/%d/%d/%d accumulated=%d exchanges=%d restores=%d\n",
        mode[0],mode[1],mode[2],mode[3],mode[4],mode[5],nonzero,transfers,records);
    return 0;
}
