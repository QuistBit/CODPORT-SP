"""Exercise packet and client observations on the production script pose bank."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from run_campaign_server_queue_test import active, stage


TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#include "server.h"

server_t sv;
serverStatic_t svs;
static int serial, lines;
static char logLines[24][1024];

int Cvar_VariableIntegerValue(const char *name) {
    assert(!strcmp(name,"rt_serial"));
    return serial;
}
void QDECL Com_Printf(const char *fmt,...) {
    va_list ap;
    int n;
    assert(lines<24);
    va_start(ap,fmt);
    n=vsnprintf(logLines[lines],1024,fmt,ap);
    va_end(ap);
    assert(n>0 && n<1024);
    ++lines;
}
#include "src/server/sv_cod1_script_trace.inc"

typedef struct {entityState_t currentState;vec3_t lerpOrigin,lerpAngles;} centity_t;
typedef struct {int serverTime;} traceSnapshot;
static traceSnapshot snapshot;
static struct {traceSnapshot *snap;} cg;
static const char *CG_ConfigString(int index) {
    assert(index==CS_MODELS+8);
    return sv.configstrings[index];
}
#define CG_Printf Com_Printf
#include "src/cgame/cg_cod1_script_trace.inc"

static void present(const char *route,int sent,int handle,const c1spx14Pose_t *pose) {
    centity_t c={0};
    c.currentState=svs.snapshotEntities[0];
    CG_ScriptTrace(&c,route,sent,handle,pose);
    assert(!memcmp(&c.currentState,&svs.snapshotEntities[0],sizeof(c.currentState)));
}
static void has(int index,const char *s) {
    assert(index<lines && strstr(logLines[index],s));
}
int main(void) {
    static entityState_t bank[4];
    clientSnapshot_t f={0};
    entityState_t *s=bank,save,base;
    c1spx14Pose_t a={0},read;
    const int id=MAX_CLIENTS+7;
    sv.num_entities=id+1;sv.serverId=100;
    sv.configstrings[CS_MODELS+8]="xmodel/test_air";
    svs.snapshotEntities=bank;svs.numSnapshotEntities=4;svs.time=500;
    snapshot.serverTime=svs.time;cg.snap=&snapshot;
    f.first_entity=3;f.num_entities=2;
    s->number=id;s->eType=ET_GENERAL;s->modelindex=8;
    s->density=COD1_VEHICLE_NET_MARKER;
    s->angles2[0]=s->angles2[1]=s->angles2[2]=1;
    s->effect1Time=4;s->effect2Time=19;s->effect3Time=58;
    base=*s;
    a.epoch=((uint64_t)4<<32)|58;a.lease=155;a.generation=19;a.tick=svs.time;
    a.parts=1;a.count=2;strcpy(a.model[0],"test_air");
    a.node[1].ordinal=3;a.node[1].currentWeight=1;strcpy(a.node[1].clip,"test_spin");
    assert(C1SPX14_Write(s,&a));save=*s;
    assert(C1SPX14_Read(s,svs.time,&read));
    SV_ScriptSnapshotTrace(&f,12,370);
    present("pose",1,22,&read);
    assert(!lines);
    serial=7;CG_ScriptTraceReset(serial);
    SV_ScriptSnapshotTrace(&f,13,370);
    has(0,"stage=packet serial=7 tick=500 seq=13 entities=2 peak=2 bytes=370");
    has(1,"index=1 clusters=0 model=8 path=xmodel/test_air");
    has(1,"route=pose epoch=4.58 gen=19 parts=1 nodes=2 lease=0.155 clip=test_spin");
    present("pose",1,22,&read);
    has(2,"stage=client serial=7 tick=500");
    has(2,"clip=test_spin handle=22 submitted=1");
    present("pose",1,22,&read);
    SV_ScriptSnapshotTrace(&f,14,140);
    assert(lines==3&&!memcmp(s,&save,sizeof(save)));
    sv.svEntities[id].numClusters=1;
    SV_ScriptSnapshotTrace(&f,15,140);
    has(3,"clusters=1");
    present("pose-submit",0,22,&read);
    has(4,"route=pose-submit");has(4,"submitted=0");
    present("pose",1,32,&read);
    has(5,"handle=32 submitted=1");
    s->cod1TurretActorGenericCurrent[1]=-1;
    SV_ScriptSnapshotTrace(&f,16,130);
    has(6,"route=invalid-pose");
    *s=base;s->eFlags=EF_NODRAW;
    SV_ScriptSnapshotTrace(&f,17,115);
    has(7,"hidden=1 route=plain epoch=4.58 gen=19");
    s->effect2Time=20;
    SV_ScriptSnapshotTrace(&f,18,115);
    has(8,"gen=20");
    svs.time=1499;SV_ScriptSnapshotTrace(&f,19,115);
    assert(lines==9);
    svs.time=1500;SV_ScriptSnapshotTrace(&f,20,115);
    assert(lines==11);
    ++sv.serverId;SV_ScriptSnapshotTrace(&f,21,115);
    assert(lines==13);
    *s=base;s->density=COD1_SCRIPT_MODEL_NET_MARKER;
    s->effect1Time=s->effect2Time=s->effect3Time=0;
    a.tick=svs.time;a.generation=20;
    assert(C1SPX14_Write(s,&a));
    SV_ScriptSnapshotTrace(&f,22,115);
    has(13,"route=pose epoch=4.58 gen=20");
    CG_ScriptTraceReset(0);
    present("pose",1,22,&read);
    assert(lines==14);
    s->number=ENTITYNUM_WORLD;
    SV_ScriptSnapshotTrace(&f,23,140);
    CG_ScriptTraceReset(9);
    present("pose",1,22,&read);
    assert(lines==14);
    puts("PASS packet ring, clip, rejection, generation, hidden, server reset, client reset");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    cc = Path(shutil.which("cl.exe"))
    with tempfile.TemporaryDirectory(prefix="sp_script_trace_") as name:
        work = Path(name)
        stage(work)
        for header in ("game/bg_cod1_script_entity.h", "game/bg_cod1_script_pose.h",
                       "game/bg_cod1_script_trace.h", "server/sv_cod1_script_trace.inc",
                       "cgame/cg_cod1_script_trace.inc"):
            src = Path("src") / header
            dest = work / src
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(active(src), dest)
        (work / "test.c").write_bytes(TEST.encode("latin1"))
        if args.asan:
            dll = "clang_rt.asan_dynamic-i386.dll"
            shutil.copyfile(cc.parent / dll, work / dll)
        cmd = [str(cc), "/nologo", "/W3", "/we4013", "/wd4505", "/O2", "/MT", "/Gy",
               "/Oy-", "/fp:strict", "/std:c11", "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS",
               "/Isrc/server", *(["/fsanitize=address", "/Zi"] if args.asan else []),
               "test.c", "/Fe:test.exe", "/link", "/OPT:REF", "/stack:8388608"]
        subprocess.run(cmd, check=True, cwd=work, timeout=120)
        subprocess.run([str(work / "test.exe")], cwd=work, check=True, timeout=30)


if __name__ == "__main__":
    main()
