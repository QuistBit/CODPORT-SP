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
    assert(dest.cod1PronePitchCentre==ps->cod1PronePitchCentre);
    assert(dest.cod1PronePitchValid==ps->cod1PronePitchValid);
    assert(dest.cod1ProneYaw==ps->cod1ProneYaw && dest.cod1ProneBodyPitch==ps->cod1ProneBodyPitch);
    records+=verify_record(&dest);
    transfers++;
}

void transfer(playerState_t *ps){
    static playerState_t prior;
    assert(sizeof(*ps)==1568 && PROTOCOL_VERSION==60 && COD1_STATE_ABI==85);
    check(NULL,ps);check(&prior,ps);check(ps,ps);
    prior=*ps;
}
void summary(void){printf("exchanges=%d restores=%d\n",transfers,records);}
