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

void passPS(playerState_t *ps,playerState_t *prior,playerState_t *dest){
    byte data[32768]={0};msg_t msg;int bits;
    MSG_Init(&msg,data,sizeof(data));
    MSG_WriteDeltaPlayerstate(&msg,prior,ps);
    bits=msg.bit;
    assert(!msg.overflowed);
    MSG_BeginReading(&msg);MSG_ReadDeltaPlayerstate(&msg,prior,dest);
    assert(msg.bit==bits && dest->eventSequence==ps->eventSequence);
    assert(!memcmp(dest->events,ps->events,sizeof(ps->events)));
    assert(!memcmp(dest->eventParms,ps->eventParms,sizeof(ps->eventParms)));
}
void passCmd(usercmd_t *cmd,usercmd_t *dest){
    static usercmd_t prior;
    if(cmd->serverTime<prior.serverTime)memset(&prior,0,sizeof(prior)); /* independent command streams */
    assert(sizeof(*cmd)==40 && offsetof(usercmd_t,cod1StanceTemporary)==26);
    assert(offsetof(usercmd_t,cod1AimValid)==28 && PROTOCOL_VERSION==59);
    for(int keyed=0;keyed<3;keyed++){
        int key=keyed==1?137:139;
        byte data[1024]={0};msg_t msg;int bits;
        MSG_Init(&msg,data,sizeof(data));
        memset(dest,0x55,sizeof(*dest));
        if(keyed)MSG_WriteDeltaUsercmdKey(&msg,key,&prior,cmd);
        else MSG_WriteDeltaUsercmd(&msg,&prior,cmd);
        bits=msg.bit;assert(!msg.overflowed);
        MSG_BeginReading(&msg);
        if(keyed)MSG_ReadDeltaUsercmdKey(&msg,key,&prior,dest);
        else MSG_ReadDeltaUsercmd(&msg,&prior,dest);
        if(msg.bit!=bits || memcmp(dest,cmd,27)){
            printf("time %d keyed %d before %d read %d bits %d/%d\n",cmd->serverTime,keyed,prior.serverTime,dest->serverTime,msg.bit,bits);
            for(int j=0;j<27;j++)if(((byte*)dest)[j]!=((byte*)cmd)[j])printf("byte %d got %d expected %d\n",j,((byte*)dest)[j],((byte*)cmd)[j]);
            assert(0);
        }
        if(memcmp((byte*)dest+28,(byte*)cmd+28,12)) {
            printf("time %d keyed %d tail %d %f %f expected %d %f %f\n",cmd->serverTime,keyed,dest->cod1AimValid,dest->cod1WeaponAngles[0],dest->cod1WeaponAngles[1],cmd->cod1AimValid,cmd->cod1WeaponAngles[0],cmd->cod1WeaponAngles[1]);
            assert(0);
        }
    }
    prior=*cmd;
}
