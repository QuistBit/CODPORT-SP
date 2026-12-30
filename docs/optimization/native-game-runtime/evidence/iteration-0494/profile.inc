/* Replay E0478 selection inputs separately from the VM/model cases.
 * Slots 192..255 avoid this port's reserved client indices. */
static gclient_t observer;
static const GscEntityRef playerRef={77,0,9};
static const struct {
 unsigned cap,chosen,scores;
 uint64_t holes;
 unsigned player[3],pos[64][3],score[64];
} profiles[]={
#include "profiles.inc"
};
static void PoolProfiles(void){
 unsigned i,j,seen=0;
 C1MapBodyChoice result;
 GscEntityRef stale=playerRef;
 assert(!cod1MapTrees.retained&&cod1MapTrees.ready&&!cod1MapTrees.closing);
 level.num_entities=256;
 ++stale.generation;
 assert(!BodyMapSelect(1,&stale,&result));
 assert(!BodyMapSelect(0,&playerRef,&result)&&!BodyMapSelect(65,&playerRef,&result));
 for(i=0;i<10;i++){
    memcpy(g_entities[0].r.currentOrigin,profiles[i].player,12);
    for(j=0;j<profiles[i].cap;j++){
        unsigned slot=192+j;
        C1GARecord*r=cod1MapTrees.body+j;
        gentity_t*e=g_entities+slot;
        assert(!e->inuse&&!r->used&&!cod1MapTrees.bodyByEntity[slot]);
        if(profiles[i].holes&(1ull<<j))continue;
        cod1EntityGeneration[slot]=4;
        e->inuse=qtrue;e->s.number=slot;
        memcpy(e->r.currentOrigin,profiles[i].pos[j],12);
        r->used=1;r->lease.entity=(GscEntityRef){77,slot,4};
        cod1MapTrees.bodyByEntity[slot]=(unsigned char)(j+1);
        if(j<profiles[i].scores){
            float score;
            assert(C1BodyDistance(g_entities[0].r.currentOrigin,e->r.currentOrigin,&score));
            assert(!memcmp(&score,profiles[i].score+j,4));
            seen++;
        }
    }
    assert(BodyMapSelect(profiles[i].cap,&playerRef,&result)&&result.index==profiles[i].chosen);
    if(!profiles[i].holes)assert(result.retained&&result.previous.slot==192+result.index);
    else assert(!result.previous.epoch&&!result.retained);
    cod1EntityGeneration[192]++;
    assert(!BodyMapSelect(profiles[i].cap,&playerRef,&result));
    for(j=0;j<profiles[i].cap;j++){
        unsigned slot=192+j;
        memset(g_entities+slot,0,sizeof(g_entities[slot]));cod1EntityGeneration[slot]=0;
        cod1MapTrees.bodyByEntity[slot]=0;
        memset(cod1MapTrees.body+j,0,sizeof(cod1MapTrees.body[j]));
    }
 }
 assert(seen==85);
 printf("selection profiles=10 scores=%u stale=10 limits=2\n",seen);
 level.num_entities=145;VectorClear(g_entities[0].r.currentOrigin);
}
static void CheckRow(int state){
 C1MapBodyChoice one,all;
 int member=BodyMemberAt(0,&lease.entity);
 assert(cod1MapTrees.other[1].live==10&&cod1MapTrees.body->used&&cod1MapTrees.body->nodes);
 assert(cod1MapTrees.body->notify->ownerIdentity&&cod1MapTrees.retained==1);
 if(state==1){
    assert(member&&!cod1MapTrees.closed[0]);
    assert(BodyMapSelect(1,&playerRef,&one)&&one.index==0&&one.retained&&ActorRefEqual(&one.previous,&lease.entity));
    assert(BodyMapSelect(64,&playerRef,&all)&&all.index==1&&!all.previous.epoch&&!all.retained);
 }else if(state==2){
    assert(member&&cod1MapTrees.closed[0]&&!BodyMapSelect(64,&playerRef,&all));
 }else{
    assert(!member&&cod1MapTrees.closed[0]&&cod1MapTrees.detached[0]);
    assert(BodyMapSelect(64,&playerRef,&all)&&!all.index&&!all.previous.epoch&&all.retained);
 }
}
