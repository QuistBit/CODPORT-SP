"""Compare item marker reads at every callback boundary with and without a stable weapon registry."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
enum { COD1_ITEM_COUNT=4, COD1_ITEM_STATE_CAPACITY=32, MAX_STRING_CHARS=128, GT_SINGLE_PLAYER=2,
       GSC_SESSION_PREPARED=1, GSC_SESSION_RUNNING=2, C1CP47_F_ENABLE=1, C1CP47_F_MODE=2,
       C1CP47_K_SAVE=3, COD1_AMBIENT_MODULE_CVAR=4, CS_COD1_ITEM_PRECACHE=5 };
typedef struct {int state;} GscSession;
typedef struct {int valid,state,logical_ms;} GscSessionClockR50;
static GscSession session,*gscTestSession;
static uint64_t gscTestId,mapEpoch;
static int gscTestEntityMode,gscTestCompleted,gscTestStopRequested;
static struct {int restarted;} level;
static struct {int integer;} g_gametype;
static int hashes,clocks,reads,late,fault,step,badTime,trace[35];
static uint32_t version,stamp;
static uint32_t CI_Fingerprint(void){++hashes;return stamp;}
static uint32_t CW_RegistryRevision(void){return version;}
static uint32_t CI_Generation(uint64_t e){return (uint32_t)e;}
static uint32_t CI_Module(uint64_t e){return (uint32_t)(e>>32);}
static int CI_Epoch(uint64_t e){return CI_Module(e)&&CI_Generation(e);}
static uint64_t G_Cod1EntityMapEpoch(void){return mapEpoch;}
static int G_Cod1MapEntities(void){return 1;}
static GscSessionClockR50 gsc_session_clock_r50(GscSession *s,uint64_t id){
 GscSessionClockR50 t={1,s->state,450+badTime};
 assert(s==&session&&id==3);++clocks;return t;
}
static int GscConfigInteger47(unsigned key);
static int trap_Cvar_VariableIntegerValue(int key);
static void trap_GetConfigstring(int index,char *buffer,int length);
@ACTUAL@
enum { OFFSET=1, MAP, RESTART, STOP, INIT, RESET, SESSION, STATE, CORRUPT, MODULE, REVISION,
       IN_FLIGHT, REPLACE, PUBLISHED, INVALID, LAST };
static void callback(int key){
 assert(reads<34);trace[++reads]=key;
 if(reads!=step)return;
 switch(fault){
 case OFFSET:badTime=1;break;
 case MAP:++mapEpoch;break;
 case RESTART:level.restarted=1;break;
 case STOP:gscTestStopRequested=1;break;
 case INIT:gscTestItemInitialization=0;break;
 case RESET:++gscTestItem.incarnation;break;
 case SESSION:++gscTestId;break;
 case STATE:session.state=GSC_SESSION_PREPARED;break;
 case CORRUPT:gscTestItem.failed=1;break;
 case MODULE:++gscTestItem.module_id;break;
 case REVISION:++version;break;
 case IN_FLIGHT:version=0;break;
 case REPLACE:++version;++stamp;break;
 case PUBLISHED:gscTestItem.published[0]='!';break;
 case INVALID:late=1;break;
 }
}
static int GscConfigInteger47(unsigned key){
 callback(key);
 return (key==C1CP47_F_ENABLE?1:key==C1CP47_F_MODE?43:0)+late;
}
static int trap_Cvar_VariableIntegerValue(int key){
 assert(key==COD1_AMBIENT_MODULE_CVAR);callback(key);return 17+late;
}
static void trap_GetConfigstring(int index,char *buffer,int length){
 assert(index==CS_COD1_ITEM_PRECACHE&&length==MAX_STRING_CHARS);
 callback(index);if(late)memset(buffer,'x',length);else memcpy(buffer,"ok",3);
}
static GscTestItemScene setup(uint32_t revision){
 memset(&gscTestItem,0,sizeof(gscTestItem));
 memset(trace,0,sizeof(trace));hashes=clocks=reads=late=badTime=0;
 gscTestItem.id=gscTestId=3;gscTestItem.epoch=((uint64_t)17<<32)|9;
 gscTestItem.module_id=17;gscTestItem.module_ready=1;gscTestItem.incarnation=2;
 gscTestItem.owned=gscTestItem.marker_ready=gscTestItemInitialization=1;
 gscTestItem.fingerprint=stamp=71;gscTestItem.registry_revision=23;version=revision;
 gscTestItem.mode=gscTestEntityMode=43;gscTestItem.map_epoch=mapEpoch=7;
 gscTestItem.session=gscTestSession=&session;session.state=GSC_SESSION_RUNNING;
 level.restarted=gscTestStopRequested=0;g_gametype.integer=GT_SINGLE_PLAYER;
 memcpy(gscTestItem.published,"ok",3);return gscTestItem;
}
int main(void){
 int n=0,expected[35],ok,t;
 GscTestItemScene lease=setup(0);
 assert(GscTestItemMarker(&lease,450,1)&&reads==34&&clocks==56&&hashes==56);
 memcpy(expected,trace,sizeof(expected));lease=setup(23);
 assert(GscTestItemMarker(&lease,450,1)&&reads==34&&clocks==56&&hashes==2);
 assert(!memcmp(expected,trace,sizeof(expected)));++stamp;
 assert(!GscTestItemMarker(&lease,450,1)&&hashes==3&&reads==34);
 lease=setup(22);assert(GscTestItemMarker(&lease,450,1)&&hashes==56);
 lease=setup(23);assert(GscTestItemMarker(&lease,0,0)&&hashes==56);
 lease=setup(23);assert(!GscTestItemMarker(&lease,451,1)&&!reads);
 lease=setup(23);lease.marker_ready=0;assert(!GscTestItemMarker(&lease,450,1)&&!reads);
 for(step=1;step<=34;++step)for(fault=OFFSET;fault<LAST;++fault){
  lease=setup(0);ok=GscTestItemMarker(&lease,450,1);
  assert(ok==(fault==REVISION||fault==IN_FLIGHT));
  memcpy(expected,trace,sizeof(expected));t=clocks;
  lease=setup(23);assert(ok==GscTestItemMarker(&lease,450,1));
  assert(!memcmp(expected,trace,sizeof(expected))&&t==clocks);
  if(ok)assert(hashes>2);
  ++n;
 }
 printf("PASS item marker: 56 -> 2 table scans, 34 reads, 56 clocks, %d paired callback cases\n",n);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/game/gsc_host/g_cod1_item_precache_host.inc").read_text(encoding="utf-8")
    code = CHECK.replace("@ACTUAL@", source[source.index("typedef struct {"):source.index("static int GscTestItemResetCurrent")])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
