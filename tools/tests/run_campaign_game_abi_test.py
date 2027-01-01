"""Exercise the actual campaign mandatory ABI gate with a stub module (x86 MSVC)."""
from pathlib import Path
import argparse
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign"
GAME = CAMPAIGN / "src/game"


def fixture():
    for path in (GAME, CAMPAIGN / "tools/source-revisions/118C/game",
                 CAMPAIGN / "tools/source-revisions/453A/game"):
        q = (path / "q_shared.h").read_bytes()
        for name, value in ((b"COD1_STATE_ABI", b"90"), (b"COD1_STATE_PROTOCOL", b"61"),
                            (b"MAX_CONFIGSTRINGS", b"3072"), (b"MAX_GAMESTATE_CHARS", b"196608"),
                            (b"SAVE_VERSION", b"25")):
            assert re.findall(rb"(?m)^#define\s+" + name + rb"\s+(\d+)\b", q) == [value]
    server = (CAMPAIGN / "src/server/sv_game.c").read_text(encoding="latin-1")
    game = (GAME / "g_main.c").read_text(encoding="latin-1")
    start = server.index("static void SV_InitGameVM( qboolean restart ) {")
    gate = server.index("if (VM_Call(gvm, GAME_COD1_STATE_ABI,", start)
    end = server.index("\n\t}", gate) + 3
    assert "VM_Call(" not in server[start:gate]
    assert end < server.index("COD1_PROGRAM_CONTROLS_API", start) < server.index("VM_Call( gvm, GAME_INIT,", start)
    assert "SV_InitGameVM( qtrue );" in server and "SV_InitGameVM( qfalse );" in server
    i = game.index("case GAME_COD1_STATE_ABI:")
    j = game.index("case GAME_COD1_LOCATION_TRACE_API:", i)
    calls = (GAME / "g_syscalls.c").read_text(encoding="latin-1")
    wrapper = calls.index("int trap_Cod1InlineBrushModel(")
    model = server.index("case G_COD1_INLINE_BRUSH_MODEL:")
    return (C.replace("@SERVER@", server[gate:end]).replace("@GAME@", game[i:j])
            .replace("@QUERY@", calls[wrapper:calls.index("}", wrapper) + 1])
            .replace("@MODEL@", server[model:server.index("case ", model + 5)]))


C = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "g_local.h"
#include "bg_cod1_turret_wire.h"
#undef COD1_GSC_TEST_WIP
typedef struct {int dllHandle,entryPoint;} NativeGame;
static NativeGame active,other,*calling,*loaded;
static int queries;
static int CM_Cod1InlineBrushModel(int model){
    ++queries;
    return model==3;
}
static int query(int command,int model){
    NativeGame *gvm=loaded,*currentVM=calling;
    int args[2]={command,model};
    switch(command) {
    @MODEL@
    default: return -1;
    }
}
#define syscall query
@QUERY@
#undef syscall
static void check_model(void){
    assert(G_COD1_INLINE_BRUSH_MODEL==1058);
    assert(!trap_Cod1InlineBrushModel(3));
    loaded=calling=&active;
    assert(!trap_Cod1InlineBrushModel(3));
    active.dllHandle=1;
    assert(!trap_Cod1InlineBrushModel(3));
    active.entryPoint=1;
    calling=&other;
    assert(!trap_Cod1InlineBrushModel(3)&&!queries);
    calling=loaded;
    assert(trap_Cod1InlineBrushModel(3)==1&&queries==1);
    assert(!trap_Cod1InlineBrushModel(-1)&&queries==2);
}
static int module, *gvm, replies, releases, drops, entered, abi, psDelta, cmdDelta;
static int accept(int cmd, int arg0, int arg1) {
    switch(cmd) {
    @GAME@
    default: return -1;
    }
}
static int fake_call(int *owner, int cmd, int ps, int user) {
    assert(owner==&module && cmd==GAME_COD1_STATE_ABI && !replies);
    ++replies;
    assert(ps==sizeof(playerState_t) && user==sizeof(usercmd_t));
    if(abi!=90) return abi;
    return accept(cmd,ps+psDelta,user+cmdDelta);
}
static void fake_free(int *owner) {
    assert(owner==&module && replies==1 && !drops && !releases);
    ++releases;
}
static void fake_error(int code,const char *msg,int required) {
    assert(code==ERR_DROP && required==90 && strstr(msg,"qagamex86.dll"));
    assert(!gvm && releases==1);
    ++drops;
}
#define VM_Call fake_call
#define VM_Free fake_free
#define Com_Error fake_error
static void init(void) {
    @SERVER@
    ++entered;
}
static void check(int version,int a,int b,int ok) {
    abi=version;
    psDelta=a;
    cmdDelta=b;
    gvm=&module;
    replies=releases=drops=entered=0;
    init();
    assert(replies==1 && entered==ok && drops==!ok && releases==!ok);
    assert(gvm==(ok?&module:NULL));
}
int main(void) {
    check_model();
    assert(sizeof(void*)==4 && sizeof(gentity_t)==2000);
    entityState_t gun={0};
    gun.number=14;gun.modelindex=1;gun.cod1TurretEpochLo=1;gun.cod1TurretGeneration=7;
    gun.cod1TurretVersion=COD1_TURRET_WIRE_VERSION;
    assert(C1TW_Valid(&gun,200));
    gun.cod1TurretRecovery.weight=1;
    assert(!C1TW_Valid(&gun,200));
    gun.cod1TurretAnimated=1;
    for(int i=0;i<=100;i++){
        gun.cod1TurretRecovery.phase=i/100.f;
        assert(C1TW_Valid(&gun,200));
        assert(gun.cod1TurretActorCurrent[0][0]==gun.cod1TurretRecovery.phase);
        assert(gun.cod1TurretActorCurrent[0][1]==1);
    }
    gun.cod1TurretActorVersion=1;assert(!C1TW_Valid(&gun,200));
    gun.cod1TurretActorVersion=0;gun.cod1TurretRecovery.weight=0;assert(!C1TW_Valid(&gun,200));
    gun.cod1TurretWeights[0]=1;assert(C1TW_Valid(&gun,200));
    gun.cod1TurretRecovery.phase=-1;assert(!C1TW_Valid(&gun,200));
    gun.cod1TurretRecovery.phase=0;gun.cod1TurretRecovery.weight=1.1f;assert(!C1TW_Valid(&gun,200));
    gun.cod1TurretRecovery.weight=0;gun.cod1TurretVersion=2;assert(!C1TW_Valid(&gun,200));
    check(90,0,0,1);
    check(89,0,0,0);
    check(88,0,0,0);
    check(87,0,0,0);
    check(86,0,0,0);
    check(77,0,0,0);
    check(-1,0,0,0);
    check(90,1,0,0);
    check(90,0,-1,0);
    check(90,0,0,1);
    assert(accept(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t))==90);
    puts("PASS campaign ABI 90 and stale GAME rejection before capabilities");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(fixture(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/I", GAME, "/I", GAME / "cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/game/cod1_gsc", "/I", ROOT / "src/qcommon",
                        "test.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
