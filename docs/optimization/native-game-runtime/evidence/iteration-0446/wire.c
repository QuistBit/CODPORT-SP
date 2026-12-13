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
    byte data[1024]={0};msg_t msg;int bits;
    MSG_Init(&msg,data,sizeof(data));
    MSG_WriteDeltaUsercmdKey(&msg,137,&prior,cmd);
    bits=msg.bit;assert(!msg.overflowed);
    MSG_BeginReading(&msg);MSG_ReadDeltaUsercmdKey(&msg,137,&prior,dest);
    assert(msg.bit==bits && dest->serverTime==cmd->serverTime);
    assert(dest->upmove==cmd->upmove && dest->wbuttons==cmd->wbuttons);
    prior=*cmd;
}
