#include "shared_dobj_mounted_hook.inc"
/* Common engine syscalls are substituted at the module boundary. The
 * installed CGAME receives the historical endpoint, then calls its ordinary
 * pre-render entry. No renderer or visible actor submissions are required. */
static c1spObject_t preHistorical,preCurrent;
static c1spRow_t preSeed[2];
static c1spRead_t preRead;
static unsigned preReads,preQueries;

static int VisualCurrent(unsigned slot,c1spRead_t *q,c1spObject_t *o){
    if(slot!=preCurrent.key.slot)return 0;
    ++preQueries;*q=preRead;*o=preCurrent;return 1;
}
static int VisualRead(const c1spRead_t *q,c1spObject_t *o,c1spRow_t *rows,unsigned capacity){
    if(mockMounted){
        CHECK(q->slot==mockMounted->key.slot&&q->actorTick==mockMounted->actorTick);
        *o=*mockMounted;if(rows){CHECK(capacity==o->count);memcpy(rows,mockMountedRows,capacity*sizeof(*rows));}return 1;
    }
    if(!q->current){
        CHECK(q->message==10&&q->time==1000&&!rows&&!capacity);
        *o=preHistorical;return 1;
    }
    CHECK(q->session==preRead.session&&q->message==preRead.message&&q->actorTick==preCurrent.actorTick&&capacity==2&&rows);
    ++preReads;*o=preCurrent;memcpy(rows,preSeed,sizeof(preSeed));return 1;
}
static void VisualPrerender(void){
    snapshot_t *a=cg.activeSnapshots;
    entityState_t *actor=a->entities;
    cgspClockOwner_t *owner;
    unsigned i,readAtTransfer;
    cg.sharedDObjHost=1;cg_sharedDObj.integer=1;
    cg_sharedDObjCompare.integer=1;
    memset(actor,0,sizeof(*actor));
    actor->number=144;actor->eFlags=EF_NODRAW;actor->cod1TurretActorVersion=25;
    actor->cod1TurretActorGeneration=7;actor->cod1TurretActorTick=1000;actor->cod1TurretEpochLo=3;
    a->numEntities=1;a->serverTime=1000;
    cg.sharedDObjSnapshot[0].session=87;cg.sharedDObjSnapshot[0].message=10;
    preHistorical.abi=C1SP_ABI;preHistorical.key.slot=144;preHistorical.key.epoch=3;preHistorical.key.generation=7;
    preHistorical.key.tree=777;preHistorical.key.topology=9;preHistorical.clockTransfer=1;preHistorical.treeRevision=8;
    preHistorical.actorTick=1000;preHistorical.version=25;preHistorical.count=2;
    preCurrent=preHistorical;preCurrent.actorTick=1050;preCurrent.clockTransfer=2;preCurrent.treeRevision=9;
    preRead.abi=C1SP_ABI;preRead.slot=144;preRead.epoch=3;preRead.generation=7;
    preRead.actorTick=1050;preRead.time=1050;preRead.message=11;preRead.session=87;preRead.current=1;
    for(i=0;i<2;i++){
        c1spRow_t *row=preSeed+i;
        row->generation=i+1;row->ordinal=(uint16_t)i;
        row->parent=i?0:C1SP_NONE;row->firstChild=i?C1SP_NONE:1;row->nextSibling=C1SP_NONE;
        row->server.currentWeight=row->server.goalWeight=row->server.rate=1;
        row->client=row->server;row->client.phase=.25f;row->client.oldPhase=.375f;row->client.oldCycle=5;
    }
    preSeed[1].leaf=preSeed[1].loop=1;preSeed[1].frequency=1;
    CGSP_HostStep(1,125);
    CGSP_Receive(a,0);CGSP_UpdateSnapshotClocks(a);
    CHECK(cgspActors[144]&&cgspActors[144]->endpoint[0].object.actorTick==1000);
    owner=&cgspActors[144]->clock;
    CHECK(owner->valid==1&&owner->object.actorTick==1050&&owner->current.message==11);
    CHECK(owner->rows[1].client.phase==.375f&&owner->rows[1].client.oldPhase==.25f);
    CHECK(owner->rows[0].client.oldPhase==.375f&&owner->rows[0].client.oldCycle==5);
    CHECK(preReads==1&&preQueries==1&&cgspStats.steps==1&&cgspStats.frames==0);
    CGSP_UpdateSnapshotClocks(a);
    CHECK(preQueries==1&&owner->rows[1].client.phase==.375f);
    CGSP_HostStep(1,-1);CGSP_UpdateSnapshotClocks(a);
    CHECK(preQueries==1&&cgspStats.steps==1);
    a->numEntities=0;CGSP_HostStep(1,125);CGSP_UpdateSnapshotClocks(a);
    CHECK(preQueries==1&&owner->rows[1].client.phase==.375f);
    a->numEntities=1;CGSP_HostStep(1,125);CGSP_UpdateSnapshotClocks(a);
    CHECK(preReads==1&&owner->rows[1].client.phase==.5f&&cgspStats.skippedDraws==1);
    /* A real handoff copies six fields. In an unsynchronized root the
     * old phase/cycle survive both transfer and this genuine zero-time step. */
    preCurrent.actorTick=1100;preCurrent.clockTransfer++;preCurrent.treeRevision++;
    preRead.time=preRead.actorTick=1100;preRead.message++;
    preSeed[0].client.oldPhase=.8125f;preSeed[0].client.oldCycle=123;
    preSeed[1].client.phase=.75f;preSeed[1].client.cycle=9;
    CGSP_HostStep(1,0);CGSP_UpdateSnapshotClocks(a);readAtTransfer=preReads;
    CHECK(readAtTransfer==2&&owner->object.clockTransfer==3&&owner->current.message==12);
    CHECK(owner->rows[0].client.oldPhase==.375f&&owner->rows[0].client.oldCycle==5);
    CHECK(owner->rows[1].client.phase==.75f&&owner->rows[1].client.oldPhase==.75f&&owner->rows[1].client.oldCycle==9);
    CHECK(cgspStats.zeroSteps==1&&cgspStats.steps==3&&cgspStats.clockRefused==0&&cgspStats.frames==0);
    preRead.message++;preRead.time+=50;CGSP_HostStep(1,125);CGSP_UpdateSnapshotClocks(a);
    CHECK(preReads==readAtTransfer&&owner->current.message==13&&owner->rows[1].client.phase==.875f);
    CHECK(!memcmp(&preSeed[1].server,&owner->rows[1].server,sizeof(preSeed[1].server))&&preSeed[1].client.phase==.75f);
    printf("prerender_old_A=10 latest_B=11 hidden_steps=%u real_zero=%u skipped_draws=%u new_transfers=%u endpoint_samples=%u early_phase=.375 final_phase=.875\n",
           cgspStats.steps,cgspStats.zeroSteps,cgspStats.skippedDraws,preReads,cgspStats.endpoints);
    CGSP_Reset();cg.sharedDObjHost=0;cg_sharedDObj.integer=0;
}
