"""A melee trace and a sight query can share a head matrix in one tick."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
LOOK = ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_look_host.inc"
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
typedef struct {int actorIndex,serial;} Lease;
typedef struct {int valid,direction,tick; Lease lease;float origin[3],forward[3];} C1ActorEyeCache;
typedef struct {int valid,epoch,lease,tick;float origin[3],forward[3];} C1AMuzzle;
typedef struct {C1ActorEyeCache eye;C1AMuzzle flash;} C1ActorAction;
typedef struct {Lease lease;int now;struct {int epoch;}entity;} C1ALCall;
typedef int C1ActorPoseRead;
static C1ActorEyeCache cod1ActorEyes[2];
static C1AMuzzle cod1ActorMuzzles[2];
static int calls,fail;
static float axis[2];
static int ActorLookPrepareQuery(C1ALCall*c,int*r){return *r==1;}
static int ActorActionCurrent(C1ALCall*c,C1ActorAction*s,unsigned cell){return cell==1;}
static int ActorLookTagMatrix(C1ALCall*c,const char*name,float*m){
    ++calls;memset(m,0,16*sizeof(float));
    m[4]=axis[0];m[5]=axis[1];m[12]=10;m[13]=20;m[14]=32;
    if(!strcmp(name,"tag_flash")){m[12]=99;m[4]=0;m[5]=1;return 1;}
    assert(!strcmp(name,"BIP01 HEAD"));
    if(fail==2)m[5]=NAN;
    return fail!=1;
}
@METHODS@
int main(void){
    C1ALCall c={{1,42},20500,{7}};
    C1ActorAction state={0};
    C1ActorPoseRead r=1;
    int i;
    for(i=0;i<360;i++){
        float f[3],b[3],a=i*.01745329252f;
        axis[0]=cosf(a)*.78f;axis[1]=sinf(a)*.78f;
        f[0]=10+axis[0]*80;f[1]=20+axis[1]*80;f[2]=32;
        b[0]=10-axis[0]*80;b[1]=20-axis[1]*80;b[2]=32;
        calls=0;
        assert(ActorActionPose(&c,&state,&r,1)&&calls==2);
        assert(state.eye.valid&&state.eye.direction&&state.eye.origin[0]==10&&state.flash.origin[0]==99);
        assert(ActorSightRequired(&state.eye,f,.9f,0,0,0)==1);
        assert(ActorSightRequired(&state.eye,b,.9f,0,0,0)==0);
        cod1ActorEyes[1]=state.eye;cod1ActorMuzzles[1]=state.flash;
        assert(ActorActionPose(&c,&state,&r,1)&&calls==2);
        if(i%2)c.now+=50;else ++c.lease.serial;
    }
    for(fail=1;fail<=2;fail++)assert(!ActorActionPose(&c,&state,&r,1));
    puts("PASS melee and sight over 360 headings, same tick, stale tick, recycled actor, missing and invalid head");
    return 0;
}
"""

def method(text, name):
    start = text.index("static int " + name + "(")
    return text[start:text.index("\n}", start)+2]

def source():
    action = (HOST / "g_cod1_actor_action.inc").read_text(encoding="utf-8")
    sight = (HOST / "g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    methods = [method(LOOK.read_text(encoding="utf-8"), "ActorEyeMatrixOrigin"),
               method(sight, "ActorEyeHeading"), method(sight, "ActorSightRequired"),
               method(action, "ActorActionPose")]
    return FIXTURE.replace("@METHODS@", "\n".join(methods))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "eyes.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        *flags, "eyes.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "eyes.exe"], cwd=path, check=True)
