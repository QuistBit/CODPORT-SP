/* A server-lifetime buffer bridges GAME unload. The only holder of the
 * receipt is the SV_SpawnServer invocation that took it. A later load
 * always invalidates an abandoned receipt, including after Com_Error. */
#include <limits.h>
#include "../game/cod1_campaign_transfer.h"
static struct {
    cod1CampaignTransfer_t data;
    unsigned serial,pending;
    int supported;
} svCampaign;

static void SV_Cod1CampaignSupport(void){
    svCampaign.supported=0;
    if(gvm&&gvm->dllHandle&&gvm->entryPoint&&sv_gametype&&sv_gametype->integer==GT_SINGLE_PLAYER)
        svCampaign.supported=VM_Call(gvm,GAME_COD1_STATE_ABI,COD1_CAMPAIGN_TRANSFER_API,
            (int)sizeof(svCampaign.data))==COD1_CAMPAIGN_TRANSFER_API;
}
static int SV_Cod1CampaignCall(int phase){
    uint64_t address=(uint64_t)(uintptr_t)&svCampaign.data;
    return VM_Call(gvm,GAME_COD1_CAMPAIGN_TRANSFER,phase,(int)(uint32_t)address,
        (int)(uint32_t)(address>>32),(int)sizeof(svCampaign.data),COD1_CAMPAIGN_TRANSFER_API);
}
unsigned SV_Cod1CampaignTake(const char *target){
    cod1CampaignTransfer_t *p=&svCampaign.data;
    int result;
    svCampaign.pending=0;
    if(!svCampaign.supported||!gvm||!gvm->dllHandle||!gvm->entryPoint||
       com_errorEntered||sv.state!=SS_GAME||sv.restarting||!sv_gametype||
       sv_gametype->integer!=GT_SINGLE_PLAYER||!sv_reloading||
       sv_reloading->integer!=RELOAD_NEXTMAP||Cvar_VariableIntegerValue("savegame_loading")||
       !target||!target[0]||strlen(target)>=sizeof(p->target))return 0;
    p->version=COD1_CAMPAIGN_TRANSFER_API;p->bytes=sizeof(*p);
    p->id=p->graphBytes=p->player.bytes=0;
    Q_strncpyz(p->target,target,sizeof(p->target));
    result=SV_Cod1CampaignCall(COD1_CAMPAIGN_TAKE);
    if(!result)return 0; /* Ordinary or nonpersistent transition. */
    if(result!=1||!Cod1CampaignPayloadValid(p,target)||svCampaign.serial==UINT_MAX){
        Com_Error(ERR_DROP,"Campaign transition to %s could not be captured",target);
        return 0;
    }
    svCampaign.pending=++svCampaign.serial;
    return svCampaign.pending;
}
void SV_Cod1CampaignArrive(const char *target,unsigned token){
    unsigned pending=svCampaign.pending;
    svCampaign.pending=0;
    if(!token&&!pending)return;
    if(!token||token!=pending||!svCampaign.supported||!gvm||!gvm->dllHandle||!gvm->entryPoint||
       com_errorEntered||sv.state!=SS_LOADING||sv.restarting||!sv_gametype||
       sv_gametype->integer!=GT_SINGLE_PLAYER||Cvar_VariableIntegerValue("savegame_loading")||
       !sv_mapname||!sv_mapname->string||!Cod1CampaignPayloadValid(&svCampaign.data,target)||
       Q_stricmp(sv_mapname->string,target)||SV_Cod1CampaignCall(COD1_CAMPAIGN_ARRIVE)!=1)
        Com_Error(ERR_DROP,"Campaign transition was not accepted by the destination GAME");
}
