#include <assert.h>
#include "client.h"
#include "cvars.inc"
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
#include "keys.inc"
void command(const char *name){
    for(int i=0;i<registered;i++)if(!strcmp(name,names[i])){
        actions[i]();return;
    }
    fprintf(stderr,"unregistered %s\n",name);abort();
}
static int sets,reads;
#undef VMA
#define VMA(i) ((char *)(args[i]))
int route(int *args){
    if(args[0]==CG_CVAR_SET){assert(!strcmp(VMA(1),"cl_stance"));sets++;}
    if(args[0]==CG_CVAR_VARIABLESTRINGBUFFER){assert(!strcmp(VMA(1),"cl_stanceTemp"));reads++;}
    switch(args[0]){
#include "route.inc"
    default:abort();
    }
}
int writes(void){return sets;}
int lookups(void){return reads;}
void startInput(void){
    registerInput();
    cl.snap.valid=qtrue;
    cl.snap.serverTime=1000;
    cl.snap.ps.persistant[PERS_SPAWN_COUNT]=1;
    CL_Cod1StanceReset();
}
int permanent(void){return Cvar_VariableIntegerValue("cl_stance");}
int temporary(void){return Cvar_VariableIntegerValue("cl_stanceTemp");}
int jumping(void){return kb[KB_UP].active;}
void makeInput(usercmd_t *out){
    memset(out,0,sizeof(*out));
    out->serverTime=cl.snap.serverTime+=50;
    if(kb[KB_UP].active)out->upmove=127;
    if(kb[KB_DOWN].active)out->upmove=-127;
    CL_Cod1StanceReset();
    CL_Cod1StanceMove(out);
}
void snapshotBan(int n){cl.snap.ps.stats[STAT_COD1_MODE]=n<<COD1_STANCE_PERMISSION_SHIFT;}
void checkKeys(void){
    key="31";command("+prone");key="32";command("+prone");command("-prone");
    assert(temporary() && CL_Cod1HeldStance()==2);
    key="31";command("-prone");assert(!temporary());
    key="";command("+movedown");command("+prone");CL_ClearKeys();assert(!temporary());
    command("goprone");cl.snap.ps.persistant[PERS_SPAWN_COUNT]++;
    CL_Cod1StanceReset();assert(!permanent());
    int current=cl.snap.serverTime;
    command("gocrouch");cl.snap.serverTime=0;
    CL_Cod1StanceReset();assert(!permanent());
    cl.snap.serverTime=current;
}
