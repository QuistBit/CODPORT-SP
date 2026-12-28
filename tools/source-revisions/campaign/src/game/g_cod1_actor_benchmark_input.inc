/* Input playback for automated cases. The runner explicitly
 * enables synchronous user commands in its own fresh process. Only the
 * local player's command is supplied here. ClientThink_real, movement,
 * collision and all AI see the normal player and the normal 50 ms tick. */
#include "bg_cod1_stance.h"
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "g_cod1_actor_benchmark_use.inc"
#endif

static struct {
    int enabled, follow, direction;
    unsigned steps, inputs, moved, turns, hash;
} abLeader;

static void ActorBenchmarkLeaderInit(const char *mode) {
    memset(&abLeader,0,sizeof(abLeader));
    if(mode&&*mode&&trap_Cvar_VariableIntegerValue("ab_batch")==1&&
       trap_Cvar_VariableIntegerValue("ab_exit")==1&&
       trap_Cvar_VariableIntegerValue("g_syncronousClients")==1&&
       (!strcmp(mode,"follow")||trap_Cvar_VariableIntegerValue("ab_fixed")==1)){
        abLeader.enabled=1;
        /* Mode 2 keeps the leader neutral even during a follow run. */
        abLeader.follow=!strcmp(mode,"follow")&&trap_Cvar_VariableIntegerValue("ab_fixed")!=2;
        abLeader.hash=2166136261u;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
        ActorBenchmarkUseInit(mode);
#endif
    }
}

static void ActorBenchmarkRunLeader(gentity_t *ent) {
    const unsigned elapsed=(unsigned)level.time-(unsigned)g_actorBenchmarkStart;
    usercmd_t input={0};
    gclient_t *cl=ent->client;
    const unsigned char *p;
    const float x=cl->ps.origin[0];
    unsigned i;
    int direction;
    /* The anchor chain runs along X. Let the initial orders settle,
     * walk towards the group, reverse, then approach once more. */
    /* Other scenarios keep a neutral command. Movement imposed by
     * damage or contact is still integrated by the regular client. */
    if(abLeader.follow&&elapsed>1500&&elapsed<=6000)
        input.forwardmove=elapsed<=3000||elapsed>4500?127:-127;
    /* CL_Cod1StanceMove also marks a neutral standing command. Without
     * that bit Pmove clears the eye target and takes the legacy movement
     * path even when every axis is zero. */
    input.wbuttons=WBUTTON_COD1_STANCE;
    input.weapon=cl->ps.weapon;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(abUse.stage)ActorBenchmarkUseCommand(ent,elapsed,&input);
#endif
    cl->pers.cmd=input;
    G_RunClient(ent);
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(abUse.stage)ActorBenchmarkUseResult(ent,&input);
#endif
    ++abLeader.steps;
    if(input.forwardmove)++abLeader.inputs;
    direction=(cl->ps.origin[0]>x)-(cl->ps.origin[0]<x);
    if(direction){
        ++abLeader.moved;
        if(abLeader.direction&&abLeader.direction!=direction)++abLeader.turns;
        abLeader.direction=direction;
    }
    abLeader.hash=(abLeader.hash^(unsigned char)input.forwardmove)*16777619u;
    p=(const unsigned char *)cl->ps.origin;
    for(i=0;i<sizeof(cl->ps.origin);++i)
        abLeader.hash=(abLeader.hash^p[i])*16777619u;
}

static void ActorBenchmarkLeaderReport(void) {
    if(abLeader.enabled)
        G_Printf("[ActorBench] leader steps=%u inputs=%u moved=%u turns=%u state=%08x\n",
            abLeader.steps,abLeader.inputs,abLeader.moved,abLeader.turns,abLeader.hash);
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(abLeader.enabled)ActorBenchmarkUseReport();
#endif
}
