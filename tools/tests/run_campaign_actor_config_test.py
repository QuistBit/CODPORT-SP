"""Verify GAME, ENGINE and CGAME actor config indices and real pose packets."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <limits.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_cod1_actor_runtime.h"
#include "bg_cod1_unmounted_actor_wire.h"
#include "bg_cod1_face_unmounted_actor_wire.h"
#include "scripted_wire.h"
#include "source_pose_wire.h"

static char cod1TurretActorConfigs[MAX_COD1_ACTOR_CONFIGS][1024];
/* production */
static void pose(entityState_t *s,unsigned leaf){
 c1asp14Packet_t p={0};
 unsigned path[60],count=0;
 for(unsigned n=leaf;n;n=c1asp14Definition[n].parent){
  assert(count<59);path[count++]=n;
 }
 p.count=count+1;p.weight[0]=1;
 for(unsigned i=1;i<=count;i++){p.source[i]=path[count-i];p.weight[i]=1;}
 s->cod1TurretActorVersion=COD1_SOURCE_POSE_WIRE_VERSION;
 assert(C1SourcePoseWireWrite(s,&p));
}
int main(void){
 int used[MAX_CONFIGSTRINGS]={0};
 entityState_t basic={0},normal,jump,run;
 assert(CS_COD1_TURRET_ACTORS==1750&&CS_COD1_JUMPER==1766&&CS_COD1_ALLY_INFO==1767);
 assert(COD1_ALLY_INFO_COUNT==25&&CS_COD1_SCRIPT_HINTS==1792);
 assert(MAX_COD1_ACTOR_LEGACY==367&&CS_MAX<=CS_COD1_ACTOR_TAIL);
 assert(C1TAW_ConfigIndex(366)==1278&&!C1TAW_ConfigValid(2559));
#ifdef TEST_CAMPAIGN
 assert(MAX_COD1_ACTOR_CONFIGS==879&&MAX_CONFIGSTRINGS==3072);
 assert(COD1_ACTOR_CGAME_ABI==70&&sizeof(gameState_t)==208900);
 assert(C1TAW_ConfigIndex(367)==2560&&C1TAW_ConfigIndex(878)==3071);
#else
 assert(MAX_COD1_ACTOR_CONFIGS==367&&MAX_CONFIGSTRINGS==2560);
 assert(COD1_ACTOR_CGAME_ABI==68&&sizeof(gameState_t)==75780);
 assert(C1TAW_ConfigIndex(367)==-1&&!C1TAW_ConfigValid(2560));
#endif
 assert(!C1TAW_ConfigValid(MAX_CONFIGSTRINGS));
 assert(!C1TAW_ConfigValid(CS_MAX-1)&&!C1TAW_ConfigValid(CS_COD1_SHADERS));
 assert(C1TAW_ConfigIndex(255)==1406&&C1TAW_ConfigIndex(256)==1168);
 assert(C1TAW_ConfigIndex(MAX_COD1_ACTOR_CONFIGS)==-1&&C1TAW_ConfigIndex(UINT_MAX)==-1);
 assert(!C1TAW_ConfigValid(INT_MIN)&&!C1TAW_ConfigValid(INT_MAX));
 for(unsigned i=0;i<MAX_COD1_ACTOR_CONFIGS;i++){
  int index=C1TAW_ConfigIndex(i);
  char text[64];
  snprintf(text,sizeof(text),"c1ta1|actor%u@",i);
  assert(TurretActorConfigSlot(text)==(int)i);
  strcpy(cod1TurretActorConfigs[i],text);
  assert(index>=0&&index<MAX_CONFIGSTRINGS&&!used[index]&&C1TAW_ConfigValid(index));
  if(i<16)assert(index==1750+(int)i);
  else if(i<128)assert(index==1407+(int)i-16);
  else if(i<256)assert(index==1279+(int)i-128&&index<CS_COD1_ACTOR_EXTRA);
  else if(i<367)assert(index==1168+(int)i-256&&index>=CS_MAX&&index<CS_COD1_ACTOR_RESERVE);
  else assert(index==2560+(int)i-367&&index>=CS_COD1_LOCALIZED_STRINGS+MAX_COD1_LOCALIZED_STRINGS);
  assert(C1TAW_ConfigSlot(index)==(int)i);
  used[index]=1;
 }
 assert(TurretActorConfigSlot("c1ta1|extra@")==-1);
 for(unsigned i=0;i<MAX_COD1_ACTOR_CONFIGS;i++){
  char text[64];
  snprintf(text,sizeof(text),"c1ta1|actor%u@",i);
  assert(TurretActorConfigSlot(text)==(int)i);
 }
 basic.number=12;basic.eType=ET_GENERAL;basic.pos.trType=basic.apos.trType=TR_STATIONARY;
 basic.cod1TurretEpochLo=1;basic.cod1TurretActorGeneration=2;
 basic.cod1TurretActorFlags=1;basic.cod1TurretActorGun=-1;
 basic.cod1TurretActorTick=500;basic.cod1TurretActorGenericCurrent[0]=1;
 normal=jump=run=basic;pose(&normal,123);pose(&jump,892);pose(&run,176);
 for(int i=0;i<MAX_CONFIGSTRINGS;i++){
  entityState_t s=basic;
  s.cod1TurretActorConfig=normal.cod1TurretActorConfig=jump.cod1TurretActorConfig=run.cod1TurretActorConfig=i;
  assert(C1TAW_ConfigValid(i)==used[i]);
  if(!used[i])assert(C1TAW_ConfigSlot(i)==-1);
  assert(C1SourcePoseWireValid(&normal,500)==used[i]);
  assert(!C1SourcePoseWireValid(&normal,499));
  /* The jumper may blend down to the normal combat run. */
  assert(C1SourcePoseWireValid(&run,500)==(used[i]||i==CS_COD1_JUMPER));
  assert(C1SourcePoseWireValid(&jump,500)==(i==CS_COD1_JUMPER));
  s.cod1TurretActorVersion=3;assert(C1UAW_Valid(&s,500)==used[i]);
  s.cod1TurretActorVersion=4;assert(C1FUAW_Valid(&s,500)==used[i]);
  s.cod1TurretActorVersion=COD1_SCRIPTED_ACTOR_WIRE_VERSION;
  assert(C1ScriptedWireValid(&s,500)==used[i]);
  s.cod1TurretActorGun=7;s.cod1TurretActorGunGeneration=1;
  s.cod1TurretActorVersion=2;assert(C1TAW_Valid(&s,500)==used[i]);
 }
 printf("PASS %d configstrings, %d distinct actor compositions, five wire profiles and jumper isolation\n",
    MAX_CONFIGSTRINGS,MAX_COD1_ACTOR_CONFIGS);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        host = (ROOT / "src/game/gsc_host/g_cod1_turret_actor_publisher.inc").read_text(encoding="utf-8")
        i = host.index("static int TurretActorConfigSlot(")
        code = CHECK.replace("/* production */", host[i:host.index("\n}", i) + 2])
        (path / "config.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        lane = ROOT / "tools/source-revisions/campaign/src/game"
        for extra in ([], ["/DTEST_CAMPAIGN", "/I" + str(lane)]):
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                            "/DWIN32", "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS",
                            *extra, "/I" + str(ROOT / "src/game"),
                            "config.c", "/link", "/incremental:no"], check=True, cwd=path)
            subprocess.run([path / "config.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
