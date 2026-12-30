"""Check native campaign registration on old and current GAME imports."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "tools/source-revisions/campaign/src/game"
HOST = ROOT / "src/game/gsc_host"

CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "g_cod1_campaign_lane47.h"
#include "cod1_program_controls.h"
#define MAX_CVAR_VALUE_STRING 256
#define QDECL __cdecl
static int (QDECL *syscall)(int arg,...);
static int imports;
static int QDECL observe(int arg,...){
 assert(arg==G_COD1_PROGRAM_CONTROLS||arg==G_COD1_PROGRAM_VALUES);imports++;return 1;
}
@SYSCALLS@
typedef struct { uint64_t epoch; } GscEntityRef;
@TYPES@
static int native(void *p,uint64_t epoch,uint64_t receipt){abort();return 0;}
static int alternate(void *p,uint64_t epoch,uint64_t receipt){return -1;}
static int G_Cod1NativeProgramReader(int(*fn)(void*,uint64_t,uint64_t),void*user){
 return fn==native&&!user;
}
@KEYS@
static struct { int(*current)(void*,uint64_t,uint64_t);void*user; } gscTestEarlyProgram;
static struct {unsigned live[sizeof(gscEarlyKeys)/sizeof(*gscEarlyKeys)],count;}gscNativeProgram;
@SELECT@
static int check(uint64_t e){abort();return 0;}
@OPTIONAL@
static void bind(int enabled){
 GscReadOnlyContext readonlyContext={0};
 int before=imports;
 readonlyContext.animation.receipt=17;
 readonlyContext.animation.current=check;
 @BIND@
 assert(imports==before);
 assert(readonlyContext.developer_program.receipt==(enabled?17:0));
 assert(readonlyContext.developer_program.current==(enabled?check:NULL));
 @TAIL@
}
int main(void){
 static const int offers[]={-1,0,1,2};
 unsigned i,j,eligible=0;
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(*gscEarlyKeys);i++)
  if(!C1CP47_MapOwnedKey(gscEarlyKeys[i]))gscNativeProgram.live[gscNativeProgram.count++]=i;
 gscTestEarlyProgram.current=native;
 assert(gscNativeProgram.count==4&&GscNativeProgramControlsSelected());
 dllEntry(observe);bind(0);
 for(i=0;i<sizeof(offers)/sizeof(*offers);i++){
  int negotiated=offers[i]==1;
  G_Cod1AcceptProgramControls(offers[i]);
  assert(G_Cod1ProgramControlsActive()==negotiated);
  bind(negotiated);
  assert(trap_Cod1ProgramControls("1","0","map","1","trees")== (negotiated?1:-1));
  eligible+=negotiated;assert(imports==(int)eligible);
  gscTestEarlyProgram.current=alternate;bind(0);gscTestEarlyProgram.current=native;
  gscTestEarlyProgram.user=&imports;bind(0);gscTestEarlyProgram.user=NULL;
  gscNativeProgram.count=3;bind(0);gscNativeProgram.count=4;
  for(j=0;j<4;j++){
   unsigned saved=gscNativeProgram.live[j];
   gscNativeProgram.live[j]=gscNativeProgram.live[(j+1)%4];bind(0);
   gscNativeProgram.live[j]=saved;
  }
 }
 G_Cod1AcceptProgramControls(1);bind(1);dllEntry(observe);bind(0);
 assert(imports==1&&trap_Cod1ProgramControls("1","0","map","1","trees")==-1);
 cod1ProgramValues_t live={0};
 #define VALUES() trap_Cod1ProgramValues("1","0","map","1","trees",&live,sizeof(live))
 #define OFFER(x,y,z) G_Cod1AcceptProgramValues(MAX_CVAR_VALUE_STRING+(x),COD1_PROGRAM_CONTROLS_TREES+(y),sizeof(live)+(z))
 assert(!G_Cod1ProgramValuesActive()&&OFFER(0,0,0)==-1&&VALUES()==-1);
 G_Cod1AcceptProgramControls(1);
 assert(OFFER(1,0,0)==-1&&OFFER(0,-1,0)==-1&&OFFER(0,0,1)==-1);
 assert(!G_Cod1ProgramValuesActive()&&VALUES()==-1&&imports==1);
 assert(OFFER(0,0,0)==COD1_PROGRAM_VALUES_API&&G_Cod1ProgramValuesActive());
 assert(trap_Cod1ProgramValues("1","0","map","1","trees",NULL,sizeof(live))==-1);
 assert(trap_Cod1ProgramValues("1","0","map","1","trees",&live,sizeof(live)-1)==-1);
 assert(imports==1&&VALUES()==1&&imports==2);
 G_Cod1AcceptProgramControls(1);assert(!G_Cod1ProgramValuesActive()&&VALUES()==-1);
 assert(OFFER(0,0,0)==COD1_PROGRAM_VALUES_API);
 dllEntry(observe);assert(!G_Cod1ProgramValuesActive()&&VALUES()==-1&&imports==2);
 #undef VALUES
 #undef OFFER
 puts("campaign program import and integer reply gates OK");return 0;
}
"""


def section(src, begin, end):
    start = src.index(begin)
    return src[start:src.index(end, start)]


def fixture():
    syscalls = (LIVE / "g_syscalls.c").read_text(encoding="utf-8")
    game = (LIVE / "gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
    header = (LIVE / "cod1_gsc/gsc_fixture.h").read_text(encoding="utf-8")
    handoff = (HOST / "g_cod1_early_program_handoff.inc").read_text(encoding="utf-8")
    types = section(header, "typedef struct { uint64_t receipt;int (*current)(uint64_t); } GscMapExecutionCertificate;",
                    "void gsc_runtime_bind_readonly_context")
    bind = section(game, "        if(G_Cod1ProgramControlsActive()", "        readonlyContext.frame_active=")
    optional = tail = ""
    if "developer_after_program" in types:
        optional = "static int GscMapDeveloperAfterProgram(uint64_t token,uint64_t e,uint64_t id){abort();return 0;}"
        tail = "assert(readonlyContext.developer_after_program==(enabled?GscMapDeveloperAfterProgram:NULL));"
    hot = section(handoff, "static int GscNativeProgramCurrent(", "\n}")
    cold = section(handoff, "static int GscNativeProgramCollect(", "\n}")
    assert hot.count("selected=GscNativeProgramControlsSelected();") == 1
    assert hot.index("selected=GscNativeProgramControlsSelected();") < hot.index("if(selected&&nativeOwner&&")
    assert "return GscNativeProgramCollect(epoch,values,now,count,nativeOwner,selected,&held);" in hot
    assert cold.index("if(selected){") < cold.index("same=trap_Cod1ProgramControls(")
    return (CHECK.replace("@SYSCALLS@", section(syscalls, "static int cod1ProgramControls;", "int PASSFLOAT("))
            .replace("@TYPES@", types)
            .replace("@KEYS@", section(handoff, "static const unsigned gscEarlyKeys[]=", "};") + "};")
            .replace("@SELECT@", section(handoff, "static int GscNativeProgramControlsSelected(", "\n}") + "\n}")
            .replace("@BIND@", bind)
            .replace("@OPTIONAL@", optional)
            .replace("@TAIL@", tail))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "gate.c").write_text(fixture(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags,
                        "/I" + str(LIVE / "gsc_host"), "/I" + str(HOST),
                        "/I" + str(ROOT / "src/qcommon"), "gate.c",
                        "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "gate.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
