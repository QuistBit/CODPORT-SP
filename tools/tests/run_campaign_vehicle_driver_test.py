"""Verify driver movement through real player attachment and the GAME capsule adapter."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_player_link_test import ROOT, GAME, source as player_source, span

HOST = r"""
#include "bg_cod1_vehicle_frame14.h"
@PATH@
#define G_Cod1VehiclePathCurrent(a,b) 0
@ROW@
static GscVehicleRow row;
static struct {C1V14Definition definitions[32];unsigned count;} gscVehicleBank;
static int probes,fault,cut;
static int testCurrent(void*ctx){return ctx==&row;}
static int GscVehiclePreparedAtHealth(GscVehicleRow*r,int hp){
 return r==&row&&G_Cod1EntitySameAllocation(&r->owner)&&hp==120&&
        GscVehicleDriverCurrent(r,g_entities+r->owner.slot);
}
static uint64_t gscVehicleBankEpoch=51;
static int gscVehicleBusy=1,gscVehicleCancelled;
static int G_Cod1PlayerLifetimeRead(const GscEntityRef*q,cod1PlayerLifetime_t*out){
 C1PlayerLife*r=Cod1PlayerLifeCompleted(q);
 if(!r)return 0;*out=r->receipt;return 1;
}
@LEASE@
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*q,trace_t*r){
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->mins[0]==-75&&q->maxs[1]==75&&q->maxs[2]==150&&!q->mins[2]);
 assert(q->passEntity[0]==CAR&&q->passEntity[1]==ENTITYNUM_NONE&&q->contentsMask==0x810211);
 if((++probes)%2){
  r->fraction=.5f;r->entityNum=ENTITYNUM_WORLD;r->plane.normal[2]=1;
  memcpy(r->endpos,q->start,12);r->endpos[2]=0;
 }else{
  r->fraction=1;r->entityNum=ENTITYNUM_NONE;memcpy(r->endpos,q->end,12);
 }
 if(probes==cut)switch(fault){
 case 1:return 0;
 case 2:((cod1SpatialTraceQuery_t*)q)->mins[1]++;break;
 case 3:level.time++;break;
 case 4:g_clients[0].pers.cmd.forwardmove=1;break;
 case 5:cod1PlayerLife[0].receipt.completion++;break;
 case 6:cod1LinkTags[0].model.revision++;break;
 case 7:cod1LinkTags[0].index++;break;
 case 8:cod1EntityLinks[0].local[10]=1;break;
 case 9:g_entities[0].r.ownerNum=ENTITYNUM_NONE;break;
 case 10:g_entities[CAR].r.ownerNum=ENTITYNUM_NONE;break;
 case 11:g_clients[0].ps.viewangles[1]++;break;
 case 12:r->endpos[0]=NAN;break;
 case 13:r->entityNum=MAX_GENTITIES;break;
 case 14:g_entities[0].health=0;break;
 case 15:cod1PlayerBinding[0]++;break;
 case 16:cod1LinkTags[0].name[0]='x';break;
 case 17:gscVehicleCancelled=1;break;
 }
 return COD1_SPATIAL_OK;
}
#include "gsc_host/g_cod1_vehicle_driver.inc"
"""
CHECK = r"""
static void prepare(void){
 int children[2]={2047,2047};float zero[3]={0};
 C1V14Definition *d=gscVehicleBank.definitions;
 GscEntityLinkRequest q={0};
 init();memset(&row,0,sizeof(row));probes=0;gscVehicleCancelled=0;
 row.serial=37;row.mode=2;row.owner=car;row.driver=man;row.driverLife=42;
 row.topology.topologySerial=6;row.treeRevision=4;
 g_entities[CAR].r.ownerNum=0;g_entities[0].r.ownerNum=CAR;
 g_entities[CAR].clipmask=0x810211;
 assert(C1V14_RecordInit(CAR,0,zero,zero,children,&row.record));
 row.record.tags[C1VT14_PLAYER]=14;
 gscVehicleBank.count=1;d->type=1;d->maxSpeed=264;d->accel=440;d->rotRate=60;d->rotAccel=100;
 q.operation=GSC_ENTITY_LINK_ATTACH;q.argc=4;q.child=man;q.parent=car;
 q.now_ms=level.time;q.explicit_offsets=1;strcpy(q.tag,"tag_player");
 assert(EntityLinkInvoke(NULL,&q,NULL,0,testCurrent,&row));
 row.driverBinding=GscVehicleSeatEdge(&row,&man);
 assert(row.driverBinding&&G_Cod1EntityLinkPlayerBound(&man));
 g_clients[0].pers.cmd.forwardmove=127;
}
static int tick(void){
 GscVehicleMethodRequest request={0};
 GscVehicleMethodLease l={0};
 C1V14Record next;C1VC14Result ev;
 l.row=&row;l.expected=row;l.time=level.time;l.health=120;l.current=testCurrent;
 l.input=&request;l.q=request;l.context=&row;l.epoch=51;
 if(!C1VF14_Frame(NULL,0,gscVehicleBank.definitions,&row.record,row.mode,0,row.currentSpeed,&next,&ev)||
    !GscVehicleDriveFrame(&l,&next,&ev))return 0;
 row.record=next;row.currentSpeed=ev.speed;
 return 1;
}
int main(void){
 prepare();
 for(int i=1;i<=16;i++){
  assert(tick()&&probes==2*i);
  /* On flat ground GAME still normalizes the clipped vector, then
   * multiplies by its old length. The stored inverse is binary32. */
  assert(fabs(row.currentSpeed-(i<12?22*i:264))<.0001);
  assert(row.currentSpeed==row.record.velocity[0]);
  assert(fabs(row.record.origin[0]-(i<=12?0.55*i*(i+1):85.8+13.2*(i-12)))<.001);
  level.time+=50;level.framenum++;
 }
 g_clients[0].pers.cmd.upmove=1;g_clients[0].ps.viewangles[1]=87;
 assert(tick()&&row.driverFollow&&row.record.angles[1]>2.99f&&row.record.angles[1]<3.01f);
 prepare();row.driverBlocked=1;
 assert(tick()&&!probes&&!row.driverFollow&&!row.currentSpeed);
 prepare();gscVehicleBank.definitions[0].type=4;
 assert(tick()&&!probes&&!row.currentSpeed);
 prepare();row.driverLife++;assert(!tick()&&!probes);
 for(cut=1;cut<=2;cut++)for(fault=1;fault<=17;fault++){
  C1V14Record before;
  prepare();before=row.record;
  assert(!tick()&&probes==cut&&!memcmp(&before,&row.record,sizeof(before)));
 }
 puts("PASS 17 driver frames, artillery, command lock and 34 interrupted movement traces");
 return 0;
}
"""


def source():
    def read(name):
        return (GAME / name).read_text(encoding="utf-8")

    original = player_source()
    link = original[:original.index("static int lookup(")]
    link = link.replace('"tag_test"', '"tag_player"')
    link = link.replace("m->topology=6;", "m->key.epoch=51;m->key.slot=CAR;m->key.generation=12;m->key.lease=37;m->topology=6;")
    vehicle = read("gsc_host/g_cod1_vehicle_host.inc")
    methods = read("gsc_host/g_cod1_vehicle_methods.inc")
    row = (span(vehicle, "typedef struct {", "/* BSP owners are allocated")
           + span(vehicle, "static int GscVehicleRef(const GscEntityRef*a,", "static GscVehicleRow*GscVehicleFind(")
           + span(vehicle, "static int GscVehicleDriverCurrent(", "static int GscVehicleWeaponReady("))
    lease = span(methods, "typedef struct {", '#include "../bg_cod1_vehicle_ground14.h"')
    path = (ROOT / "src/game/g_cod1_vehicle_nodes.h").read_text(encoding="utf-8")
    return "\n".join((
        link, span(original, "static void init(void)", "static void trial("),
        HOST.replace("@ROW@", row).replace("@LEASE@", lease)
            .replace("@PATH@", span(path, "typedef struct {", "int G_Cod1VehiclePathCopy(")),
        CHECK,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/I", GAME / "cod1_gsc", "/I", ROOT / "src/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
