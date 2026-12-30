#include "../g_cod1_campaign_player_api.h"
static int C1PP_Owned(const cod1PlayerLifetime_t *life){
    return life&&!life->entity.slot&&G_Cod1PlayerLifetimeSameCompleted(life)&&
        PlayerNativePlayer(&life->entity)&&g_entities[0].r.linked&&
        level.clients[0].ps.persistant[PERS_SPAWN_COUNT]==life->spawn_count;
}
int G_Cod1CampaignPlayerCapture(const cod1PlayerLifetime_t *life,const char *target,
    uint32_t id,cod1CampaignPlayer_t *record){
    cod1AmmoRegistryReceipt_t registry;
    C1PlayerLayout layout;
    cod1CampaignPlayer_t candidate;
    Cod1PlayerHealthFields field;
    if(!record||cod1PlayerNativeBusy||!C1PP_Owned(life)||!CAR_Build(&registry)||
       !C1PP_Layout(&layout,&registry,&level.clients[0].ps))return 0;
    field=cod1PlayerHealthFields[0];
    if(!C1PP_Encode(&candidate,&layout,target,id,&level.clients[0].ps,g_entities[0].health,
       PlayerHealthFieldCurrent(&life->entity,&field),field.maximum)||!C1PP_Owned(life))return 0;
    *record=candidate;
    return 1;
}
int G_Cod1CampaignPlayerRestore(const cod1PlayerLifetime_t *input,const char *target,
    uint32_t id,const cod1CampaignPlayer_t *record,int (*publish)(int,char *,size_t),
    int (*current)(void),char *error,size_t cap){
    cod1AmmoRegistryReceipt_t registry;
    C1PlayerLayout layout;
    C1PlayerRestore dst;
    cod1PlayerLifetime_t life;
    Cod1PlayerHealthFields field,after={0};
    gclient_t *client;
    playerState_t before;
    int health,now,i,ok=0;
    if(!input||!record||!publish||!current||cod1PlayerNativeBusy)return 0;
    life=*input;
    if(!C1PP_Owned(&life)||!CAR_Build(&registry))return 0;
    client=g_entities[0].client;before=client->ps;health=g_entities[0].health;
    now=level.time;field=cod1PlayerHealthFields[0];
    if(!C1PP_Layout(&layout,&registry,&before)||
       !C1PP_Decode(&dst,&layout,target,id,&before,record))return 0;
    if(dst.known){
        after.player=life.entity;after.spawnCount=life.spawn_count;
        after.present=1;after.maximum=dst.maximum;
    }
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    for(i=1;i<=registry.weaponCount;i++)if(dst.registerWeapon[i]){
        if(!current()||cod1PlayerNativeCancelled||!C1PP_Owned(&life)||
           !publish(i-1,error,cap))goto done;
    }
    if(!current()||cod1PlayerNativeCancelled||!C1PP_Owned(&life)||level.time!=now||
       g_entities[0].client!=client||g_entities[0].health!=health||
       memcmp(&before,&client->ps,sizeof(before))||memcmp(&field,cod1PlayerHealthFields,sizeof(field))||
       !CAR_Current(&registry))goto done;
    /* Same completion, new activity. No callback separates these writes. */
    G_Cod1PlayerLifetimeActivity(&g_entities[0]);
    client->ps=dst.ps;g_entities[0].health=dst.health;cod1PlayerHealthFields[0]=after;
    ok=1;
done:
    cod1PlayerNativeBusy=0;
    return ok;
}
