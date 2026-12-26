"""Verify that ending a map retires only the live selection's dropped items."""
import argparse
from pathlib import Path
import subprocess
import tempfile

HOST = Path(__file__).resolve().parents[2] / "tools/source-revisions/campaign/src/game/gsc_host"
TEST = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_GSC_R216_GAMEPLAY_WIP 1
#define GSC_SESSION_ERROR_CAP 128
enum { MAX_GENTITIES=8,ET_ITEM=2 };
typedef struct { uint32_t slot,generation;uint64_t epoch; } GscEntityRef;
typedef struct { GscEntityRef ref;const char *classname;int broken; } C1DroppedRow;
typedef struct { int client,neverFree;struct {int bmodel;}r;struct{int eType;}s;
    const char *classname;uint32_t generation; }gentity_t;
typedef int GscSession;
typedef struct {GscSession*session;uint64_t id,epoch;} GscMapDropOwner;
static GscMapDropOwner gscMapDrops;
static struct {int dropSelected;}gscTestTurret;
static GscSession world,*gscTestSession;
static uint64_t gscTestId,gscTestMapEpoch,mapEpoch;
static int gscTestBusy,gscTestStopRequested,freed,ended,destroyed,refused,load;
static struct {
    uint64_t epoch,key;C1DroppedRow rows[MAX_GENTITIES];
    void *current,*user;int queue[4];
}cod1Drops;
static int cod1DropsStopping,cod1ActorByEntity[MAX_GENTITIES];
static struct {int cancelled,busy;}cod1DropCall,cod1DropPickup;
static gentity_t g_entities[MAX_GENTITIES];
static uint64_t G_Cod1EntityMapEpoch(void){return mapEpoch;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
    return r->epoch && r->epoch==mapEpoch && r->slot<MAX_GENTITIES &&
        r->generation==g_entities[r->slot].generation;
}
static int LiveItemRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static void DropActorReset(void){}
static void DropQuarantine(C1DroppedRow*r){r->broken=1;}
static void G_FreeEntity(gentity_t*e){
    assert(gscTestBusy && mapEpoch && !ended && !destroyed);
    assert(e==g_entities+1 && cod1DropsStopping);
    ++freed;++e->generation;
}
static void G_Printf(const char*line,...){
    if(strstr(line,"cleanup refused"))++refused;
    else if(strstr(line,"stopped before save load"))++load;
    else assert(0);
}
@ITEMS@
@OWNERS@
static void G_Cod1EntityMapEnd(void){
    assert(gscTestBusy && !gscMapDrops.session && !gscTestTurret.dropSelected);
    assert(!cod1Drops.key && !cod1DropsStopping);
    ++ended;mapEpoch=0;memset(&cod1Drops,0,sizeof(cod1Drops));
}
static void GscTestDrop(void){
    assert(gscTestBusy && ended && GscTestReleaseDrops());
    if(gscTestSession){++destroyed;gscTestSession=NULL;}
}
@ENTER@
static int GscTestHudReset(char*err,size_t n){return 1;}
@RESETS@
static struct {
    uint64_t epoch,session;
    int accepted,pending,departed;
    struct {unsigned graphBytes;struct {unsigned bytes;}player;}data;
}gscCarry;
@CARRY@
@BOUNDARY@
static void checkCarry(int live){
    assert(gscCarry.epoch==(live?gscTestMapEpoch:0) && gscCarry.session==(live?gscTestId:0));
    assert(gscCarry.accepted==live && gscCarry.pending==live && !gscCarry.departed);
    assert(gscCarry.data.graphBytes==live*32 && gscCarry.data.player.bytes==live*16);
}
static void start(int turret){
    int i;
    world=1;gscTestSession=&world;gscTestBusy=gscTestStopRequested=0;
    freed=ended=destroyed=refused=load=0;
    memset(g_entities,0,sizeof(g_entities));memset(&cod1Drops,0,sizeof(cod1Drops));
    memset(&gscMapDrops,0,sizeof(gscMapDrops));memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));
    cod1Drops.key=gscTestId=UINT64_C(0x100000035);
    mapEpoch=cod1Drops.epoch=gscTestMapEpoch=UINT64_C(0x200000017);
    gscCarry.epoch=gscTestMapEpoch;gscCarry.session=gscTestId;
    gscCarry.accepted=gscCarry.pending=1;gscCarry.departed=0;
    gscCarry.data.graphBytes=32;gscCarry.data.player.bytes=16;
    gscTestTurret.dropSelected=turret;
    if(!turret)gscMapDrops=(GscMapDropOwner){gscTestSession,gscTestId,gscTestMapEpoch};
    for(i=1;i<=2;++i){
        g_entities[i].generation=i;g_entities[i].s.eType=ET_ITEM;
        cod1Drops.rows[i].ref=(GscEntityRef){i,1,mapEpoch};
        cod1Drops.rows[i].classname=g_entities[i].classname="weapon";
    }
}
int main(void){
    int turret,restore,i;
    for(turret=0;turret<2;turret++)for(restore=0;restore<2;restore++){
        start(turret);
        if(restore)G_Cod1GscTestBeforeLoad();else G_Cod1GscTestShutdown();
        assert(freed==1 && g_entities[2].generation==2 && ended==1 && destroyed==1);
        assert(!gscTestBusy && !refused && load==restore);checkCarry(0);
        G_Cod1GscTestShutdown();
        assert(freed==1 && ended==2 && destroyed==1 && !refused);checkCarry(0);
    }
    for(i=0;i<8;i++){
        start(0);
        switch(i){
        case 0:gscMapDrops.id--;break;
        case 1:gscMapDrops.epoch--;break;
        case 2:mapEpoch++;break;
        case 3:gscTestTurret.dropSelected=1;break;
        case 4:cod1Drops.key++;break;
        case 5:cod1ActorByEntity[1]=1;break;
        case 6:g_entities[1].neverFree=1;break;
        case 7:gscTestSession=NULL;break;
        }
        G_Cod1GscTestShutdown();
        assert(!gscTestBusy && !freed && !ended && !destroyed && refused==1);
        assert(gscMapDrops.session==&world && mapEpoch);checkCarry(1);
    }
    start(0);gscTestBusy=1;G_Cod1GscTestShutdown();
    assert(gscTestStopRequested && !freed && !ended && !destroyed && gscMapDrops.session==&world);
    checkCarry(1);
    puts("PASS carry state retires after accepted shutdown and survives a rejected drop stop");
    puts("PASS map and turret drops, shutdown and before-load, repeated end, stale owners and active callbacks");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    src = (HOST / "g_cod1_gsc_test.c").read_text(encoding="utf-8")
    drops = (HOST / "g_cod1_dropped_item.inc").read_text(encoding="utf-8")
    source = (Path(__file__).resolve().parents[2] / "src/game/gsc_host/g_cod1_campaign_transfer_host.inc").read_text(encoding="utf-8")
    carry = source[source.index("static void GscCarryRetire("):source.index("static int GscCarryCurrent(")]
    items = drops[drops.index("int G_Cod1DroppedItemsStop("):]
    owners = src[src.index("static int GscMapDropStop(void){"):src.index("/* Actor script drops and player death")]
    enter = src[src.index("static int GscTestEnter( void ) {"):src.index("static void GscTestCheckCompleted( void ) {")]
    pos = src.index("static void GscTestMapEnd(int beforeLoad){")
    boundary = src[pos:src.index("#else\n/* Avoid an empty translation unit", pos)]
    resets = " ".join("static void " + name + "(void){}" for name in (
        "G_Cod1GscCampaignRetire47 G_Cod1PlayerNativeReset GscTestPrecacheStringReset GscTestTagFxReset "
        "GscTestSaveReset GscTurretPrecacheReset GscTestItemReset GscTestAmbientReset GscTestDebugLineReset "
        "GscTestDebugTextReset GscTestShellshockReset GscTestCvarReset GscTestFxReset GscLoopDeliveryReset "
        "GscTestQuakeReset GscTestBlastEventsReset GscTestMissionReset GscTestObjectiveReset").split())
    fixture = (TEST.replace("@ITEMS@", items).replace("@OWNERS@", owners).replace("@ENTER@", enter)
               .replace("@RESETS@", resets).replace("@CARRY@", carry).replace("@BOUNDARY@", boundary))
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "cleanup.c").write_text(fixture, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", *flags,
                        "cleanup.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cleanup.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
