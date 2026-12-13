#include "bg_cod1_stance.h"
static int seen454,step454,cmd454,change454,events454,checks454;
static float originalPosition454[3];
static void rejectTrace454(trace_t *hit,const vec3_t a,const vec3_t lo,const vec3_t hi,const vec3_t end,int skip,int mask){
    abort();
}
static int calls454,changed454;
void afterTimer454(pmove_t *m,int msec,int before,const playerState_t *old){
    playerState_t *s=&g_clients[0].ps;
    CHECK(m->ps==s && s->commandTime==m->cmd.serverTime);
    int remaining=20-(s->commandTime-cmd454);
    CHECK(remaining==before || (remaining<0 && !before));
    CHECK(s->pm_time==before && msec>0 && msec<=50);
    CHECK(s->groundEntityNum==ENTITYNUM_NONE && !m->numtouch);
    CHECK(!memcmp(originalPosition454,s->origin,12));
    CHECK(s->eventSequence==events454);
    ++calls454;
    if(memcmp(s,old,sizeof(*s))){
        ++changed454;
        if(!change454 && !backend){
            printf("post case=%d start=%d",scenario,cmd454);
            for(unsigned k=0;k<sizeof(*s);k+=4)
                if(memcmp((const byte *)old+k,(const byte *)s+k,4))printf(" %u",k);
            puts("");
        }
    }
    ++seen454;
    step454+=msec;
    if(change454==1)++cod1EntityGeneration[ref.slot];
    if(change454==2)++scriptModelThreads[ref.slot].tree.revision;
    if(change454==3)G_Cod1PlayerLifetimeActivity(g_entities);
    if(change454==4)CHECK(Pmove(m)==-3);
    if(change454==5)++cod1PlayerBinding[0];
    if(change454==6)++level.framenum;
    if(change454==7)++cod1PlayerLife->link.revision;
}
static void launch454(pmove_t *m,int fixed){
    gclient_t *c=g_clients;
    playerState_t *s=&c->ps;
    memset(m,0,sizeof(*m));
    m->ps=s;m->trace=rejectTrace454;
    s->stats[STAT_HEALTH]=scenario==2?0:100;s->stats[STAT_COD1_EDGES]=32;
    s->standViewHeight=36;s->crouchViewHeight=16;s->deadViewHeight=-16;
    VectorSet(s->mins,-15,-15,-24);VectorSet(s->maxs,15,15,48);
    s->pm_time=20;s->pm_flags=(s->pm_flags&PMF_DUCKED)|PMF_TIME_KNOCKBACK;
    s->pm_type=scenario==2?PM_DEAD:PM_NORMAL;
    cmd454=s->commandTime;
    m->cmd.serverTime=cmd454+50;
    m->cmd.wbuttons=WBUTTON_COD1_STANCE;
    m->pmove_fixed=fixed;m->pmove_msec=8;
    m->numtouch=3;seen454=step454=0;events454=s->eventSequence;
    memcpy(originalPosition454,s->origin,12);
    CHECK(G_Cod1PlayerLinkInput(g_entities));
    CHECK(s->cod1LinkMode==(scenario==2?5:1));
}
void issue454(int after){
    pmove_t m;
    playerState_t *s=&g_clients[0].ps;
    CHECK(!G_Cod1LinkReadStamp(&tailRef)&&!G_Cod1ScriptFrameEntered());
    if(!after){
        s->commandTime=16950;
        if(scenario==4){
            s->cod1EyeTarget=40;s->cod1EyeHeight=40;s->pm_flags=PMF_DUCKED;s->viewheight=16;
        }
        if(scenario==2){s->cod1EyeTarget=8;s->cod1EyeHeight=51;s->viewheight=-16;}
    }
    CHECK(s->commandTime==(after?17000:16950));
    float angles[3],history[3];
    memcpy(angles,s->cod1LinkAngles,12);
    memcpy(history,cod1PlayerLife->link.previous,12);
    launch454(&m,!after);
    CHECK(!Pmove(&m)&&seen454==(after?1:7)&&step454==50);
    CHECK(!s->pm_time && !(s->pm_flags&PMF_TIME_KNOCKBACK));
    CHECK(!memcmp(angles,s->cod1LinkAngles,12)&&!memcmp(history,cod1PlayerLife->link.previous,12));
    CHECK(s->commandTime==cmd454+50 && m.cmd.serverTime==s->commandTime);
    CHECK(!memcmp(originalPosition454,s->origin,12));
    printf("bound backend=%d case=%d after=%d steps=%d target=%d eye=%.9g accumulated=%.9g\n",
        backend,scenario,after,seen454,s->commandTime,s->cod1EyeHeight,s->cod1LinkAngles[1]);
    if(scenario==4)CHECK(s->cod1EyeHeight>=40 && s->cod1EyeHeight<=60);
    if(scenario==2)CHECK(fabs(s->cod1EyeHeight-(after?33:42))<.001);
    if(!after)return;
    seen454=0;
    CHECK(!Pmove(&m) && !seen454);
    m.cmd.serverTime--;CHECK(!Pmove(&m)&&!seen454);
    playerState_t prior=*s;
    playerState_t copy=*s;
    m.ps=&copy;
    CHECK(Pmove(&m)==-1 && !seen454);
    launch454(&m,1);
    uint64_t saved=cod1PlayerLife->receipt.completion;
    cod1PlayerLife->receipt.completion=0;
    CHECK(!G_Cod1PlayerLinkInput(g_entities) && Pmove(&m)==-1 && !seen454);
    s->cod1LinkMode=0;
    CHECK(!G_Cod1PlayerLinkInput(g_entities));
    cod1PlayerLife->receipt.completion=saved;
    CHECK(G_Cod1PlayerLinkInput(g_entities));
    ++cod1EntityGeneration[ref.slot];
    CHECK(Pmove(&m)==-1 && !seen454 && s->commandTime==cmd454);
    --cod1EntityGeneration[ref.slot];
    m.cmd.wbuttons|=WBUTTON_LEANLEFT;
    CHECK(Pmove(&m)==-1 && !seen454 && s->commandTime==cmd454);
    for(change454=1;change454<=7;change454++){
        *s=prior;
        launch454(&m,1);
        CHECK(Pmove(&m)==-3 && seen454==1 && step454==8 && s->commandTime==cmd454+8);
        if(change454==1)--cod1EntityGeneration[ref.slot];
        if(change454==2)--scriptModelThreads[ref.slot].tree.revision;
        if(change454==6)--level.framenum;
        ++checks454;
    }
    change454=0;*s=prior;
}
static void detached454(void){
    pmove_t m={0};
    m.ps=&g_clients[0].ps;m.trace=rejectTrace454;
    m.cmd.wbuttons=WBUTTON_COD1_STANCE;
    m.cmd.serverTime=m.ps->commandTime+50;seen454=0;
    CHECK(m.ps->cod1LinkMode==(scenario==2?5:1) && Pmove(&m)==-1 && !seen454);
}
