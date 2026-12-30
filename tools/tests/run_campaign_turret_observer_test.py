"""Differential checks for turret factory Session reads and general callbacks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"


def fixture():
    source = (HOST / "g_cod1_turret_factory.inc").read_text("utf-8")
    start = source.index("static int GscTurretFactoryFrameCheck(")
    fence = source.index("static int GscTurretFactoryFrameFence(", start)
    end = source.index("static int GscTurretFactoryFinish(", fence)
    frame = source.index("static int GscTurretFactoryFrames(", end)
    close = source.index("\n}", frame) + 2
    body = source[start:end] + source[frame:close]
    return TEMPLATE.replace("@PRODUCTION@", body)


TEMPLATE = r"""
/* This fixture exercises entry, pool integrity and cancellation independent of hardware.
 * Resource/model validation is isolated as an explicit success/refusal input. */
#include <stdint.h>
#ifdef NDEBUG
#error The test requires active assertions
#endif
#include <string.h>
#include <assert.h>
#include <stdio.h>
enum {C1TS14_CAPACITY=32};
typedef int GscSession;
typedef struct {int state;} gentity_t;
typedef struct {
 int present,committed,broken;
 GscSession*session;
 uint64_t sessionId;
 struct{unsigned slot;}owner;
 unsigned value;
} GscTurretFactoryRow;
static GscTurretFactoryRow gscFactoryTurrets[32],gscFactoryTurretBefore[32];
static gentity_t g_entities[32],gscFactoryTurretBodies[32];
static char gscFactoryTurretSounds[256][128],gscSoundIndices[256][128];
static GscSession session,*gscTestSession=&session;
static uint64_t gscTestId=44,epochNow=17,gscSoundEpoch=17;
static int gscFactoryTurretBusy,gscFactoryTurretCancelled,gscTestItemInitialization,gscTestStopRequested,gscTestCompleted;
static struct {int time,spawning,restarted;} level;
static int callbacks,bodyChecks,ok,mutation;
static uint64_t G_Cod1EntityMapEpoch(void){return epochNow;}
static int GscTurretFactoryBody(const GscTurretFactoryRow*r){++bodyChecks;return !r->broken;}
static int GscVehicleSessionCurrent(void*u){assert(u==&session);++callbacks;return ok;}
/* Frame admission before the Session-specific path. */
static int OldFence(int now,int(*current)(void*),void*context){unsigned i;uint64_t epoch=G_Cod1EntityMapEpoch(),id=gscTestId;GscSession*session=gscTestSession;int initial=gscTestItemInitialization;
 if(!gscFactoryTurretBusy||gscFactoryTurretCancelled||!current||!epoch||now!=level.time||level.spawning||level.restarted||gscTestStopRequested||gscTestCompleted||gscSoundEpoch!=epoch)return 0;
 for(i=0;i<C1TS14_CAPACITY;i++)if(gscFactoryTurrets[i].present){if(!GscTurretFactoryBody(gscFactoryTurrets+i))return 0;gscFactoryTurretBodies[i]=g_entities[gscFactoryTurrets[i].owner.slot];}
 memcpy(gscFactoryTurretBefore,gscFactoryTurrets,sizeof(gscFactoryTurrets));memcpy(gscFactoryTurretSounds,gscSoundIndices,sizeof(gscSoundIndices));
 if(current(context)!=1||!gscFactoryTurretBusy||gscFactoryTurretCancelled||G_Cod1EntityMapEpoch()!=epoch||now!=level.time||level.spawning||level.restarted||gscTestStopRequested||gscTestCompleted||gscTestId!=id||gscTestSession!=session||gscTestItemInitialization!=initial||gscSoundEpoch!=epoch||memcmp(gscFactoryTurretBefore,gscFactoryTurrets,sizeof(gscFactoryTurrets))||memcmp(gscFactoryTurretSounds,gscSoundIndices,sizeof(gscSoundIndices)))return 0;
 for(i=0;i<C1TS14_CAPACITY;i++)if(gscFactoryTurrets[i].present&&(!GscTurretFactoryBody(gscFactoryTurrets+i)||memcmp(gscFactoryTurretBodies+i,g_entities+gscFactoryTurrets[i].owner.slot,sizeof(gentity_t))))return 0;
 return 1;
}
static int OldFrames(int now,int(*current)(void*),void*context){
 int ok=0;
 if(gscFactoryTurretBusy){gscFactoryTurretCancelled=1;return 0;}
 if(!current)return 0;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 if(!OldFence(now,current,context))goto done;
 for(unsigned i=0;i<C1TS14_CAPACITY;i++){
  const GscTurretFactoryRow*r=gscFactoryTurrets+i;
  if(r->present&&(!r->committed||r->session!=gscTestSession||r->sessionId!=gscTestId))goto done;
 }
 ok=1;
done:
 gscFactoryTurretBusy=0;
 return ok;
}

@PRODUCTION@
static int custom(void*u){
 assert(u==&session);++callbacks;
 switch(mutation){
 case 1:gscFactoryTurrets[31].value++;break;
 case 2:gscFactoryTurrets[1].value++;break;
 case 3:g_entities[1].state++;break;
 case 4:gscSoundIndices[255][127]++;break;
 case 5:epochNow++;break;
 case 6:gscTestId++;break;
 case 7:gscTestSession=NULL;break;
 case 8:gscTestStopRequested=1;break;
 case 9:gscTestCompleted=1;break;
 case 10:level.restarted=1;break;
 case 11:level.spawning=1;break;
 case 12:gscTestItemInitialization++;break;
 case 13:gscSoundEpoch++;break;
 case 14:assert(!GscTurretFactoryFrames(50,GscVehicleSessionCurrent,&session));break;
 case 15:level.time++;break;
 }
 return 1;
}
static void reset(int count){
 epochNow=gscSoundEpoch=17;gscTestId=44;gscTestSession=&session;
 level.time=50;level.spawning=level.restarted=gscTestStopRequested=gscTestCompleted=gscTestItemInitialization=0;
 callbacks=bodyChecks=gscFactoryTurretBusy=gscFactoryTurretCancelled=mutation=0;ok=1;
 memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));
 memset(gscFactoryTurretBefore,0x55,sizeof(gscFactoryTurretBefore));
 memset(gscFactoryTurretSounds,0x66,sizeof(gscFactoryTurretSounds));
 memset(gscSoundIndices,0,sizeof(gscSoundIndices));
 memset(g_entities,0,sizeof(g_entities));
 for(int i=0;i<count;i++){
  GscTurretFactoryRow*r=gscFactoryTurrets+i;
  r->present=r->committed=1;r->session=&session;r->sessionId=gscTestId;r->owner.slot=(unsigned)i;
 }
}
int main(void){
 int n=0;
 for(int k=0;k<=32;k++)for(int scenario=0;scenario<10;scenario++){
  int oldResult=0,oldCallbacks=0,oldChecks=0;
  for(int variant=0;variant<2;variant++){
   reset(k);
   switch(scenario){
    case 1:ok=0;break;case 2:level.restarted=1;break;
    case 3:gscFactoryTurrets[0].committed=0;break;
    case 4:gscFactoryTurrets[0].session=NULL;break;
    case 5:gscFactoryTurrets[0].sessionId++;break;
    case 6:gscFactoryTurrets[0].broken=1;break;
    case 7:epochNow=0;break;case 8:gscSoundEpoch=0;break;case 9:ok=2;break;
   }
   int result=variant?GscTurretFactoryFrames(50,GscVehicleSessionCurrent,&session):OldFrames(50,GscVehicleSessionCurrent,&session);
   assert(!gscFactoryTurretBusy);
   if(!variant){oldResult=result;oldCallbacks=callbacks;oldChecks=bodyChecks;}
   else{
    assert(result==oldResult&&callbacks==oldCallbacks&&bodyChecks==oldChecks);
    assert(((unsigned char*)gscFactoryTurretBefore)[0]==0x55&&gscFactoryTurretSounds[0][0]==0x66);n++;
   }
  }
 }
 for(int i=0;i<16;i++){
  reset(2);mutation=i;
  assert(GscTurretFactoryFrames(50,custom,&session)==!i&&callbacks==1&&!gscFactoryTurretBusy);n++;
 }
 reset(2);gscFactoryTurretBusy=1;
 assert(GscTurretFactoryFrameFence(50,GscVehicleSessionCurrent,&session));
 assert(!memcmp(gscFactoryTurretBefore,gscFactoryTurrets,sizeof(gscFactoryTurrets)));
 assert(!memcmp(gscFactoryTurretSounds,gscSoundIndices,sizeof(gscSoundIndices)));
 printf("checked %d variants plus constructor\n",n);
 return 0;
}
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        (folder / "admit.c").write_text(fixture(), encoding="utf-8")
        options = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", *options, "admit.c"],
                       cwd=folder, check=True)
        subprocess.run([folder / "admit.exe"], cwd=folder, check=True)
