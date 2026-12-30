#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor.h"
#include "../qcommon/cod1_xanim_clock.h"
#include <assert.h>
void QDECL G_Error(const char *fmt,...) { (void)fmt; exit(2); }
#undef assert
#define assert(c) do { if(!(c)) { fprintf(stderr,"reserve:%d %s\n",__LINE__,#c); exit(1); } } while(0)
#define C1GA_COUNT 2078u
#include "reserve_bodies.inc"

static c1atl14Node_t nodes[C1GA_COUNT],original[C1GA_COUNT];
static C1GANotifyState notify;
static C1GANameEntry names[C1GA_COUNT];
static c1anm14Metadata_t metadata;
static const c1anm14Metadata_t *catalog[C1GA_COUNT];
static float frequency[C1GA_COUNT];
static c1agc14Step_t packet;
static unsigned order[C1GA_COUNT];
static C1GARecord *r=cod1GenericActors;
static C1ActorXAnim *o;
static const uint64_t frame=188;
static void SetUp(void) {
    unsigned i;
    for(i=0;i<C1GA_COUNT;i++) {
        order[i]=i;
        nodes[i].rate=1;
        notify.flags[i].cursor=-1;
    }
    cod1GenericDefinitions[0].children=C1GA_COUNT-1;
    assert(C1AGF14_Build(cod1GenericDefinitions,C1GA_COUNT,order,&cod1GenericTopology));
    r->nodes=nodes; r->notify=&notify; r->names=names;
    r->lease.entity.epoch=cod1GenericEpoch=77;
    r->lease.entity.generation=3; r->lease.serial=19;
    r->lease.kind=COD1_ACTOR_LEASE_ACTOR;
    r->lease.entity.slot=46;
    r->used=cod1NativeAnimEnabled=1;
    r->runtime=18; r->revision=1; r->catalog=43; r->tick=150;
    notify.ownerIdentity=29; cod1GenericReceipt=101;
    nodes[0].currentWeight=nodes[0].goalWeight=nodes[1].currentWeight=nodes[1].goalWeight=1;
    nodes[1].oldPhase=nodes[1].phase=.125f;
    nodes[5].oldPhase=nodes[5].phase=.75f;
    memcpy(original,nodes,sizeof(nodes));
    notify.flags[1].token=2; notify.flags[1].cursor=0;
    notify.generation[1]=notify.serial=42;
    assert(ActorGenericNameSet(r,1,"saved",5));
    metadata.magic=C1ANM14_MAGIC; metadata.count=2; metadata.authoredCount=1;
    metadata.frequency=frequency[1]=5.0f;
    metadata.notes[0].token=1; metadata.notes[0].phase=.1875f;
    metadata.notes[1].token=2; metadata.notes[1].phase=1;
    strcpy(metadata.payload[0],"test_marker"); strcpy(metadata.payload[1],"end");
    catalog[1]=&metadata;
    assert(C1AGM14_Valid(&metadata));
    o=ActorXAnimAcquire(r);
    assert(o && o->tree.live==2 && o->closureBaseValid && o->commandBaseValid);
    assert(C1XAnimPublish(&o->tree));
}
static void Step(unsigned resume,float phase) {
    c1XAnimTxn_t tx;
    assert(C1XAnimStart(&tx,&o->tree));
    assert(C1XAnimStep(&tx,catalog,frequency,.05f,1,1,&packet));
    assert(packet.resume==resume && packet.count==resume);
    assert(!ActorReserveClock(r,frame+1,&tx));
    assert(ActorReserveClock(r,frame,&tx));
    C1XAnimDiscard(&tx);
    assert(nodes[1].phase==phase && notify.flags[1].cursor==1);
    assert(C1XAnimGet(&o->tree,1)->client.phase==.125f);
    printf("partial=%u packets=%u phase=%.9g cursor=1\n",resume,packet.count,phase);
}
static void Reorder(void) {
    unsigned n;
    c1XAnimTxn_t tx;
    C1ActorXAnimCommand cmd={0};
    c1XAnimRow_t *row;
    assert(C1XAnimStart(&tx,&o->tree));
    assert(C1XAnimRemoveLeaf(&tx,1));
    for(n=2;n<26;n++) {
        row=C1XAnimEnsure(&tx,n,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
        assert(row);
        row->server.rate=1; row->server.currentWeight=1; row->server.phase=.5f;
        row->client.phase=.375f;
    }
    assert(ActorReserveClock(r,frame,&tx));
    C1XAnimDiscard(&tx);
    assert(!notify.nameCount && o->tree.live==25 && cod1ActorReserve.count==26);
    cmd.stage=r; cmd.source=r; cmd.owner=o; cmd.identity=o->identity; cmd.revision=r->revision;
    cmd.direct=1; cmd.target=2; strcpy(cmd.name,"temp");
    assert(C1XAnimStart(&cmd.tx,&o->tree));
    row=C1XAnimEdit(&cmd.tx,2); assert(row); row->flag.token=3;
    assert(ActorXAnimCommandGenerations(&cmd,2,1));
    assert(!ActorXAnimPublishCommand(&cmd));
    cmd.reserveFrame=frame;
    assert(ActorXAnimPublishCommand(&cmd));
    C1XAnimDiscard(&cmd.tx);
    assert(!strcmp(ActorGenericName(r,2),"temp") && notify.serial==43);
    assert(C1XAnimStart(&tx,&o->tree));
    assert(C1XAnimRemoveLeaf(&tx,5));
    assert(ActorReserveClock(r,frame,&tx));
    C1XAnimDiscard(&tx);
    assert(!C1XAnimGet(&o->tree,5) && nodes[5].phase==0);
}
int main(void) {
    c1XAnimHandle_t root,leaf,temp;
    c1XAnimTxn_t stale;
    c1XAnimRow_t saved;
    uint64_t pose,serial,revision;
    C1GARecord copy;
    SetUp();
    root=C1XAnimHandle(&o->tree,0);
    leaf=C1XAnimHandle(&o->tree,1);
    saved=*C1XAnimGet(&o->tree,1);
    copy=*r;
    assert(!ActorReserveBegin(&copy,o,frame) && !ActorReserveBegin(r,o,0));
    assert(!ActorReserveEnd(r,frame));
    assert(ActorReserveBegin(r,o,frame));
    assert(ActorReservePrivate(cod1ActorReserve.cells,1) && ActorReservePrivate(cod1ActorReserve.names,1));
    assert(!ActorReserveBegin(r,o,frame) && !ActorReserveEnd(&copy,frame));
    assert(!ActorReserveEnd(r,frame+1));
    ++r->lease.serial; assert(!ActorReserveEnd(r,frame)); --r->lease.serial;
    ++r->tick; assert(!ActorReserveEnd(r,frame)); --r->tick;
    ++cod1GenericReceipt; assert(!ActorReserveEnd(r,frame)); --cod1GenericReceipt;
    ++r->catalog; assert(!ActorReserveEnd(r,frame)); --r->catalog;
    ++r->runtime; assert(!ActorReserveEnd(r,frame)); --r->runtime;
    ++notify.ownerIdentity; assert(!ActorReserveEnd(r,frame)); --notify.ownerIdentity;
    assert(C1XAnimStart(&stale,&o->tree));
    Step(1,.1925f); Step(0,.375f);
    assert(!C1XAnimApply(&stale)); C1XAnimDiscard(&stale);
    Reorder();
    temp=C1XAnimHandle(&o->tree,2);
    pose=o->tree.serverPoseRevision; serial=o->tree.serial; revision=r->revision;
    notify.pending[2]=1;
    assert(!ActorReserveEnd(r,frame) && r->revision==revision && C1XAnimResolve(&o->tree,temp));
    notify.pending[2]=0;
    o->tree.serial=UINT64_MAX;
    assert(!ActorReserveEnd(r,frame) && r->revision==revision && o->tree.serverPoseRevision==pose);
    o->tree.serial=serial;
    assert(ActorReserveEnd(r,frame));
    assert(!ActorReserveEnd(r,frame) && !cod1ActorReserve.record);
    assert(!memcmp(nodes,original,sizeof(nodes)) && o->tree.live==2);
    assert(C1XAnimResolve(&o->tree,root) && !C1XAnimResolve(&o->tree,leaf) && !C1XAnimResolve(&o->tree,temp));
    assert(o->tree.serverPoseRevision==pose+1 && o->tree.serial==serial+1 && r->revision==revision+1);
    assert(r->revision==o->importedRevision && ActorXAnimAcquire(r)==o);
    assert(!memcmp(&saved.client,&C1XAnimGet(&o->tree,1)->client,sizeof(saved.client)));
    assert(C1XAnimGet(&o->tree,0)->firstChild==1 && C1XAnimGet(&o->tree,0)->lastChild==1);
    assert(notify.nameCount==1 && !strcmp(ActorGenericName(r,1),"saved") && notify.serial==43);
    assert(notify.flags[1].cursor==0 && notify.generation[1]==42 && !notify.generation[2]);
    printf("definitions=%u initial=2 peak=25 distinct=26 restored=%u cell_bytes=%zu names=1 serial=43\n",
           C1GA_COUNT,o->tree.live,sizeof(C1ActorReserveCell));
    assert(ActorReserveBegin(r,o,frame));
    assert(ActorReserveEnd(r,frame));
    assert(ActorReserveBegin(r,o,frame));
    {
        c1XAnimTxn_t tx;
        c1XAnimHandle_t before=C1XAnimHandle(&o->tree,1),during;
        c1XAnimRow_t *row;
        assert(C1XAnimStart(&tx,&o->tree));
        assert(C1XAnimRemoveLeaf(&tx,1));
        assert(ActorReserveClock(r,frame,&tx));
        C1XAnimDiscard(&tx);
        assert(C1XAnimStart(&tx,&o->tree));
        row=C1XAnimEnsure(&tx,1,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
        assert(row); row->server.rate=1;
        assert(ActorReserveClock(r,frame,&tx));
        C1XAnimDiscard(&tx);
        during=C1XAnimHandle(&o->tree,1);
        assert(C1XAnimResolve(&o->tree,during));
        assert(ActorReserveEnd(r,frame));
        assert(!C1XAnimResolve(&o->tree,before));
        assert(!C1XAnimResolve(&o->tree,during));
        assert(C1XAnimGet(&o->tree,1)->flag.cursor==0 && notify.generation[1]==42);
        puts("same ordinal recycled during scope: both retired handles invalid");
    }
    assert(ActorReserveBegin(r,o,frame));
    ActorXAnimRetire(0);
    assert(!cod1ActorReserve.record && !cod1ActorReserve.cells && !cod1ActorReserve.names);
    ++r->lease.serial; ++notify.ownerIdentity;
    o=ActorXAnimAcquire(r);
    assert(o && !ActorReserveEnd(r,frame) && !C1XAnimResolve(&o->tree,root));
    ActorXAnimRetire(0); ActorReserveClear();
    puts("PASS sparse reserve paired rollback / direct command / reentry / owner retirement");
    return 0;
}
