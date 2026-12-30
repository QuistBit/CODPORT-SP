#include "../bg_cod1_viewhands.h"
/* GAME 20015C60 / player +AC. Zero is a real assignment. Look up
 * the map's registered resource before publishing its typed wire value. */
typedef struct {
    const GscPlayerNativeRequest *borrowed,*request;
    cod1PlayerLifetime_t life;
    gclient_t *client;
    int previous,host;
    int (*current)(void *);
    void *token;
} C1PlayerModelScope;
static int PlayerMapModelGate(void *context,int action){
    C1PlayerModelScope *c=context;
    const GscEntityRef *ref=&c->request->player;
    if(!cod1PlayerNativeBusy||cod1PlayerNativeCancelled||level.time!=c->host||
       cod1ActorModelRegistryBusyEpoch!=ref->epoch||cod1EntityEpoch!=ref->epoch||
       !cod1EntityReady||level.spawning||level.restarted)return 0;
    if(action==C1MR_READ)return 1;
    if(action==C1MR_CREATE&&!G_Cod1MapModelStarting(ref->epoch))return 0;
    return (action==C1MR_COMMIT||c->current(c->token)==1)&&cod1PlayerNativeBusy&&!cod1PlayerNativeCancelled&&
        level.time==c->host&&cod1ActorModelRegistryBusyEpoch==ref->epoch&&
        !memcmp(c->request,c->borrowed,sizeof(*c->request))&&
        G_Cod1PlayerLifetimeSameCompleted(&c->life)&&PlayerNativePlayer(ref)&&
        c->client==g_entities[ref->slot].client&&c->client->ps.cod1ViewHands==c->previous;
}
static int PlayerMapViewInvoke(const GscPlayerNativeRequest *input,
    GscPlayerNativeResult *output,char *error,size_t size,int (*current)(void *),void *lease){
    GscPlayerNativeRequest q=*input;
    C1PlayerModelScope c;
    int slot=0,ok=0;
    uint64_t epoch=q.player.epoch;
    if(cod1ActorModelRegistryBusyEpoch||!epoch||q.now_ms<0||q.value||q.number!=0.0f||
       q.kind!=GSC_PLAYER_SET_VIEWMODEL||!memchr(q.weapon,0,sizeof(q.weapon))||
       !PlayerNativePlayer(&q.player)||!G_Cod1PlayerLifetimeRead(&q.player,&c.life))return 0;
    c.client=g_entities[q.player.slot].client;
    c.host=level.time;c.previous=c.client->ps.cod1ViewHands;
    c.borrowed=input;c.request=&q;c.current=current;c.token=lease;
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    cod1ActorModelRegistryBusyEpoch=epoch;
    if(q.weapon[0]){
        cod1ModelPrecache_t request={0};
        cod1ModelResourceReference_t resource;
        char name[MAX_QPATH],text[MAX_STRING_CHARS];
        if(!Cod1PrecacheNameBytes(q.weapon,1,MAX_QPATH)||!Cod1ViewMapLeaf(q.weapon))goto done;
        request.version=COD1_PRECACHE_VERSION;request.bytes=sizeof(request);
        strcpy(request.name,q.weapon);
        slot=MapModelResolve(&request,PlayerMapModelGate,&c,&resource,name);
        if(!slot||!PlayerMapModelGate(&c,C1MR_VERIFY)||
           !MapModelReadString(slot,text,PlayerMapModelGate,&c)||strcmp(text,name)||
           !ActorModelValidateResource(&resource)||!PlayerMapModelGate(&c,C1MR_COMMIT))goto done;
    }else if(!PlayerMapModelGate(&c,C1MR_VERIFY))goto done;
    c.client->ps.cod1ViewHands=slot?COD1_VIEW_MAP_TAG+slot:0;
    memset(output,0,sizeof(*output));ok=1;
done:
    if(cod1ActorModelRegistryBusyEpoch==epoch)cod1ActorModelRegistryBusyEpoch=0;
    cod1PlayerNativeBusy=0;
    if(!ok)EntityError(error,size,"setViewmodel lost its player, slot, map phase or loaded model");
    return ok;
}

/* Player-owned state: normal Session end does not undo a script assignment.
 * Player initialization/map lifecycle clears the playerState with its owner.
 * No renderer handles or guessed retail model index cross this boundary. */
static int PlayerViewmodelInvoke(const GscPlayerNativeRequest *input,
    GscPlayerNativeResult *output,char *error,size_t size,
    int (*current)(void *),void *lease) {
    GscPlayerNativeRequest request;GscPlayerNativeResult result;
    gentity_t *ent;gclient_t *client;int selected,previous,now;
    if(!input||!output||!current||PlayerNormalHealthBorrowed(input,sizeof(*input))||
       PlayerNormalHealthBorrowed(output,sizeof(*output))||PlayerNormalHealthBorrowed(error,size))return 0;
    request=*input;memset(&result,0,sizeof(result));
    if(!PlayerNativePlayer(&request.player)||request.kind!=GSC_PLAYER_SET_VIEWMODEL||
       request.value||request.number!=0.0f||request.now_ms<0||
       !memchr(request.weapon,0,sizeof(request.weapon))||!Cod1ViewHandsId(request.weapon,&selected))goto refused;
    ent=&g_entities[request.player.slot];client=ent->client;
    previous=client->ps.cod1ViewHands;now=level.time;
    cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
    if(!current(lease)||cod1PlayerNativeCancelled||!PlayerNativePlayer(&request.player)||
       ent->client!=client||level.time!=now||client->ps.cod1ViewHands!=previous||
       memcmp(input,&request,sizeof(request))) {
        cod1PlayerNativeBusy=0;goto refused;
    }
    client->ps.cod1ViewHands=selected;*output=result;cod1PlayerNativeBusy=0;return 1;
refused:
    EntityError(error,size,"setViewmodel requires a current player and an admitted original loadout hands model");return 0;
}
