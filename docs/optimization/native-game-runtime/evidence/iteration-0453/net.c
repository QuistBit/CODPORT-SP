#include <assert.h>
#include <stddef.h>
#include "q_shared.h"
#include "qcommon.h"
#include "codec.inc"
cvar_t *cl_shownet;
short LittleShort(short n){return n;}
int LittleLong(int n){return n;}
void QDECL Com_Printf(const char *fmt,...){(void)fmt;}
void QDECL Com_Error(int n,const char *fmt,...){abort();}
#ifndef Com_Memset
void Com_Memset(void *out,const int value,const size_t count){memset(out,value,count);}
void Com_Memcpy(void *out,const void *src,const size_t count){memcpy(out,src,count);}
#endif
int transfer(entityState_t *prior,entityState_t *value,entityState_t *decoded){
    msg_t m;
    byte data[32768]={0};
    assert(PROTOCOL_VERSION==60 && COD1_STATE_ABI==85);
    MSG_Init(&m,data,sizeof(data));
    MSG_WriteDeltaEntity(&m,prior,value,qtrue);
    int bits=m.bit;
    assert(!m.overflowed && bits>0);
    MSG_BeginReading(&m);
    int slot=MSG_ReadBits(&m,GENTITYNUM_BITS);
    assert(slot==(value?value:prior)->number);
    memset(decoded,0x33,sizeof(*decoded));
    MSG_ReadDeltaEntity(&m,prior,decoded,slot);
    assert(m.bit==bits && m.readcount<=m.cursize);
    if(value)assert(!memcmp(value,decoded,sizeof(*value)));
    else assert(decoded->number==ENTITYNUM_NONE);
    return bits;
}
