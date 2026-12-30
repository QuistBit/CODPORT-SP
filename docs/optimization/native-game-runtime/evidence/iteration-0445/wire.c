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
void serverStep(playerState_t*,int,int,unsigned*);
void clientStep(playerState_t*,int,int,unsigned*);
static int transfers,steps,observed[3];
static void transfer(playerState_t *prior,playerState_t *ps,playerState_t *out){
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
    assert(!memcmp(ps->mins,dest.mins,12)&&!memcmp(ps->maxs,dest.maxs,12));
    assert(dest.viewheight==ps->viewheight && dest.crouchMaxZ==ps->crouchMaxZ);
    assert(dest.standViewHeight==ps->standViewHeight && dest.crouchViewHeight==ps->crouchViewHeight);
    assert(dest.deadViewHeight==ps->deadViewHeight && dest.cod1EyeStart==ps->cod1EyeStart && dest.cod1EyeDown==ps->cod1EyeDown);
    *out=dest;
    ++transfers;
}
static void run(int idx,const playerState_t *state,const playerState_t *snapshot){
    const int commands[][12]={{0,2,1,1,1,1,2,0,0,0,0,0},{1,1,0,0,0,0},{1,2,0,1,2,0,0}};
    const int count[]={12,6,7};
    unsigned server[10]={0},client[10]={0};
    playerState_t a=*state,b=*snapshot,prior;
    int j;
    for(j=0;j<count[idx];j++){
        prior=a;
        serverStep(&a,1050+50*j,commands[idx][j],server);
        clientStep(&b,1050+50*j,commands[idx][j],client);
        assert(!memcmp(server,client,sizeof(server)));
        assert(!memcmp(a.origin,state->origin,12) && !memcmp(b.origin,state->origin,12));
        if(!observed[idx]){
            printf("%d %d",idx,j);
            for(int k=0;k<10;k++)printf(" %u",server[k]);
            puts("");
        }
        transfer(&prior,&a,&b);
        ++steps;
    }
    observed[idx]++;
}
int main(void){
    playerState_t ps,previous={0},dest;
    int j=0,mode[6]={0};
    FILE *f=fopen("joint/paired-plain/input.bin","rb");
    assert(f && sizeof(ps)==1560);
    while(fread(&ps,1,sizeof(ps),f)==sizeof(ps)){
        assert(ps.cod1LinkMode==1 || ps.cod1LinkMode==2 || ps.cod1LinkMode==5);
        ++mode[ps.cod1LinkMode];
        assert(ps.crouchMaxZ==26 && ps.standViewHeight==36 && ps.crouchViewHeight==16 && ps.deadViewHeight==-16);
        assert(ps.cod1EyeTarget==60 && ps.viewheight==36 && ps.mins[0]==-15 && ps.maxs[2]==48);
        transfer(NULL,&ps,&dest);
        transfer(&previous,&ps,&dest);
        if(ps.cod1LinkMode==1 && ps.cod1EyeHeight==60){
            run(0,&ps,&dest);run(1,&ps,&dest);
        }
        if(ps.cod1LinkMode==5)run(2,&ps,&dest);
        previous=ps;++j;
    }
    assert(feof(f) && j==16 && mode[1]==12 && mode[2]==2 && mode[5]==2);
    fclose(f);
    printf("input=%d live=%d noclip=%d dead=%d series=%d/%d/%d paired=%d transfers=%d\n",j,mode[1],mode[2],mode[5],observed[0],observed[1],observed[2],steps,transfers);
    return 0;
}
