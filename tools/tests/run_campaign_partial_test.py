"""Verify the map's synchronous GSC bucket with actual cursor and reader definitions."""
import argparse
from pathlib import Path
import subprocess
import tempfile

HOST = Path(__file__).resolve().parents[2] / "src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_ACTOR_CAPACITY 4
#define GSC_FRAME_NATIVE 1
#define GSC53_CURRENT 2
typedef struct { uint64_t epoch,program,id; } cod1ActorBankOwner_t;
typedef struct { uint64_t epoch,program; } GscEntityClock;
typedef struct { unsigned slot,generation; uint64_t epoch,serial; } cod1ActorLease_t;
typedef struct { uint64_t epoch; int (*current)(void); } GscMapExecutionCertificate;
typedef struct { int session,id,generation; } GscVehicleSessionFrame;
/* cursor */
static struct { int stage,sessionId; C1MCCursor mapClock; } gscFrameCursor;
static int gscMapClockCall,gscTestId=12,gscTestCompleted,gscTestStopRequested;
static struct { int restarted,spawning,previousTime,time,framenum; } level={0,0,500,550,11};
static C1MCBinding gscMapClockBinding={{1,2,3,4,5,6},{7,8,9},{7,8}};
static C1MCResources live;
static uint64_t gscVehicleBankEpoch=7;
static int current=1;
static int GscCampaignProgramCurrent(void){return current;}
static uint64_t G_Cod1EntityMapEpoch(void){return 7;}
C1MCResources G_Cod1ActorMapClockResources(void){return live;}
static int GscMapReceiverScope(const cod1ActorBankOwner_t*b,GscMapExecutionCertificate map){
 return b->epoch==map.epoch&&map.current();
}
static int GscProfilePhase53(int,int,int,int,void*,char*,size_t,int);
/* bucket */
static unsigned checks,visits;
static GscVehicleSessionFrame call={5,12,10};
static int result;
static C1MCPrepared owner={{41,3,7,101},88};
static int match(void){return G_Cod1GscMapPathPartial(&owner.lease,owner.identity,10);}
#define REJECT(x,val) do { \
 unsigned char keep[sizeof(x)];memcpy(keep,&(x),sizeof(x));(x)=(val);++checks; \
 assert(!match());memcpy(&(x),keep,sizeof(x));assert(match()); \
}while(0)
static int GscProfilePhase53(int s,int id,int gen,int exclusive,void*p,char*err,size_t cap,int phase){
 C1MCCursor*w=&gscFrameCursor.mapClock;C1MCRequest*q=&w->q;
 ++visits;
 assert(s==5&&id==12&&gen==10&&!exclusive&&!p&&!err&&!cap&&phase==GSC53_CURRENT);
 assert(match()&&!GscMapRunCurrentBucket(&call,w,NULL,0)&&match());
 assert(G_Cod1GscMapPathPartial(&w->owners[1].lease,w->owners[1].identity,10));
 assert(!G_Cod1GscMapPathPartial(&w->owners[0].lease,w->owners[0].identity,10));
 assert(!G_Cod1GscMapPathPartial(NULL,88,10));
 assert(!G_Cod1GscMapPathPartial(&owner.lease,0,10));
 assert(!G_Cod1GscMapPathPartial(&owner.lease,88,0));
 REJECT(gscMapClockCall,1);REJECT(w->next,3);REJECT(w->count,2);REJECT(w->count,C1MC_CAPACITY+1);
 REJECT(w->owners[2].body,1);
 REJECT(gscFrameCursor.stage,2);REJECT(gscFrameCursor.sessionId,11);
 REJECT(gscTestCompleted,1);REJECT(gscTestStopRequested,1);
 REJECT(level.restarted,1);REJECT(level.spawning,1);REJECT(q->stage,C1MC_PREPARE);
 REJECT(q->generation,11);REJECT(q->now,600);REJECT(q->gameFrame,12);
 REJECT(q->previous,450);REJECT(q->expected.identity,1234);REJECT(live.loco,12);
 REJECT(q->binding.bank.id,99);REJECT(gscVehicleBankEpoch,8);REJECT(current,0);
 ++checks;gscMapClockBinding.key.program=q->binding.key.program=99;
 assert(!match());gscMapClockBinding.key.program=q->binding.key.program=8;assert(match());
 REJECT(owner.identity,89);REJECT(owner.lease.slot,1);REJECT(owner.lease.generation,33);
 REJECT(owner.lease.serial,102);REJECT(owner.lease.epoch,8);
 return result;
}
int main(void){
 C1MCCursor*w=&gscFrameCursor.mapClock;C1MCRequest*q=&w->q;
 gscFrameCursor.stage=1;gscFrameCursor.sessionId=gscTestId;
 w->owners[0]=w->owners[1]=w->owners[2]=owner;
 w->owners[0].identity=80;w->owners[1].identity=81;w->next=1;w->count=3;
 q->stage=C1MC_STEP;q->expected=w->owners[1];q->generation=10;
 q->now=550;q->previous=500;q->gameFrame=11;
 q->binding=gscMapClockBinding;live=gscMapClockBinding.resources;
 for(result=0;result<2;result++){
  assert(!match()&&GscMapRunCurrentBucket(&call,w,NULL,0)==result&&!match());
  assert(!gscMapClockBucket&&visits==result+1);
 }
 printf("PASS map partial mutations=%u, active, later, closed, nested and failed bucket\n",checks);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    header = (HOST / "g_cod1_map_clock.h").read_text(encoding="utf-8")
    source = (HOST / "g_cod1_map_clock_driver.inc").read_text(encoding="utf-8")
    declarations = header[header.index("typedef struct {"):header.index("int G_Cod1BodyNoteCurrent(")]
    bucket = source[source.index("static const C1MCCursor *gscMapClockBucket"):
                    source.index("static int GscMapClockAdvance(")]
    program = FIXTURE.replace("/* cursor */", declarations).replace("/* bucket */", bucket)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "partial.c").write_text(program, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        *flags, "partial.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "partial.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
