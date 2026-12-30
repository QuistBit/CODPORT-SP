#include <assert.h>
#include "client.h"
clientActive_t cl;
#include "input.inc"
void send455(void *context,const float *a){
    assert(context==&cl);
    VectorCopy(a,cl.viewangles);
}
void *engine455(void){
    VectorSet(cl.viewangles,71,72,73);
    return &cl;
}
void command455(FILE *file){
    usercmd_t cmd={0};
    CL_FinishMove(&cmd);
    assert(fwrite(cl.viewangles,12,1,file)==1);
    assert(fwrite(cmd.angles,12,1,file)==1);
}
#include "ring.inc"
static int reads,numbers;
int trap_GetCurrentCmdNumber(void){numbers++;return CL_GetCurrentCmdNumber();}
qboolean trap_GetUserCmd(int n,usercmd_t *out){reads++;return CL_GetUserCmd(n,out);}
void ready455(int latest){cl.cmdNumber=latest*2;cl.cmds[1].serverTime=1001;cl.cmds[2].serverTime=1020;}
void ring455(void){
    usercmd_t cmd;
    int status[7],index=0;
    assert(numbers==37 && reads==102);
    printf("current=%d reads=%d\n",numbers,reads);
    cl.cmdNumber=0;status[index++]=CL_GetUserCmd(0,&cmd);
    cl.cmdNumber=2;
    for(int i=-1;i<=2;i++)status[index++]=CL_GetUserCmd(i,&cmd);
    cl.cmdNumber=65;status[index++]=CL_GetUserCmd(1,&cmd);status[index++]=CL_GetUserCmd(2,&cmd);
    printf("direct ring=");
    for(int i=0;i<7;i++)printf("%d",status[i]);
    puts("");
}
