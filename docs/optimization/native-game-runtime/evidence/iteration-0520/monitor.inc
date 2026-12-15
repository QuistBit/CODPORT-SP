#include "samples.inc"
#include "bg_cod1_script_quake.h"
#include "gsc_host/g_cod1_campaign_config47.h"
extern int fault;
static const Sample*sample;
void setup_player(void);
cod1PlayerShock_t read_player_shock(void);
static int gscTestEntityMode=43,gscTestCompleted;
static unsigned cfgChecks,registrationTiming,registrationTraps,registrationCfg,registrationSlots,registrationMarker,registrationWrites,registering;
static unsigned timeChecks,snapshots,published,traps,shockReads,shockWrites,wrong,retired,repeats;
static unsigned numCalls,matched,good,rejected;
unsigned plannedWarn;
static int measure,activated,issue;
int observing;
static char stored[MAX_CONFIGSTRINGS][132];
static int (*lastCurrent)(void*);
static void *lastNonce;
static int GscConfigInteger47(unsigned key){
    if(measure)++cfgChecks;
    if(key==C1CP47_F_ENABLE)return 1;
    if(key==C1CP47_F_MODE)return 43;
    assert(key==C1CP47_K_SAVE);return 0;
}
static void GscTestError(char*error,size_t n,const char*message){
    if(n&&error)snprintf(error,n,"%s",message);
}
static int timing_check(const GscSession*s,GscSessionTiming*out){
 if(measure)timeChecks++;
 return gsc_session_timing(s,out);
}
static int full_check(const GscSession*s,GscSessionSnapshot*out){
 if(measure)snapshots++;
 return gsc_session_snapshot(s,out);
}
#define gsc_session_timing timing_check
#define gsc_session_snapshot full_check
#include "gsc_host/g_cod1_shellshock_host.inc"
#undef gsc_session_timing
#undef gsc_session_snapshot
static int gscTestResourceInitialization;
static void handle_cs(int,int,char*,int);
static void config_op(int op,int i,char*value,int size){
    if(i>CS_MODELS&&i<CS_MODELS+MAX_MODELS){handle_cs(op,i-CS_MODELS,value,size);return;}
    assert(i>=0&&i<MAX_CONFIGSTRINGS);
    if(measure)traps++;
    if(registering){
        if(op==G_SET_CONFIGSTRING)registrationWrites++;
        else if(i==CS_COD1_SCRIPT_SHELLSHOCK)registrationMarker++;
        else registrationSlots++;
    }
    if(op==G_SET_CONFIGSTRING){
        assert(strlen(value)<sizeof(stored[i]));strcpy(stored[i],value);
        if(activated&&i==CS_COD1_PLAYER_SHOCK){
            ++shockWrites;
            if(issue==7){injected=1;level.time+=50;}
            if(issue==10){injected=1;strcpy(stored[i],"foreign");}
        }
        return;
    }
    assert(size>0);
    if(activated&&i>CS_COD1_SCRIPT_SHELLSHOCK&&i<CS_COD1_SCRIPT_SHELLSHOCK+16){
        ++shockReads;
        if(issue==8){injected=1;G_Cod1PlayerLifetimeRetire(g_entities);}
    }
    if(activated&&issue==6&&i==CS_COD1_SCRIPT_SHELLSHOCK){injected=1;snprintf(value,size,"retired");return;}
    snprintf(value,size,"%s",stored[i]);
}
int record_effect(void*u,uint64_t id,int ms,const GscShellshockEvent*event,char*why,size_t cap){
    unsigned ct=traps,cfg=cfgChecks,time=timeChecks;
    registering=1;
    int ok=GscTestShellshockPublish(u,id,ms,event,why,cap);
    registering=0;
    registrationTiming+=timeChecks-time;registrationTraps+=traps-ct;registrationCfg+=cfgChecks-cfg;
    assert(ok);published++;
    return ok;
}
void begin_table(void){
    GscTestShellshockReset();
    char err[160]={0};
    measure=1;
    assert(GscTestShellshockBegin(err,sizeof err));
    gscTestShellshockInitialization=1;gscTestResourceInitialization=1;
}
