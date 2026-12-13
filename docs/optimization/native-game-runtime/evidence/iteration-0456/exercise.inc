#include "g_cod1_player_body_angles.inc"
vmCvar_t pmove_fixed,pmove_msec,bg_prone_yawcap,bg_prone_softyawedge,g_playerTrailTime;
vmCvar_t g_debugMove,g_inactivity,g_forcerespawn,g_gravity,g_speed,g_syncronousClients,g_dmflags;
qboolean saveGamePending;
static unsigned links456,areas456,commands456,checks454,calls456;
static int replay456;
static int stage456,errors456,steps456,late456,clock456,last456;
static usercmd_t raw456,old456;
static void register456(vmCvar_t *cv,const char *name,const char *value,int flags){
    CHECK(flags==(!strncmp(name,"pmove_",6)?8:512));
    cv->integer=atoi(value);
}
#define trap_Cvar_Register register456
#include "register.inc"
#undef trap_Cvar_Register
static void fetch456(int n,usercmd_t *out){
    CHECK(!n && out==&g_clients[0].pers.cmd);
    CHECK(!memcmp(&g_clients[0].pers.oldcmd,&old456,sizeof(old456)));
    *out=raw456;
}
static void link456(gentity_t *e){
    CHECK(e==g_entities && stage456==2);
    CHECK(!memcmp(e->r.currentOrigin,e->s.pos.trBase,12));
    CHECK(e->r.mins[2]==-24 && e->r.maxs[2]==48);
    CHECK(e->r.currentAngles[0]==0&&e->r.currentAngles[1]==e->client->ps.viewangles[1]&&!e->r.currentAngles[2]);
    e->r.linked=qtrue;stage456=3;links456++;
}
static int area456(void){
    CHECK(stage456==3 && scenario!=2);
    areas456++;stage456=4;return 0;
}
static void events456(gentity_t *e,int start){
    CHECK(stage456==1 && e==g_entities && start==e->client->ps.eventSequence);
    CHECK(cod1TrailOwner.epoch==tailRef.epoch && cod1TrailOwner.record.last==17000);
    stage456=2;
}
#define trap_GetUsercmd fetch456
#define trap_LinkEntity link456
#define trap_EntitiesInBox(...) area456()
#define trap_EntityContactCapsule(...) (abort(),0)
#define BG_PlayerTouchesItem(...) (abort(),0)
#define trap_Cvar_Update(x) CHECK((x)==&g_missionStats)
#define G_SetOrigin(...) abort()
#define ClientDamage(...) abort()
#define ClientIntermissionThink(...) abort()
#define SpectatorThink(...) abort()
#define SetClientViewAngle(...) abort()
#define BG_UpdateConditionValue(...) ((void)0)
#define BG_GetConditionValue(...) 0
#define AICast_NoReload(...) (abort(),0)
#define G_CheckForCursorHints(...) ((void)0)
#define Cmd_WolfKick_f(...) (abort(),0)
#define Cmd_Activate_f(...) abort()
#define G_Damage(...) abort()
#define ClientEvents events456
#define ClientTimerActions(...) ((void)0)
#define AICast_StartFrame(...) abort()
#define trap_InPVS(...) qfalse
#define trap_GetTag(...) (abort(),0)
#define limbo(...) abort()
#define respawn(...) abort()
#define G_Error(...) (++errors456)
#define COD1_GSC_TEST_WIP 1
#include "think.inc"
#undef COD1_GSC_TEST_WIP
#undef G_Error
#undef trap_LinkEntity
#undef trap_GetUsercmd
#undef trap_Cvar_Update
#undef BG_UpdateConditionValue
#undef BG_GetConditionValue
void after456(pmove_t *m,int msec){
    playerState_t *ps=&g_clients[0].ps;
    CHECK(m->ps==ps&&ps->commandTime==m->cmd.serverTime);
    CHECK(!memcmp(&m->oldcmd,&old456,sizeof(old456)));
    CHECK(!m->numtouch && ps->groundEntityNum==ENTITYNUM_NONE);
    CHECK(m->trace==trap_TraceCapsule && m->pointcontents==trap_PointContents);
    CHECK(ps->pm_type==(scenario==2?PM_DEAD:PM_NORMAL));
    CHECK(ps->cod1LinkMode==(scenario==2?5:1));
    CHECK(m->tracemask==(scenario==2?0x10001:0x2010001));
    CHECK(m->pmove_msec==8 && m->pmove_fixed==(replay456?0:(clock456==16950||late456)));
    if(replay456 && !steps456){
        int expected=replay456==1?16749:replay456==2?16950:15900;
        CHECK(ps->commandTime-msec==expected);
        last456=clock456=expected;
    }
    CHECK(msec>0 && ps->commandTime==last456+msec);
    last456=ps->commandTime;
    CHECK(ps->pm_time==(last456-clock456>=20?0:20-(last456-clock456)));
    CHECK(!memcmp(g_clients[0].oldOrigin,ps->origin,12));
    ++steps456;++calls456;
    stage456=1;
    if(late456)G_Cod1PlayerLifetimeActivity(g_entities);
}
static void series456(void){
    c1TrailOwner_t owner={0};
    playerState_t ps={0};
    vec3_t origin={80,100,150},eye;
    int tick[7]={500,501,502,1001,1002,1002,1503},stamp;
    ps.stats[STAT_COD1_EDGES]=COD1_LEAN_ACTIVE;
    ps.cod1EyeTarget=60;ps.cod1EyeHeight=60;ps.mins[2]=-24;
    CHECK(pmove_msec.integer==8&&!pmove_fixed.integer&&bg_prone_yawcap.integer==85&&
          bg_prone_softyawedge.integer==1&&g_playerTrailTime.integer==500);
    for(int k=0;k<7;k++){
        origin[0]=80.0f+10*k;
        int n=C1TrailAdvance(&owner,1,tick[k],g_playerTrailTime.integer,origin,&ps);
        CHECK(n==(k==1||k==4||k==6));
        CHECK(C1TrailPrevious(&owner,1,eye,&stamp));
        printf("trail n=%d tick=%d head=%d last=%d prior=%d x=%.9g y=%.9g z=%.9g\n",n,tick[k],
            owner.record.head,owner.record.last,stamp,eye[0],eye[1],eye[2]);
    }
    CHECK(!C1TrailPrevious(&owner,2,eye,&stamp));
    CHECK(!C1TrailAdvance(&owner,2,100,500,origin,&ps));
    CHECK(C1TrailPrevious(&owner,2,eye,&stamp)&&!stamp&&!eye[0]);
}
static void request456(int target,int sync){
    old456=g_clients[0].pers.cmd;
    memset(&raw456,0,sizeof(raw456));raw456.serverTime=target;raw456.wbuttons=WBUTTON_COD1_STANCE;
    g_syncronousClients.integer=sync;
    last456=clock456=g_clients[0].ps.commandTime;
    stage456=errors456=steps456=0;
    ClientThink(0);
    if(sync){CHECK(!steps456&&last456==clock456);G_RunClient(g_entities);}
    commands456++;
}
void issue454(int after){
    gclient_t *c=g_clients;
    playerState_t *s=&c->ps;
    CHECK(!G_Cod1LinkReadStamp(&tailRef)&&!G_Cod1ScriptFrameEntered());
    if(!after){
        s->commandTime=16950;c->pers.cmd.serverTime=16950;
        if(scenario==4){
            s->cod1EyeTarget=40;s->cod1EyeHeight=40;s->pm_flags=PMF_DUCKED;s->viewheight=16;
        }
        if(scenario==2){s->cod1EyeTarget=8;s->cod1EyeHeight=51;s->viewheight=-16;}
    }
    s->stats[STAT_HEALTH]=g_entities->health=scenario==2?0:100;
    c->respawnTime=20000;s->stats[STAT_COD1_EDGES]=32;
    s->standViewHeight=36;s->crouchViewHeight=16;s->deadViewHeight=-16;
    VectorSet(s->mins,-15,-15,-24);VectorSet(s->maxs,15,15,48);
    s->pm_time=20;s->pm_flags=(s->pm_flags&PMF_DUCKED)|PMF_TIME_KNOCKBACK;
    g_entities->clipmask=MASK_PLAYERSOLID;
    pmove_fixed.integer=!after && scenario!=4;
    c->pers.pmoveFixed=!after && scenario==4;
    vec3_t angles,prior,origin;
    memcpy(angles,s->cod1LinkAngles,12);memcpy(prior,cod1PlayerLife->link.previous,12);memcpy(origin,s->origin,12);
    request456(after?17050:scenario==4?16999:17000,!after&&backend);
    CHECK(!errors456 && stage456==(scenario==2?3:4) && steps456==(after?1:7));
    CHECK(s->commandTime==(after?17050:17000)&&!s->pm_time&&!(s->pm_flags&PMF_TIME_KNOCKBACK));
    CHECK(!memcmp(angles,s->cod1LinkAngles,12)&&!memcmp(prior,cod1PlayerLife->link.previous,12));
    CHECK(!memcmp(origin,s->origin,12)&&!memcmp(s->origin,g_entities->r.currentOrigin,12));
    float *latest=cod1TrailOwner.record.eye[cod1TrailOwner.record.head];
    printf("command backend=%d case=%d after=%d steps=%d target=%d eye=%.9g x=%.9g y=%.9g z=%.9g mask=%x\n",
        backend,scenario,after,steps456,s->commandTime,s->cod1EyeHeight,latest[0],latest[1],latest[2],
        scenario==2?MASK_PLAYERSOLID&~CONTENTS_BODY:g_entities->clipmask);
    if(!after)return;
    const c1TrailOwner_t trail=cod1TrailOwner;
    request456(17050,0);CHECK(!errors456&&!steps456&&!stage456);
    request456(16950,0);CHECK(!errors456&&!steps456&&!stage456);
    uint64_t saved=cod1PlayerLife->receipt.completion;
    cod1PlayerLife->receipt.completion=0;
    request456(17100,0);CHECK(errors456==1&&!steps456&&!stage456);
    cod1PlayerLife->receipt.completion=saved;
    ++cod1EntityGeneration[ref.slot];
    request456(17100,0);CHECK(errors456==1&&!steps456&&!stage456);
    --cod1EntityGeneration[ref.slot];
    /* Isolate the late refusal on a due interval, then return to the
     * saved history before the actual unlink. */
    cod1TrailOwner.record.last=level.time-501;
    const c1TrailOwner_t due=cod1TrailOwner;
    late456=1;pmove_fixed.integer=1;s->pm_time=20;
    request456(17100,0);
    CHECK(errors456==1&&steps456==1&&stage456==1&&last456==17058);
    late456=0;pmove_fixed.integer=0;checks454+=3;
    CHECK(!memcmp(&due,&cod1TrailOwner,sizeof(due)));
    cod1TrailOwner=trail;
    if(!scenario&&!backend){
        const int clocks[3]={16849,17444,14000},ends[3]={16849,17200,16000},steps[3]={2,4,2};
        gclient_t backup=*c;
        gentity_t old=*g_entities;
        for(int k=0;k<3;k++){
            replay456=k+1;
            *c=backup;*g_entities=old;
            c->pers.cmd.serverTime=s->commandTime=16950;s->pm_time=20;
            request456(clocks[k],0);
            CHECK(!errors456 && stage456==4 && s->commandTime==ends[k] && steps456==steps[k]);
            CHECK(c->pers.cmd.serverTime==ends[k]&&!memcmp(&trail,&cod1TrailOwner,sizeof(trail)));
            printf("clock index=%d prior=%d target=%d steps=%d\n",k,clock456,s->commandTime,steps456);
        }
        *c=backup;*g_entities=old;
        replay456=0;
    }
}
static void detached454(void){
    CHECK(!G_Cod1EntityLinkPlayerBound(&tailRef));
}
static void rebirth456(void){
    GscEntityRef current;
    c1TrailOwner_t saved=cod1TrailOwner;
    CHECK(level.maxclients==0);level.maxclients=1;
    CHECK(G_Cod1EntitySameAllocation(&tailRef));
    G_Cod1EntityBorn(g_entities);
    CHECK(G_Cod1EntityCapture(g_entities,&current));
    CHECK(current.slot==tailRef.slot && current.epoch==tailRef.epoch && current.generation==tailRef.generation+1);
    CHECK(!G_Cod1EntitySameAllocation(&tailRef)&&!G_Cod1PlayerLinkReady(&current));
    g_clients[0].ps.cod1LinkMode=1;
    request456(level.time,0);
    CHECK(errors456==1&&!stage456&&!steps456&&!memcmp(&saved,&cod1TrailOwner,sizeof(saved)));
    level.maxclients=0;
}
