#define trap_Cod1PathWorldSight test_sight
#define G_Printf test_print
#include "entity.inc"
#include "pair.inc"
extern int mode;
void open_world(void);
static cod1ActorLease_t player,actor;
static GscEntityRef slot;
static int traces,warnings,retiring;
static cod1SentientRecord_t*x,*y;
static cod1ActorRecord_t*a;
static unsigned stored[2][3];
int current_player(GscEntityRef*out){
    if(!G_Cod1PlayerSentientCurrent(&player.entity,player.serial))return 0;
    *out=player.entity;return 1;
}
unsigned peek_chain(void){return cod1Sentients[player.sentientIndex].node0044;}
void QDECL test_print(const char*fmt,...){
    assert(strstr(fmt,"cantAttackFromCover")!=NULL);warnings++;
}
void perturb(int k){
    if(k==258)ActorRetireEntity(&actor.entity);
    if(k==260)g_entities[0].r.currentOrigin[1]+=1;
    if(k==261)x->enemy=(GscEntityRef){0};
}
int test_sight(const cod1SpatialTraceQuery_t*q,int*blocked){
    C1EnemyNodeQuery copy;
    assert(actorEnemyPair&&G_Cod1ActorEnemyNodeCurrent(&actorEnemyPair->query));
    copy=actorEnemyPair->query;
    assert(!G_Cod1ActorEnemyNodeCurrent(&copy) && !G_Cod1NodeEnemyPair(&copy).receipt);
    assert(!G_Cod1NodeEnemyPair(&actorEnemyPair->query).receipt);
    assert(q->contentsMask==0x820011 && q->passEntity[0]==ENTITYNUM_NONE && q->passEntity[1]==ENTITYNUM_NONE);
    ++traces;
    if(mode==262)return -1;
    if(mode==263)g_entities[144].r.currentOrigin[1]+=1;
    if(mode==264)G_Cod1NodeGraphStageClear();
    *blocked=q->end[0]!=-240;
    return COD1_SPATIAL_OK;
}
void begin_test(void){
    open_world();setup();
    G_InitGentity(g_entities+144);G_InitGentity(g_entities+144);G_InitGentity(g_entities+144);
    assert(G_Cod1EntityCapture(g_entities+144,&slot));
    assert(slot.slot==144 && slot.generation==3 && slot.epoch==77);
}
void bind_owner(void){
    level.previousTime=17000;level.time=17050;level.framenum=42;
    retiring=traces=warnings=0;
    player=connect_player(0);ClientBegin(0);
    assert(G_Cod1CompletedLocalPlayer()==g_entities);
    assert(G_Cod1ActorReserve(&slot,&actor,NULL,0));
    a=cod1Actors+actor.actorIndex;x=cod1Sentients+actor.sentientIndex;y=cod1Sentients+player.sentientIndex;
    assert(active()==2 && !a->nativeDataInitialized);
    a->nativeDataInitialized=mode!=249;
}
static void cache(int i,cod1SentientRecord_t*s,uint64_t graph,PointSample p){
    gentity_t*e=g_entities+s->owner.slot;
    e->r.currentOrigin[0]=p.x;e->r.currentOrigin[1]=0;e->r.currentOrigin[2]=0;
    s->nearestGraphReceipt=graph;
    stored[i][0]=s->observation54=p.slot;
    stored[i][1]=s->observation58=p.valid;
    stored[i][2]=s->observation59=p.fallback;
}
void prepare_owner(uint64_t graph){
    PairSample p=sample(mode);
    int flags=p.values[2];
    a->turretMount.currentStack[0]=p.gate[0];a->critical.stack[0]=p.gate[1];
    a->turretMount.currentTop=a->critical.top=1;
    a->turretMount.currentStack[1]=a->critical.stack[1]=9;
    x->rawGoal.node0040=p.gate[2]?2:0;
    a->turretMount.claimedNode40=p.gate[2];
    if(p.gate[3])x->enemy=(mode==245||mode==246)?slot:player.entity;
    if(mode==250)x->enemyKnown=0;
    if(mode==251)x->enemy.generation++;
    if(mode==252||mode==253){
        a->turretMount.currentStack[0]=a->critical.stack[0]=1;
        a->turretMount.claimedNode40=1;x->rawGoal.node0040=mode==252?2:0;
    }
    for(int i=0;i<4;i++){
        int digit=flags%3;flags/=3;
        a->suppressionPlanes[i].since=digit?0xfffffff0u+i:0;
        a->suppressionPlanes[i].friendly=digit==1?-1:0;
    }
    cache(0,x,mode==254?graph+1:graph,p.self);
    cache(1,y,graph,p.target);
}
static void verify(cod1SentientRecord_t*s,unsigned slot,unsigned valid,unsigned fallback){
    assert(s->observation54==slot && s->observation58==valid && s->observation59==fallback);
}
void trace_release(uint64_t graph){
    if(mode>=248){
        if(mode!=258)verify(x,stored[0][0],stored[0][1],stored[0][2]);
        verify(y,stored[1][0],stored[1][1],stored[1][2]);
    }
    assert(G_Cod1NodeRetiringChain(graph) && !retiring++);
    G_Cod1SentientGraphReleased(graph);
}
void check_owner(int k,uint64_t graph){
    PairSample p=sample(k);
    assert(!actorEnemyPair && G_Cod1PlayerSentientCurrent(&player.entity,player.serial));
    if(k<248){
        assert(ActorLeaseValid(&actor));
        assert(warnings==(p.gate[0]!=1&&p.gate[1]!=1));
        assert(traces==p.self.traces+p.target.traces);
        assert(x->nearestGraphReceipt==graph && y->nearestGraphReceipt==graph);
        verify(x,p.self.outSlot,p.self.outValid,p.self.outFallback);
        if(k!=245 && k!=246)verify(y,p.target.outSlot,p.target.outValid,p.target.outFallback);
        else verify(y,p.target.slot,p.target.valid,p.target.fallback);
        assert(x->rawGoal.node0040==(p.gate[2]?2:0));
    }else if(retiring){
        assert(!y->nearestGraphReceipt);
        verify(y,0,0,0);
        if(k!=258 && k!=254){assert(!x->nearestGraphReceipt);verify(x,0,0,0);}
        if(k==258)assert(!ActorLeaseValid(&actor));
    }else{
        if(k!=258)verify(x,stored[0][0],stored[0][1],stored[0][2]);
        else assert(!ActorLeaseValid(&actor));
        verify(y,stored[1][0],stored[1][1],stored[1][2]);
    }
    printf("observed %d %d %d\n",k,traces,warnings);
}
void close_player(void){
    assert(retiring==1 && !y->chainGraph && !y->nearestGraphReceipt);
    if(ActorLeaseValid(&actor)){
        if(mode!=254)assert(!x->nearestGraphReceipt);
        a->nativeDataInitialized=0;
        ActorRetireEntity(&slot);
    }
    ClientDisconnect(0);
    assert(!active());ActorPoolReset();
}
