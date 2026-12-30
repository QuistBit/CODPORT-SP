/* GAME 32CE0/32D90. Client and non-client use different maxima.
 * Health lives on the entity until ClientEndFrame publishes it. */
#include "../cod1_gsc/cod1_normal_health14.h"
static int PlayerNormalHealthBorrowed(const void *p,size_t n) {
    return PlayerHealthFieldStoragePrivate(p,n)||PlayerNativeOverlap(p,n,g_entities,sizeof(g_entities))||
        (level.clients&&level.maxclients>0&&level.maxclients<=MAX_CLIENTS&&
         PlayerNativeOverlap(p,n,level.clients,sizeof(gclient_t)*(size_t)level.maxclients))||
        PlayerNativeOverlap(p,n,&level,sizeof(level))||
        PlayerNativeOverlap(p,n,cod1PlayerFreezeOwners,sizeof(cod1PlayerFreezeOwners));
}
static int PlayerNormalHealthInvoke(const GscPlayerNativeRequest *input,
    GscPlayerNativeResult *output,char *error,size_t size,int (*current)(void *),void *lease,int mapped){
    GscPlayerNativeRequest q;
    GscPlayerNativeResult result={0};
    gentity_t*ent;
    gclient_t*client;
    cod1ActorLease_t actor,after;
    cod1PlayerLifetime_t player;
    int now=level.time,health,maximum,warn=0,ok=0;
    int32_t desired=0;
    if(!input||!output||!current||PlayerNormalHealthBorrowed(input,sizeof(*input))||
       PlayerNormalHealthBorrowed(output,sizeof(*output))||PlayerNormalHealthBorrowed(error,size)||
       G_Cod1PlayerLifetimePrivate(input,sizeof(*input))||G_Cod1PlayerLifetimePrivate(output,sizeof(*output))||
       G_Cod1PlayerLifetimePrivate(error,size))return 0;
    memcpy(&q,input,sizeof(q));
    if(q.player.slot>=MAX_GENTITIES||q.now_ms<0||q.value||q.weapon[0]||!isfinite(q.number)||
       (q.kind==GSC_PLAYER_GET_NORMAL_HEALTH&&q.number!=0.0f))goto refused;
    ent=&g_entities[q.player.slot];client=ent->client;
    if(client){
        if(!PlayerNativePlayer(&q.player)||(mapped&&!G_Cod1PlayerLifetimeRead(&q.player,&player)))goto refused;
        /* +7440 survives a spawn, which projects it to +EC. */
        maximum=client->pers.maxHealth;
    }else{
        if(!mapped||!ActorScriptLease(&q.player,&actor)||
           !cod1Actors[actor.actorIndex].nativeDataInitialized)goto refused;
        maximum=cod1Actors[actor.actorIndex].nativeData.entity.maxhealth;
    }
    health=ent->health;
    if(q.kind==GSC_PLAYER_SET_NORMAL_HEALTH){
        if(!Cod1NormalHealth14Set(maximum,q.number,&desired))goto refused;
        if(!client&&health<=0)warn=1;
    }else if(q.kind==GSC_PLAYER_GET_NORMAL_HEALTH){
        result.kind=GSC_PLAYER_RESULT_FLOAT;
        if(!maximum&&!client)warn=2;
        else if((maximum||health)&&!Cod1NormalHealth14Get(health,maximum,&result.number))goto refused;
    }else goto refused;
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    if(warn==1)G_Printf("WARNING: setnormalhealth on entity %u with health %d, maximum %d\n",q.player.slot,health,maximum);
    if(warn==2)G_Printf("WARNING: getnormalhealth on entity %u without maximum\n",q.player.slot);
    if(!cod1PlayerNativeCancelled&&current(lease)==1&&cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled&&
       level.time==now&&ent->health==health&&ent->client==client&&!memcmp(input,&q,sizeof(q))){
        if(client){
            ok=PlayerNativePlayer(&q.player)&&client->pers.maxHealth==maximum&&
               (!mapped||G_Cod1PlayerLifetimeSameCompleted(&player));
        }else{
            ok=ActorScriptLease(&q.player,&after)&&after.serial==actor.serial&&after.actorIndex==actor.actorIndex&&
               cod1Actors[actor.actorIndex].nativeDataInitialized&&
               cod1Actors[actor.actorIndex].nativeData.entity.maxhealth==maximum;
        }
    }
    if(ok){
        /* Entity health is the live value. Mirror its field image for the
         * existing Actor data consumer. Do not write maxhealth or AI life. */
        if(q.kind==GSC_PLAYER_SET_NORMAL_HEALTH){
            ent->health=desired;
            if(!client)cod1Actors[actor.actorIndex].nativeData.entity.health=desired;
        }
        *output=result;
    }
    cod1PlayerNativeBusy=0;
    if(ok)return 1;
refused:
    EntityError(error,size,"normal health owner retired, invalid fraction or unavailable maximum");
    return 0;
}
