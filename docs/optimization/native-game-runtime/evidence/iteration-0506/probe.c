#include "entity.inc"
#include "extra.inc"
void open_world(void);
static cod1ActorLease_t player;
static unsigned serial;
int current_player(GscEntityRef*out){
    if(!G_Cod1PlayerSentientCurrent(&player.entity,player.serial))return 0;
    *out=player.entity;return 1;
}
unsigned peek_chain(void){
    return cod1Sentients[player.sentientIndex].node0044;
}
void late_owner(void){
    G_InitGentity(g_entities);
    assert(!G_Cod1PlayerSentientCurrent(&player.entity,player.serial));
}
void begin_test(void){
    open_world();setup();secondary();
    level.previousTime=17000;level.time=17050;level.framenum=42;
}
void bind_owner(void){
    cod1SentientRecord_t*x;
    level.time=17050;
    player=connect_player(serial++);ClientBegin(0);
    assert(G_Cod1CompletedLocalPlayer()==g_entities);
    x=cod1Sentients+player.sentientIndex;
    x->rawGoal.node0040=41;x->rawGoal.node004c=52;
    x->defaults.goalradius=12;x->defaults.goalradiusSquared=144;
}
void check_owner(int k,uint64_t receipt){
    cod1SentientRecord_t*x=cod1Sentients+player.sentientIndex;
    if(k==9){assert(!active()&&!x->chainGraph);return;}
    assert(G_Cod1PlayerSentientCurrent(&player.entity,player.serial));
    assert(x->chainGraph==(k<2?receipt:0));
    assert(x->rawGoal.node0040==41 && x->rawGoal.node004c==52);
    assert(x->defaults.goalradius==12 && x->defaults.goalradiusSquared==144);
}
void close_player(void){
    assert(!cod1Sentients[player.sentientIndex].chainGraph);
    ClientDisconnect(0);
    assert(!active());
}
