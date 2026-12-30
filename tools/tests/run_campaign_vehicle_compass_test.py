"""Exercise campaign vehicle compass publication, SP snapshot and CGAME draw."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_player_link_test import ROOT, GAME

DRIVER = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_cod1_vehicle_compass14.h"
#include "cg_cod1_compass.h"
#ifndef SVF_NOCLIENT
#define SVF_NOCLIENT 1
#endif
#define C1V14_DEFINITIONS 32
typedef struct {uint64_t epoch;unsigned slot,generation;} Ref;
typedef struct {
    int committed,present,freeing,deleteAttempted;
    Ref owner,driver;
    struct {int onCompass,entity,definition;} record;
} GscVehicleRow;
typedef struct {
    entityState_t s;
    struct {int linked,ownerNum,svFlags;float currentOrigin[3],currentAngles[3];} r;
    int health;
} gentity_t, sharedEntity_t;
static gentity_t g_entities[96];
static struct {int spawning,restarted;} level;
static struct {unsigned count;struct {int type;} definitions[32];} gscVehicleBank;
static GscVehicleRow gscVehicles[32];
static int gscVehicleFramesSelected=1,gscVehicleBusy,draw=1,valid=1;
static uint64_t gscVehicleBankEpoch=77;
static int G_Cod1CompassEnabled(uint64_t e){return draw&&e==77;}
static uint64_t G_Cod1EntityMapEpoch(void){return 77;}
static int G_Cod1EntitySameAllocation(const Ref*r){return r->generation==5&&r->epoch==77;}
static int GscVehiclePrepared(GscVehicleRow*r){return valid;}
@GAME@
static struct {int serverId,snapshotCounter;struct {int snapshotCounter;}svEntities[96];} sv;
static sharedEntity_t *SV_GentityNum(int i){return g_entities+i;}
typedef struct {int hiddenTanks[32],tankCount;} snapshotEntityNumbers_t;
@SV@
typedef struct {int currentValid;entityState_t currentState;float lerpOrigin[3],lerpAngles[3];} centity_t;
static centity_t cg_entities[MAX_GENTITIES];
static struct {int gametype,cod1MapEntities;}cgs;
typedef struct {int numEntities,snapFlags;entityState_t entities[32];playerState_t ps;} Frame;
static Frame snapshot;
static struct {int time;float refdefViewAngles[3];Frame *snap;playerState_t predictedPlayerState;}cg;
static struct {int compassTank;C1VCM14_Marker tanks[32];int tankTime,tankServerCount;}codHud;
static struct {float value;}cg_hudCompassMaxRange={600},cg_hudCompassMinRange={0},
    cg_hudCompassMinRadius={0},cg_hudObjectiveMinAlpha={0.2f},cg_hudObjectiveMaxRange={1000};
typedef int refdef_t;
static int clears,renders,count;
static float mx,my,rot,opacity;
static void trap_R_ClearScene(void){clears++;}
static void CodHud_CompassPointerScene(refdef_t*r){*r=1;}
static void trap_R_RenderScene(const refdef_t*r){assert(*r==1);renders++;}
static void CodHud_CompassPointerQuad(int h,float x,float y,float size,float a,float alpha){
    assert(size==32&&h==7&&alpha>=0&&alpha<=1);
    mx=x;my=y;rot=a;opacity=alpha;count++;
}
@CG@
static void fill(int index,int id){
    GscVehicleRow*r=gscVehicles+index;
    gentity_t*e=g_entities+id;
    r->committed=r->present=r->record.onCompass=1;r->record.entity=id;
    r->owner=(Ref){77,id,5};e->r.ownerNum=ENTITYNUM_NONE;e->r.linked=1;e->health=30;
    e->s.eType=ET_GENERAL;e->s.density=COD1_VEHICLE_NET_MARKER;e->s.modelindex=5;
    e->s.effect2Time=5;e->s.effect3Time=77;e->s.number=id;
    e->r.currentOrigin[0]=100;e->r.currentOrigin[1]=0;e->r.currentAngles[YAW]=90;
    gscVehicleBank.count=1;gscVehicleBank.definitions[0].type=1;
}
static void publication(void){
    GscVehicleRow*r=gscVehicles+5;
    gentity_t*e=g_entities+7;
    fill(5,7);
    G_Cod1VehicleCompassFrame();assert(C1VCM14_Slot(&e->s)==5);
#define OMIT(a,v) do{int saved=(a);(a)=(v);G_Cod1VehicleCompassFrame();assert(C1VCM14_Slot(&e->s)<0); \
 (a)=saved;G_Cod1VehicleCompassFrame();assert(C1VCM14_Slot(&e->s)==5);}while(0)
    OMIT(draw,0);OMIT(valid,0);OMIT(gscVehicleBusy,1);OMIT(gscVehicleBankEpoch,76);
    OMIT(r->freeing,1);OMIT(r->deleteAttempted,1);OMIT(r->record.onCompass,0);OMIT(r->record.definition,-1);
    OMIT(gscVehicleBank.definitions[0].type,0);OMIT(gscVehicleBank.definitions[0].type,4);
    OMIT(e->health,0);OMIT(e->health,-1);OMIT(e->r.ownerNum,0);OMIT(r->driver.epoch,77);
    OMIT(r->record.entity,11);OMIT(gscVehicleBank.count,0);OMIT(level.restarted,1);
    OMIT(gscVehicleFramesSelected,0);OMIT(level.spawning,1);
    r->owner.generation++;e->s.otherEntityNum2=231;
    G_Cod1VehicleCompassFrame();assert(e->s.otherEntityNum2==231);
    r->owner.generation--;G_Cod1VehicleCompassFrame();assert(C1VCM14_Slot(&e->s)==5);
    e->s.effect2Time=0;assert(C1VCM14_Slot(&e->s)<0);e->s.effect2Time=5;
    e->s.otherEntityNum2=544;assert(C1VCM14_Slot(&e->s)<0);
}
static void transport(void){
    C1VCM14_Marker cache[32]={0};
    float eye[3]={10,-20,8},p[3]={10,-20,8};
    playerState_t ps={0};
    int i;
    for(i=0;i<65536;i++){
        uint32_t v=(uint32_t)i|((uint32_t)(65535-i)<<16);
        C1VCM14_Write(&ps,v);
        assert(ps.holdable[14]==(short)i&&ps.holdable[15]==(short)(65535-i));
        assert(C1VCM14_Read(&ps)==v);
    }
    for(i=-1000;i<=1000;i++){
        p[0]=eye[0]+i*0.5f;p[1]=eye[1]-i*0.5f;
        uint32_t w=C1VCM14_Pack(31,eye,p,-90);
        assert(C1VCM14_Unpack(cache,9,eye,w));
        assert(!cache[31].direction&&cache[31].yaw==-90);
        assert(cache[31].x==eye[0]+4*(((int)(0.5*i+0.5)+2)/4));
        assert(cache[31].y==eye[1]+4*(((int)(-0.5*i+0.5)+2)/4));
    }
    p[0]=eye[0]+4096;p[1]=eye[1]-2049;
    assert(C1VCM14_Unpack(cache,10,eye,C1VCM14_Pack(0,eye,p,180)));
    assert(cache[0].direction&&fabs(cache[0].x-0.896)<0.003&&fabs(cache[0].y+0.445)<0.002);
    assert(cache[0].yaw==-180);
    p[0]=eye[0]-4097;p[1]=eye[1]+2048;
    assert(C1VCM14_Unpack(cache,10,eye,C1VCM14_Pack(4,eye,p,270)));
    assert(cache[4].direction&&cache[4].x<0&&cache[4].y>0&&cache[4].yaw==-90);
    assert(!C1VCM14_Pack(32,eye,p,0)&&!C1VCM14_Pack(0,eye,p,NAN));
    assert(!C1VCM14_Unpack(cache,11,eye,0)&&!C1VCM14_Unpack(cache,11,eye,32));
}
static void render(int time,int n){
    int pre=clears;
    count=0;cg.time=time;CodHud_Tanks(0,2,100,100);
    assert(count==n&&renders==clears&&clears-pre==(n>0));
}
static void linked(void){
    snapshotEntityNumbers_t list={{7,21,50},3};
    float eye[3]={0};
    playerState_t *ps=&snapshot.ps;
    sv.serverId=21;sv.snapshotCounter=50;
    fill(5,7);fill(31,21);fill(0,50);G_Cod1VehicleCompassFrame();
    cg.snap=&snapshot;codHud.compassTank=7;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    sv.svEntities[21].snapshotCounter=50;
    SV_Cod1TankMarker(&list,ps,eye);assert((C1VCM14_Read(ps)&63)==5);
    render(2000,1);assert(fabs(mx-100)<.01&&fabs(my-85.41667)<.01&&rot==270&&opacity==1);
    g_entities[50].r.currentOrigin[0]=1700;
    SV_Cod1TankMarker(&list,ps,eye);assert(C1VCM14_Read(ps)&&(C1VCM14_Read(ps)&63)==0);
    render(2050,2);assert(codHud.tanks[0].direction);
    SV_Cod1TankMarker(&list,ps,eye);assert((C1VCM14_Read(ps)&63)==5);
    sv.serverId++;SV_Cod1TankMarker(&list,ps,eye);assert((C1VCM14_Read(ps)&63)==5);
    g_entities[50].r.svFlags=SVF_NOCLIENT;g_entities[7].r.linked=0;
    SV_Cod1TankMarker(&list,ps,eye);assert(!C1VCM14_Read(ps));
    render(2800,2);render(2801,1);assert(opacity==0.6f&&fabs(my-12.5)<.01);
    render(2851,0);render(1900,0);
    snapshot.numEntities=1;snapshot.entities[0]=g_entities[21].s;
    cg_entities[21].currentValid=1;cg_entities[21].currentState=snapshot.entities[0];
    cg_entities[21].lerpOrigin[1]=300;
    cg_entities[21].lerpAngles[YAW]=45;cg.refdefViewAngles[YAW]=90;
    render(3000,1);assert(rot==45&&fabs(mx-56.25)<.01&&fabs(my-100)<.01);
    snapshot.snapFlags=SNAPFLAG_SERVERCOUNT;cg_entities[21].currentState.effect2Time++;render(3010,0);
    cg_entities[21].currentState.effect2Time--;render(3011,1);
    snapshot.numEntities=0;render(20,0);
    for(int i=0;i<32;i++)fill(i,40+i);
    G_Cod1VehicleCompassFrame();snapshot.numEntities=32;
    for(int i=0;i<32;i++){
        assert(C1VCM14_Slot(&g_entities[i+40].s)==i);
        snapshot.entities[i]=cg_entities[i+40].currentState=g_entities[i+40].s;cg_entities[i+40].currentValid=1;
    }
    render(500,32);cgs.cod1MapEntities=0;render(510,0);
}
int main(void){
    publication();transport();linked();
    puts("PASS 32 vehicle markers, 65536 signed pairs, 2001 offsets, PVS order, expiry, reuse and client geometry");
    return 0;
}
"""


def source():
    game = (GAME / "gsc_host/g_cod1_vehicle_host.inc").read_text(encoding="utf-8")
    sv = (ROOT / "src/server/sv_snapshot.c").read_text(encoding="utf-8")
    hud = (ROOT / "src/cgame/cg_cod1_hud.h").read_text(encoding="utf-8")
    msg = (GAME.parent / "qcommon/msg.c").read_text(encoding="utf-8")
    assert "MSG_WriteShort( msg, to->holdable[i]" in msg and "to->holdable[i] = MSG_ReadShort(" in msg
    assert "eNums->hiddenTanks[eNums->tankCount++]=e" in sv and "if(!portal&&" in sv
    assert "G_Cod1VehicleCompassFrame();" in (GAME / "g_main.c").read_text(encoding="utf-8")
    assert 'hud@objective_tank.tga' in hud and 'CodHud_Tanks(pointerYaw,size,centerX,centerY)' in hud

    def function(s, name):
        start = s.index(name)
        return s[start:s.index("\n}", start)+2]

    return (DRIVER.replace("@GAME@", function(game, "void G_Cod1VehicleCompassFrame("))
            .replace("@SV@", function(sv, "static void SV_Cod1TankMarker("))
            .replace("@CG@", "\n".join(function(hud, p) for p in
                                     ("static float CodHud_CompassRadius(", "static float CodHud_CompassMarkerAlpha(",
                                      "static void CodHud_Tanks("))))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/I", GAME, "/I", ROOT / "src/game",
                        "/I", ROOT / "src/cgame", "/I", ROOT / "src/qcommon", "test.c",
                        "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
