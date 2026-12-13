#include <assert.h>
#include "client.h"

clientActive_t cl;
static kbutton_t kb[NUM_BUTTONS];
unsigned frame_msec=16;
static const char *names[48];
static xcommand_t actions[48];
static int registered;
static char *key="";
char *Cmd_Argv(int i){return i==1?key:"";}
void Cmd_AddCommand(const char *n,xcommand_t f){
    assert(registered<48);
    names[registered]=n;actions[registered++]=f;
}
char *CopyString(const char *s){return _strdup(s);}
void Z_Free(void *p){free(p);}
int Q_stricmp(const char *a,const char *b){return _stricmp(a,b);}
void Q_strncpyz(char *d,const char *s,int n){assert(strlen(s)<(size_t)n);strcpy(d,s);}
void QDECL Com_DPrintf(const char *fmt,...){(void)fmt;}
#include "before.inc"
void command(const char *name){
    for(int i=0;i<registered;i++)if(!strcmp(name,names[i])){
        actions[i]();return;
    }
    fprintf(stderr,"unregistered %s\n",name);abort();
}

void QDECL Com_Printf(const char *fmt,...){(void)fmt;}
static void action(const char *name){
    usercmd_t cmd={0};
    command(name);
    if(kb[KB_UP].active)cmd.upmove=127;
    if(kb[KB_DOWN].active)cmd.upmove=-127;
    CL_Cod1StanceMove(&cmd);
    int target=cmd.wbuttons&WBUTTON_COD1_PRONE?2:cmd.upmove<0?1:0;
    printf("%s %d %d %d\n",name,cod1Stance,target,kb[KB_UP].active);
}
int main(void){
    registerInput();cl.snap.valid=qtrue;
    cl.snap.serverTime=1000;cl.snap.ps.persistant[PERS_SPAWN_COUNT]=1;
    CL_Cod1StanceReset();
    action("lowerstance");action("lowerstance");action("lowerstance");action("raisestance");
    action("+movedown");action("goprone");action("toggleprone");action("+prone");action("raisestance");
    action("-prone");action("-movedown");
    action("goprone");action("+moveup");action("-moveup");
    cl.snap.ps.stats[STAT_COD1_MODE]=5<<COD1_STANCE_PERMISSION_SHIFT;
    action("goprone");
    return 0;
}
