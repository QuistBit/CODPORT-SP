/* Embedded in the real frame run. Only adjacent services are controlled. */
#undef ClientEndFrame
static int playerPhase,published,errors,packed;
static unsigned spawnTails,goodTails,deadTails,skipTails,rejectedTails,detachTails,preCopy;
static float expectPos[3],expectAccum[3],expectPrev[3],priorPos[3];
static void compareAt(const float *a,const float *b,int line){
    for(int k=0;k<3;k++)if(!(fabs((double)a[k]-b[k])<.00025)){
        fprintf(stderr,"mismatch at %d k=%d %.9g vs %.9g\n",line,k,a[k],b[k]);exit(1);
    }
}
#define comparePlayer(a,...) compareAt(a,__VA_ARGS__,__LINE__)
static void atPack(void){
    if(playerPhase==2){
        CHECK(scenario<5&&g_clients[0].ps.stats[STAT_HEALTH]==100);
        if(scenario==3)comparePlayer(g_clients[0].ps.origin,priorPos);
        else comparePlayer(g_clients[0].ps.origin,expectPos);
    }
    ++packed;
}
#define SpectatorClientEndFrame(x) abort()
#define P_WorldEffects(x) ((void)0)
#define P_DamageFeedback(x) ((void)0)
#define G_SetClientSound(x) ((void)0)
#define G_Error(...) (++errors)
#define BG_PlayerStateToEntityStateExtraPolate(a,b,c,d) atPack()
#define BG_PlayerStateToEntityState(a,b,c) atPack()
#define SendPendingPredictableEvents(x) ((void)0)
#define AICast_CheckDangerousEntity(...) abort()
vmCvar_t g_smoothClients;
#define COD1_GSC_TEST_WIP 1
#include "endframe.inc"
#undef COD1_GSC_TEST_WIP
#undef G_Error
void playerPublished(void *p){
    gentity_t *e=p;
    CHECK(e==g_entities&&playerPhase==2&&!published);
    CHECK(e->s.pos.trType==TR_INTERPOLATE&&!e->s.pos.trTime&&!e->s.pos.trDuration);
    comparePlayer(e->s.pos.trDelta,(float[3]){0});
    comparePlayer(e->s.pos.trBase,expectPos);
    comparePlayer(e->r.currentOrigin,expectPos);
    comparePlayer(e->client->ps.origin,priorPos);
    comparePlayer(e->r.currentAngles,(float[3]){12,-15,21});
    comparePlayer(cod1PlayerLife->link.previous,expectPrev);
    comparePlayer(cod1PlayerLife->link.accumulated,expectAccum);
    CHECK(cod1PlayerLife->link.mode==(scenario==2?5:1));
    CHECK(e->client->ps.stats[STAT_HEALTH]==(scenario==2?0:100));
    ++published;++preCopy;
    if(scenario==6)G_Cod1PlayerLifetimeActivity(e);
    if(scenario==7)g_entities[144].r.currentOrigin[1]+=17;
}
static void spawnHuman(void){
    gentity_t *e=g_entities;
    gclient_t *c=g_clients;
    memset(c,0,sizeof(*c));
    uint64_t token=Cod1PlayerLifeBegin(e);
    CHECK(token);
    Cod1PlayerLifeExpectBirth(e,token);
    G_Cod1EntityBorn(e);
    c->pers.connected=CON_CONNECTED;c->ps.mins[2]=-24;
    c->ps.cod1EyeTarget=60;c->ps.cod1EyeHeight=scenario==4?39.5f:60;
    c->ps.viewheight=36;
    e->r.linked=qtrue;e->s.eType=ET_PLAYER;e->health=100;
    Cod1PlayerLifeBind(e,token);
    CHECK(Cod1PlayerLifeSpawnEntered(e)==token);
    ++c->ps.persistant[PERS_SPAWN_COUNT];
    Cod1LinkPlayerSpawn(e,token);
    CHECK(G_Cod1EntityCapture(e,&tailRef)&&!G_Cod1PlayerLinkReady(&tailRef));
    playerPhase=1;packed=published=errors=0;
    ClientEndFrame(e);
    CHECK(!errors&&!published&&packed==1&&!G_Cod1EntityLinkPlayerBound(&tailRef));
    ++spawnTails;
    Cod1PlayerLifeSpawnReturned(e,token);
    Cod1PlayerLifeComplete(e,token);
    CHECK(G_Cod1PlayerLinkReady(&tailRef)&&EntityLinkOwner(&tailRef));
    playerPhase=0;
}
static void bindHuman(void){
    gentity_t *e=g_entities;
    GscEntityLinkRequest q={0};
    const GscEntityLinkHost *host=G_Cod1EntityLinkHost();
    char err[256]={0};
    q.operation=GSC_ENTITY_LINK_ATTACH;q.now_ms=level.time;q.child=tailRef;q.parent=ref;
    q.explicit_offsets=scenario!=0;q.argc=q.explicit_offsets?4:2;
    strcpy(q.tag,"TAG_origin");
    memcpy(priorPos,(float[3]){80,100,150},12);
    memcpy(e->r.currentOrigin,priorPos,12);memcpy(e->client->ps.origin,priorPos,12);
    memcpy(e->r.currentAngles,(float[3]){12,-15,21},12);
    if(q.explicit_offsets){
        memcpy(q.origin,(float[3]){31,53,64},12);
        memcpy(q.angles,(float[3]){28,54,-32},12);
    }
    if(scenario==4){
        C1PlayerLinkRead read;
        CHECK(Cod1LinkPlayerRead(&tailRef,&read));
        CHECK(Cod1LinkPlayerScale(&read,(float[3]){.5f,1,.25f}));
    }
    CHECK(host->invoke(host->user,&q,err,sizeof(err),context,&level));
    CHECK(G_Cod1EntityLinkPlayerBound(&tailRef));
    CHECK(!G_Cod1PlayerLinkEndFrame(e));
}
static void checkHuman(gentity_t *e,const float frame[12]){
    float world[12];
    float oldY=g_entities[144].r.currentOrigin[1];
    gclient_t *c=g_clients;
    int priorMode=c->ps.pm_type;
    CHECK(C1EL_Multiply(cod1EntityLinks[0].local,frame,world));
    CHECK(C1EL_Angles(world,expectPrev));
    for(int k=0;k<3;k++){
        expectPos[k]=world[9+k]+c->ps.cod1EyeHeight*world[6+k];
        expectAccum[k]=expectPrev[k]*cod1PlayerLife->link.scale[k];
    }
    expectPos[2]-=c->ps.cod1EyeHeight+c->ps.mins[2];
    if(!scenario)comparePlayer(world+9,(float[3]){80,100,126});
    c->ps.stats[STAT_HEALTH]=scenario==2?0:100;
    c->noclip=scenario==3;
    playerPhase=2;published=packed=errors=0;
    ClientEndFrame(e);
    playerPhase=0;
    g_entities[144].r.currentOrigin[1]=oldY;
    if(scenario==5)g_entities[144].r.currentOrigin[0]-=50;
    CHECK(published==(scenario!=3&&scenario!=5));
    CHECK(errors==(scenario>=5)&&packed==!errors);
    CHECK(c->ps.pm_type==priorMode);
    if(scenario>=5){comparePlayer(c->ps.origin,priorPos);++rejectedTails;}
    else if(scenario==3){CHECK(!cod1PlayerLife->link.mode);++skipTails;}
    else{
        comparePlayer(c->ps.origin,expectPos);
        CHECK(cod1PlayerLife->link.mode==(scenario==2?5:1));
        if(scenario==2)++deadTails;
        if(scenario==4)CHECK(expectAccum[0]||expectAccum[1]||expectAccum[2]);
        ++goodTails;
    }
}
static float held[3];
static int boundMode;
static void releaseHuman(void){
    GscEntityLinkRequest q={0};
    const GscEntityLinkHost *host=G_Cod1EntityLinkHost();
    char err[256]={0};
    q.operation=GSC_ENTITY_UNLINK;q.child=tailRef;q.now_ms=level.time;
    memcpy(held,cod1PlayerLife->link.accumulated,12);
    boundMode=cod1PlayerLife->link.mode;
    CHECK(host->invoke(host->user,&q,err,sizeof(err),context,&level));
    CHECK(!G_Cod1EntityLinkPlayerBound(&tailRef)&&cod1PlayerLife->link.mode==boundMode);
    comparePlayer(held,cod1PlayerLife->link.accumulated);
}
static void afterDetach(gentity_t *e){
    CHECK(level.time==17050);
    playerPhase=3;published=packed=errors=0;
    ClientEndFrame(e);
    CHECK(!errors&&!published&&packed==1&&cod1PlayerLife->link.mode==(boundMode?boundMode-1:0));
    comparePlayer(held,cod1PlayerLife->link.accumulated);
    ++detachTails;playerPhase=0;level.maxclients=0;
}
static void reportPlayer(void){
    printf("player spawn=%u committed=%u dead=%u noclip=%u rejected=%u detached=%u preCopy=%u\n",
        spawnTails,goodTails,deadTails,skipTails,rejectedTails,detachTails,preCopy);
    CHECK(spawnTails==16&&goodTails==8&&deadTails==2&&skipTails==2&&rejectedTails==6&&detachTails==16&&preCopy==12);
}
