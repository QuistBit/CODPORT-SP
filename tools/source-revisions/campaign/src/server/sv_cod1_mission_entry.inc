/* This file follows sv_cod1_campaign_transfer.inc. Keep the entry stream
 * separate from live hand-off state, even on a failed or partial write. */
#include "sv_cod1_mission_file.inc"

static unsigned char svMissionBytes[C1ME_LIMIT];
static const char *const svMissionPath[]={"save/mission_a.c1m","save/mission_b.c1m"};

static int SV_MissionSlot(int slot,c1MissionEntry_t *h){
    int bytes=FS_ReadHomeFile(svMissionPath[slot],svMissionBytes,sizeof(svMissionBytes));
    return SV_MissionInspect(svMissionBytes,bytes,h)?bytes:0;
}
/* Zero is reserved for no file. Compare successive numbers modulo 2^32
 * so that a wrap from UINT32_MAX to 1 also leaves a usable backup. */
static int SV_MissionLatest(c1MissionEntry_t *h){
    c1MissionEntry_t a,b;
    int first=SV_MissionSlot(0,&a),second=SV_MissionSlot(1,&b);
    if(second&&(!first||b.sequence-a.sequence<0x80000000u)){
        *h=b;
        return 1;
    }
    if(first&&SV_MissionSlot(0,h)&&a.sequence==h->sequence)return 0;
    return -1;
}
static int SV_MissionLocal(void){
    return !com_errorEntered&&(!com_dedicated||!com_dedicated->integer)&&
        !Cvar_VariableIntegerValue("com_buildScript");
}
void SV_Cod1MissionInit(void){
    c1MissionEntry_t h;
    Cvar_Get("sv_missionEntry","0",CVAR_ROM);
    Cvar_Set("sv_missionEntry",SV_MissionLocal()&&SV_MissionLatest(&h)>=0?"1":"0");
}
static int SV_MissionWrite(const char *map,int skill,const cod1CampaignTransfer_t *p){
    c1MissionEntry_t h;
    int prior=SV_MissionLatest(&h),slot=prior==0?1:0;
    uint32_t sequence=prior<0?1:h.sequence+1,checksum;
    fileHandle_t file;
    int bytes,written;
    if(prior>=0&&!strcmp(map,h.map)&&skill==(int)h.skill&&
       ((!p&&!h.player)||(p&&h.id==p->id&&h.maximum==p->player.maximum_known&&
        h.player==p->player.bytes&&h.graph==p->graphBytes&&
        !memcmp(svMissionBytes+C1ME_HEADER,p->player.body,h.player)&&
        !memcmp(svMissionBytes+C1ME_HEADER+h.player,p->graph,h.graph))))return 1;
    if(!sequence)sequence=1;
    bytes=SV_MissionEncode(svMissionBytes,sizeof(svMissionBytes),sequence,map,skill,p);
    if(!bytes)return 0;
    checksum=SV_MissionGet(svMissionBytes+bytes-C1ME_TAIL);
    file=FS_FOpenFileWrite(svMissionPath[slot]);
    if(!file)return 0;
    written=FS_Write(svMissionBytes,bytes,file);
    FS_FCloseFile(file);
    return written==bytes&&SV_MissionSlot(slot,&h)==bytes&&h.sequence==sequence&&
        SV_MissionGet(svMissionBytes+bytes-C1ME_TAIL)==checksum;
}
void SV_Cod1MissionRemember(void){
    const cod1CampaignTransfer_t *p=NULL;
    const char *map;
    if(!SV_MissionLocal()||!svCampaign.supported||!gvm||!gvm->dllHandle||!gvm->entryPoint||
       sv.state!=SS_GAME||sv.restarting||!sv_gametype||sv_gametype->integer!=GT_SINGLE_PLAYER||
       !sv_mapname||!SV_MissionTarget(map=sv_mapname->string)||svCampaign.pending||
       Cvar_VariableIntegerValue("savegame_loading")||Cvar_VariableIntegerValue("sv_cheats"))return;
    if(svCampaign.entry){
        p=&svCampaign.data;
        if(svCampaign.entry!=svCampaign.serial||svCampaign.serverId!=sv.serverId||
           !Cod1CampaignPayloadValid(p,map))return;
    }
    if(!SV_MissionWrite(map,Cvar_VariableIntegerValue("g_gameskill"),p)){
        Com_Printf("[Campaign] Could not store mission entry for %s\n",map);
        return;
    }
    Cvar_Set("sv_missionEntry","1");
    Com_Printf("[Campaign] Mission entry ready for %s (carry %d)\n",map,p!=NULL);
}
/* Re-read at activation. The menu visibility hint is never authority to
 * launch a map, and an existing server cannot be replaced by this path. */
static int SV_MissionRead(c1MissionEntry_t *h){
    return SV_MissionLocal()&&!Cvar_VariableIntegerValue("sv_running")&&
        !Cvar_VariableIntegerValue("savegame_loading")&&sv.state==SS_DEAD&&SV_MissionLatest(h)>=0;
}
unsigned SV_Cod1MissionSelect(char *map){
    c1MissionEntry_t h;
    if(!map||!SV_MissionRead(&h))return 0;
    Q_strncpyz(map,h.map,MAX_QPATH);
    return h.sequence;
}
int SV_Cod1MissionStage(const char *map,unsigned sequence,unsigned *token,int *skill){
    c1MissionEntry_t h;
    if(!map||!token||!skill||!SV_MissionRead(&h)||h.sequence!=sequence||strcmp(map,h.map))return 0;
    svCampaign.entry=svCampaign.pending=0;
    if(h.player){
        if(svCampaign.serial==UINT_MAX)return 0;
        SV_MissionUnpack(svMissionBytes,&h,&svCampaign.data);
        if(!Cod1CampaignPayloadValid(&svCampaign.data,map))return 0;
        svCampaign.pending=++svCampaign.serial;
    }
    *token=svCampaign.pending;
    *skill=(int)h.skill;
    return 1;
}
