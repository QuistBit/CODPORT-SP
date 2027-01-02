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
 default:
  /* V59 can back an edge hit up by one mesh epsilon. */
  r->fraction=-6.60936848e-6f;r->contents=1;r->entityNum=ENTITYNUM_WORLD;
  r->plane.normal[0]=-.283865809f;r->plane.normal[1]=.210100949f;r->plane.normal[2]=.935562849f;
  r->endpos[2]=270.235291f;
  switch(fault){
  case 18:break;
  case 19:r->fraction=nextafterf(-.00001f,-1.f);break;
  case 20:r->fraction=-INFINITY;break;
  case 21:r->contents=0;break;
  case 22:r->allsolid=1;break;
  case 23:r->entityNum=ENTITYNUM_NONE;break;
  case 24:r->entityNum=CAR;break;
  case 25:r->entityNum=0;break;
  case 26:memset(r->plane.normal,0,12);break;
  case 27:r->plane.dist=NAN;break;
  case 28:r->endpos[1]=NAN;break;
  case 29:r->plane.normal[0]=INFINITY;break;
  default:abort();
  }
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
static int wall,wallHit,gunStep,badGun,stageGun,gunNotes,onTarget,tagsRead;
static char order[32];
static void stage(char ch){
 assert(gunStep+1<sizeof(order));order[gunStep++]=ch;order[gunStep]=0;
 if(stageGun!=gunStep)return;
 switch(badGun){
 case 1:g_entities[0].r.currentOrigin[0]++;break;
 case 2:g_clients[0].ps.cod1EyeHeight++;break;
 case 3:g_clients[0].ps.viewangles[1]++;break;
 case 4:g_clients[0].pers.cmd.buttons^=BUTTON_ATTACK;break;
 case 5:cod1PlayerBinding[0]++;break;
 case 6:row.driver.generation++;break;
 case 7:g_entities[CAR].r.ownerNum=ENTITYNUM_NONE;break;
 case 8:g_clients[0].ps.leanf=NAN;break;
 case 9:gscVehicleCancelled=1;break;
 }
}
static int note(void*ctx,const GscEntityRef*owner,const char*name){
 assert(ctx==&row&&GscVehicleRef(owner,&row.owner));
 if(!strcmp(name,"turret_fire")){
  assert(!row.record.targetActive&&row.record.fireTime<=0&&row.record.targetEntity==2047);
  assert(!row.target.epoch&&!row.record.values190[4]);
  stage('F');gunNotes++;
 }else{
  assert(!strcmp(name,"turret_on_target")&&row.record.targetActive);
  stage('T');onTarget++;
 }
 return 1;
}
static int GscVehicleTagPoint(GscVehicleMethodLease*l,unsigned tag,float point[3]){
 assert(l->row==&row&&(tag==C1VT14_FLASH||tag==C1VT14_BARREL));
 if(row.record.tags[tag]<0)return 0;
 point[0]=tag==C1VT14_FLASH?170:10;point[1]=0;point[2]=60;
 stage(tag==C1VT14_FLASH?'M':'B');tagsRead++;
 return 1;
}
int trap_Cod1SpatialPointTrace(const cod1SpatialTraceQuery_t*q,trace_t*r){
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->passEntity[0]==CAR&&q->passEntity[1]==ENTITYNUM_NONE&&q->contentsMask==0x810211);
 assert(q->start[0]==10&&q->start[2]==60&&q->end[0]==170&&q->end[2]==60);
 stage('P');
 r->fraction=wall?.5f:1;r->entityNum=wall?ENTITYNUM_WORLD:ENTITYNUM_NONE;
 memcpy(r->endpos,q->end,12);
 if(badGun==10)r->fraction=NAN;
 if(badGun==11)((cod1SpatialTraceQuery_t*)q)->end[2]++;
 if(badGun==12)r->entityNum=CAR,r->fraction=.1f;
 return badGun==13?0:COD1_SPATIAL_OK;
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*r){
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(q->mask==0x280e091&&!q->owner&&q->suppressedEntity==ENTITYNUM_NONE);
 for(int i=0;i<20;i++)assert(q->priorities[i]==(i==0?1:i<18?3:0));
 assert(!wall&&q->start[0]==0&&q->start[1]==0&&q->start[2]==60);
 assert(!memcmp(q->end,row.record.values190,12));
 if(!g_clients[0].ps.viewangles[1])assert(q->end[0]==10240&&q->end[1]==0&&q->end[2]==60);
 stage('L');
 r->version=COD1_LOCATION_TRACE_VERSION;r->bytes=sizeof(*r);
 r->trace.fraction=wallHit?.125f:1;r->trace.entityNum=wallHit?ENTITYNUM_WORLD:ENTITYNUM_NONE;
 for(int i=0;i<3;i++)r->trace.endpos[i]=q->start[i]+(q->end[i]-q->start[i])*r->trace.fraction;
 if(badGun==14)r->trace.endpos[1]=NAN;
 if(badGun==15)r->version++;
 if(badGun==16)((cod1LocationTraceRequest_t*)q)->priorities[2]++;
 if(badGun==17)r->trace.fraction=-.01f;
 if(badGun==18)r->bytes--;
 return badGun==19?0:COD1_SPATIAL_OK;
}
int trap_Cod1SpatialPointSight(const cod1SpatialTraceQuery_t*q,int previous,int*result){abort();return 0;}
@GUN@
static int shoot(void){
 GscVehicleMethodRequest request={0};
 GscVehicleMethodLease l={0};
 GscVehicleDriveLease drive={0};
 l.row=&row;l.expected=row;l.time=level.time;l.health=120;l.current=testCurrent;
 l.input=&request;l.q=request;l.context=&row;l.epoch=51;
 drive.frame=&l;gunStep=tagsRead=gunNotes=onTarget=0;order[0]=0;
 row.record.aimCorrection=0;l.expected=row;
 return GscVehicleDriverWeapon(&drive,note,&row)&&GscVehicleAimFrame(&drive,note,&row);
}
static void gun(void){
 C1V14Definition *d=gscVehicleBank.definitions;
 prepare();wall=0;wallHit=1;
 row.record.tags[C1VT14_FLASH]=5;row.record.tags[C1VT14_BARREL]=6;row.weaponItem=1;
 row.target=man;row.record.targetEntity=0;row.record.targetActive=1;row.record.values190[4]=64;
 g_clients[0].pers.cmd.buttons=BUTTON_ATTACK;
 d->turretVertSpanUp=d->turretVertSpanDown=70;d->turretHorizSpanLeft=d->turretHorizSpanRight=180;
 d->turretRotRate=120;
}
static void gunTest(void){
 GscVehicleDriverSample sample={0};
 float eye[3],farPoint[3],before[3],second[3];
 uint32_t mx,other;
 gun();row.record.fireTime=51;
 assert(shoot()&&row.record.fireTime==1&&!strcmp(order,"MBPLBT")&&!gunNotes);
 assert(shoot()&&row.record.fireTime==-49&&!strcmp(order,"MBPLBT")&&!gunNotes);
 assert(shoot()&&!strcmp(order,"FMBPLBT")&&gunNotes==1&&onTarget==1);
 assert(row.record.values190[0]==1280&&!row.record.aimCorrection);
 wall=1;assert(shoot()&&!strcmp(order,"FMBPBT")&&row.record.aimCorrection);
 assert(row.record.values190[0]==10240);
 wall=wallHit=0;g_clients[0].pers.cmd.buttons=0;
 assert(shoot()&&!strcmp(order,"MBPLBT")&&!row.record.aimCorrection&&row.record.values190[0]==10240);
 g_clients[0].ps.viewangles[1]=85;
 assert(shoot()&&!onTarget&&row.gunAngles[1]>5.99f&&row.gunAngles[1]<=6.01f);
 gun();g_clients[0].ps.viewangles[1]=85;row.driverFollow=1;
 assert(shoot()&&onTarget==1&&fabs(row.gunAngles[1])<.01);
 gun();row.driverBlocked=1;row.record.fireTime=33;
 assert(shoot()&&!gunStep&&!row.record.targetActive&&!row.target.epoch&&row.record.fireTime==33);
 gun();row.weaponItem=0;assert(shoot()&&!gunStep&&!row.record.targetActive);
 gun();row.record.tags[C1VT14_FLASH]=-1;assert(!shoot()&&!strcmp(order,"F"));
 gun();row.record.tags[C1VT14_BARREL]=-1;assert(!shoot()&&!strcmp(order,"FM"));
 for(stageGun=1;stageGun<=7;stageGun++)for(badGun=1;badGun<=9;badGun++){
  gun();assert(!shoot()&&gunStep==stageGun);
 }
 for(badGun=10;badGun<=19;badGun++){gun();assert(!shoot()&&gunStep==(badGun<=13?4:5));}
 badGun=0;
 gun();row.driver=(GscEntityRef){0};row.driverLife=row.driverBinding=0;
 g_entities[CAR].r.ownerNum=g_entities[0].r.ownerNum=ENTITYNUM_NONE;
 assert(shoot()&&!gunStep&&!row.target.epoch&&!row.record.targetActive&&row.record.targetEntity==2047);
 gun();g_clients[0].ps.stats[STAT_COD1_EDGES]|=COD1_LEAN_ACTIVE;
 g_clients[0].ps.leanf=1;g_clients[0].ps.viewangles[1]=90;
 assert(GscVehicleDriverSampleRead(&row,&sample)&&GscVehicleGunRay(&sample,eye,farPoint));
 assert(fabs(eye[0]-19.225)<.001&&fabs(eye[1])<.001&&fabs(eye[2]-54.487)<.001);
 assert(fabs(farPoint[1]-10240)<.001&&fabs(farPoint[0]-eye[0])<.001&&farPoint[2]==eye[2]);
 __asm stmxcsr mx
 other=(mx&~0x6000)|0x6000;
 __asm ldmxcsr other
 assert(GscVehicleGunRay(&sample,before,second));
 __asm stmxcsr other
 __asm ldmxcsr mx
 assert((other&0x6000)==0x6000&&!memcmp(before,eye,12)&&!memcmp(second,farPoint,12));
 sample.lean=1.1f;assert(!GscVehicleGunRay(&sample,eye,farPoint));
 puts("PASS gun event order, cooldown, dual traces, yaw modes, lean, empty seat and 73 interrupted gun operations");
}
int main(void){
 gunTest();prepare();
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
 cut=1;fault=18;prepare();
 assert(tick()&&probes==2&&row.record.origin[0]>0);
 for(cut=1;cut<=2;cut++)for(fault=19;fault<=29;fault++){
  C1V14Record before;
  prepare();before=row.record;
  assert(!tick()&&probes==cut&&!memcmp(&before,&row.record,sizeof(before)));
 }
 puts("PASS driver movement, signed terrain contacts and 56 interrupted movement traces");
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
    frames = read("gsc_host/g_cod1_vehicle_frame.inc")
    gun = span(frames, '#include "../bg_cod1_vehicle_aim14.h"', 'static int GscVehicleFrameOne(')
    gun = gun.replace('../bg_cod1_vehicle_aim14.h', 'bg_cod1_vehicle_aim14.h')
    gun = gun.replace('"g_cod1_vehicle_driver_weapon.inc"', '"gsc_host/g_cod1_vehicle_driver_weapon.inc"')
    lease = span(methods, "typedef struct {", '#include "../bg_cod1_vehicle_ground14.h"')
    path = (ROOT / "src/game/g_cod1_vehicle_nodes.h").read_text(encoding="utf-8")
    return "\n".join((
        link, span(original, "static void init(void)", "static void trial("),
        HOST.replace("@ROW@", row).replace("@LEASE@", lease)
            .replace("@PATH@", span(path, "typedef struct {", "int G_Cod1VehiclePathCopy(")),
        CHECK.replace("@GUN@", gun),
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
