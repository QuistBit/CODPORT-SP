"""Exercise the campaign canShoot hull trace, range and owner validation."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "bg_cod1_direct_fog.h"

gentity_t g_entities[MAX_GENTITIES];
typedef struct { int version; } cod1ActorNativeData_t;
typedef struct { int actorIndex,sentientIndex; } cod1ActorLease_t;
typedef struct { float origin[3]; } C1AMuzzle;
typedef struct { cod1ActorLease_t lease; GscEntityRef entity; } C1ALCall;
static struct { cod1ActorNativeData_t nativeData; } cod1Actors[1];
static struct { struct { unsigned team; } defaults; } cod1Sentients[2];
static int cod1SentientByEntity[MAX_GENTITIES];
static int traces,mode,limit,team,fail;
static int ActorMuzzle(C1ALCall*c,C1AMuzzle*m,char*error,size_t n){
 m->origin[0]=10;m->origin[1]=5;m->origin[2]=9;return fail!=1;
}
static int ActorLookFence(C1ALCall*c){return fail!=2||!traces;}
qboolean G_Cod1DirectFogVisibility(cod1DirectFogVisibility_t*out){
 memset(out,0,sizeof(*out));out->squared=limit+((fail==3&&traces)?1:0);return qtrue;
}
int G_Cod1EntityCapture(const gentity_t*t,GscEntityRef*out){
 assert(t==g_entities+7);out->slot=7;out->epoch=2;return fail!=4;
}
int G_Cod1EntitySameAllocation(const GscEntityRef*ref){assert(ref->slot==7);return fail!=5;}
static int TurretShotSentient(const GscEntityRef*ref,cod1ActorLease_t*l,int*t){
 assert(ref->slot==7);l->sentientIndex=1;*t=team;return fail!=6;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l->sentientIndex==1&&fail!=7;}
int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t*q,trace_t*tr){
 const float z[3]={0},start[3]={11,3,7},end[3]={14,7,7};
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->contentsMask==0x0200c061&&q->passEntity[0]==5&&q->passEntity[1]==ENTITYNUM_NONE);
 assert(!memcmp(q->start,start,12)&&!memcmp(q->end,end,12));
 assert(!memcmp(q->mins,z,12)&&!memcmp(q->maxs,z,12));
 traces++;
 if(fail==8)cod1Actors[0].nativeData.version++;
 if(fail==9)g_entities[5].health++;
 if(fail==10)cod1Sentients[0].defaults.team=2;
 if(fail==11)cod1Sentients[1].defaults.team=team+1;
 if(fail==12)((cod1SpatialTraceQuery_t*)q)->contentsMask=0;
 tr->entityNum=mode==0?ENTITYNUM_NONE:mode==1?ENTITYNUM_WORLD:7;
 tr->fraction=mode==0?1.0f:0.5f;tr->startsolid=mode==2;
 if(fail==13)tr->fraction=NAN;
 if(fail==14)tr->fraction=1.1f;
 if(fail==15)tr->entityNum=MAX_GENTITIES;
 return fail==16?-1:COD1_SPATIAL_OK;
}

@POINT@

static void check(int dist,int hit,int target,int error,int expected){
 C1ALCall c={0};const float offset[3]={1,-2,-2},end[3]={14,7,7};int answer=-5;
 c.entity.slot=5;limit=dist;mode=hit;fail=error;traces=0;
 cod1Sentients[0].defaults.team=1;team=target;cod1Sentients[1].defaults.team=target;
 cod1SentientByEntity[7]=target!=0;
 char why[120]={0};
 assert(ActorCanShootPoint(&c,end,offset,&answer,why,sizeof(why))==(expected>=0));
 if(error==16)assert(!strcmp(why,"canShoot: spatial trace status -1 for slot 5"));
 if(error==13||error==14||error==15)assert(strstr(why,"trace or owner changed"));
 if(error==4)assert(strstr(why,"hit slot 7"));
 if(error==6)assert(strstr(why,"team at slot 7"));
 if(expected>=0)assert(!why[0]);
 assert(answer==(expected>=0?expected:-5));
 assert(traces==(dist>=25&&error!=1));
}
int main(void){
 int i;
 check(24,0,0,0,0);check(25,0,0,0,1);check(26,1,0,0,0);
 check(25,2,2,0,0);check(25,3,0,0,0);check(25,3,1,0,0);check(25,3,2,0,1);
 for(i=1;i<=16;i++)check(25,3,2,i,-1);
 puts("campaign canShoot: 7 outcomes, 16 refused traces/owner changes");return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/game/gsc_host/g_cod1_actor_canshoot.inc").read_text(encoding="utf-8")
    a = source.index("static int ActorCanShootRange(")
    b = source.index("static int ActorCanShoot(")
    code = CHECK.replace("@POINT@", source[a:b])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
