/* GAME 359B0 stores the player at the request. The script game cell
 * remains live through the fade and victory screen and is taken only at
 * the map hand-off. No running thread, client pointer or entity crosses it. */
#include "../cod1_campaign_transfer.h"
#include "../g_cod1_campaign_player_api.h"
_Static_assert((int)GSC_GAME_TRANSFER_MAX==(int)COD1_CAMPAIGN_GRAPH_BYTES,"campaign graph envelope");
static struct {
    uint64_t epoch,session;
    int accepted,pending,departed;
    cod1PlayerLifetime_t player;
    cod1CampaignTransfer_t data;
} gscCarry;
static void GscCarryRetire(void){
    gscCarry.epoch=gscCarry.session=0;
    gscCarry.accepted=gscCarry.pending=gscCarry.departed=0;
    gscCarry.data.graphBytes=gscCarry.data.player.bytes=0;
}
static int GscCarryCurrent(void){
    return gscCarry.epoch&&gscCarry.epoch==G_Cod1EntityMapEpoch()&&
        gscCarry.session&&gscCarry.session==gscTestId&&gscTestSession&&
        gscTestEntityMode==43&&!gscTestStopRequested&&!gscTestPreparingEarly&&
        G_Cod1GscNativeCampaignActive()&&!level.restarted&&GscTestModuleReadCurrent();
}
/* A negotiated host is mandatory for persistence. The port's previous
 * ABI, replay probes and non-campaign profiles cannot promise delivery. */
int G_Cod1CampaignSupport(void){
    if(gscTestBusy||gscCarry.epoch||!G_Cod1GscNativeCampaignActive()||
       !gscTestSession||!gscTestId||gscTestEntityMode!=43||!GscTestModuleReadCurrent())return 0;
    gscCarry.epoch=G_Cod1EntityMapEpoch();gscCarry.session=gscTestId;
    return GscCarryCurrent();
}
static int GscCarryCapture(const GscChangeLevel *p){
    cod1PlayerLifetime_t life;
    uint32_t id;
    if(!GscCarryCurrent()||gscCarry.pending||gscCarry.departed||!p||!p->persistent||
       p->id!=gscCarry.session||p->map!=gscCarry.epoch||p->session!=gscTestSession||
       gscCampaignOwner47.profile==C1CP47_PROFILE_ACTOR_BENCHMARK||
       !C1CP47_FindMap(p->target)||!strcmp(p->target,c1cp47Benchmark.map)||
       !G_Cod1PlayerLifetimeRead(&p->player,&life))return 0;
    id=(uint32_t)trap_Milliseconds()+((uint32_t)rand()&65535u);
    if(!GscCarryCurrent()||!G_Cod1CampaignPlayerCapture(&life,p->target,id,&gscCarry.data.player))return 0;
    gscCarry.data.id=id;gscCarry.player=life;
    return 1;
}
static int GscCarryTake(cod1CampaignTransfer_t *p){
    GscChangeLevel request=gscChangeLevel;
    size_t bytes;
    if(request.phase!=3||!request.persistent)return 0;
    if(gscCarry.departed||gscCarry.pending||!GscCarryCurrent()||!GscChangeOwned(&request)||
       strcmp(p->target,request.target)||!G_Cod1PlayerLifetimeSameCompleted(&gscCarry.player)||
       !gscCarry.data.player.bytes)return -1;
    bytes=gsc_session_game_pack(gscTestSession,gscTestId,p->graph,sizeof(p->graph));
    if(!bytes||!GscCarryCurrent()||!GscChangeOwned(&request))return -1;
    p->graphBytes=(uint32_t)bytes;p->player=gscCarry.data.player;p->id=gscCarry.data.id;
    gscCarry.departed=1;
    G_Printf("[Campaign] TRANSFER_OUT target=%s player=%u graph=%u\n",p->target,p->player.bytes,p->graphBytes);
    return 1;
}
static int GscCarryArrive(const cod1CampaignTransfer_t *p){
    const c1cp47Route *route=C1CP47_FindProfile(gscCampaignOwner47.profile);
    GscSessionTiming t;
    if(!route||route==&c1cp47Benchmark||!GscCarryCurrent()||gscCarry.accepted||gscCarry.departed||
       gscTestClientStartup.phase!=1||gscTestClientStartup.ready||gscTestClientStartup.cancelled||
       gscTestClientStartup.epoch!=gscCarry.epoch||gscTestClientStartup.id!=gscCarry.session||
       gscTestClientStartup.session!=gscTestSession||strcmp(route->root,gscTestClientStartup.path)||
       !Cod1CampaignPayloadValid(p,route->map)||
       !gsc_session_timing(gscTestSession,&t)||t.busy||t.has_error||
       t.session_id!=gscTestId||t.state!=GSC_SESSION_PREPARED)return -1;
    memcpy(&gscCarry.data,p,offsetof(cod1CampaignTransfer_t,graph)+p->graphBytes);
    gscCarry.accepted=gscCarry.pending=1;
    return 1;
}
int G_Cod1CampaignTransfer(int phase,cod1CampaignTransfer_t *p){
    if(gscTestBusy||!p||p->version!=COD1_CAMPAIGN_TRANSFER_API||p->bytes!=sizeof(*p)||
       !memchr(p->target,0,sizeof(p->target)))return -1;
    if(phase==COD1_CAMPAIGN_TAKE)return GscCarryTake(p);
    if(phase==COD1_CAMPAIGN_ARRIVE)return GscCarryArrive(p);
    return -1;
}
static int GscCarryApplying(void){
    return gscCarry.pending&&gscCarry.accepted&&!gscCarry.departed&&GscCarryCurrent()&&
        gscTestClientStartup.phase==2&&gscTestClientStartup.ready&&!gscTestClientStartup.cancelled&&
        gscTestClientStartup.id==gscCarry.session&&gscTestClientStartup.epoch==gscCarry.epoch&&
        GscTestClientStartupCurrent(&gscTestClientStartup,1);
}
static int GscCarryApply(char *error,size_t cap){
    const cod1CampaignTransfer_t *p=&gscCarry.data;
    char command[64];
    if(!gscCarry.pending)return 1;
    if(!GscCarryApplying()||!gsc_session_game_unpack(gscTestSession,gscTestId,p->graph,p->graphBytes)){
        GscTestError(error,cap,"campaign game array or prepared player owner invalid");return 0;
    }
    if(!G_Cod1CampaignPlayerRestore(&gscTestClientStartup.completed_spawn,p->target,p->id,&p->player,
         GscTestItemCarry,GscCarryApplying,error,cap)){
        if(!error||!cap||!error[0])GscTestError(error,cap,"campaign player record or weapon registration invalid");
        return 0;
    }
    snprintf(command,sizeof(command),"cod1scriptweapon %d",level.clients[0].ps.weapon);
    trap_SendServerCommand(0,command);
    if(!GscCarryApplying()){
        GscTestError(error,cap,"campaign player changed during weapon selection");return 0;
    }
    gscCarry.pending=0;
    G_Printf("[Campaign] TRANSFER_IN target=%s player=%u graph=%u\n",p->target,p->player.bytes,p->graphBytes);
    return 1;
}
