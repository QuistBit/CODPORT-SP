"""Player movement and reliable view limits for a mounted campaign gun."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include "g_local.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_combat.h"
static struct { int gametype,cod1MapEntities; } cgs={GT_SINGLE_PLAYER,1};
static const char *args[]={"cod1turretview","184","0","170","-23","38","-25","45"};
static int argc=8;
int trap_Argc(void){return argc;}
void trap_Argv(int i,char *out,int n){snprintf(out,n,"%s",args[i]);}
static int other;
#define PM_UpdateLean(...) (++other)
#define BG_Cod1PronePitchClamp(...) (++other)
@CODE@
int main(void){
    pmove_t move={0};
    playerState_t ps={0};
    usercmd_t *cmd=&move.cmd;
    move.ps=&ps;
    ps.stats[STAT_HEALTH]=100;
    ps.stats[STAT_COD1_MODE]=COD1_TURRET_WEAPON;
    ps.viewlocked_entNum=184;
    ps.weapon=WP_THOMPSON;
    ps.leanf=8;ps.stats[STAT_COD1_ADS]=1000;
    ps.stats[STAT_COD1_EDGES]=CW_ADS_REQUESTED|CW_ADS_RISING|CW_EDGE_ATTACK|CW_EDGE_MODE;
    cmd->weapon=WP_COLT;
    cmd->forwardmove=cmd->rightmove=cmd->upmove=127;
    cmd->buttons=BUTTON_ATTACK|BUTTON_SPRINT|BUTTON_ACTIVATE|BUTTON_GESTURE;
    cmd->wbuttons=WBUTTON_RELOAD|WBUTTON_ATTACK2|WBUTTON_COD1_STANCE;
    cmd->wolfkick=cmd->cod1StanceTemporary=1;
    PM_Cod1TurretInput(&move);
    assert(!cmd->forwardmove&&!cmd->rightmove&&!cmd->upmove&&!cmd->wolfkick);
    assert(cmd->weapon==WP_THOMPSON&&cmd->buttons==BUTTON_ACTIVATE&&cmd->wbuttons==WBUTTON_COD1_STANCE);
    assert(!ps.leanf&&!ps.stats[STAT_COD1_EDGES]&&!ps.stats[STAT_COD1_ADS]);
    ps.pm_flags=PMF_DUCKED;
    PM_Cod1TurretInput(&move);assert(cmd->upmove<0);
    ps.pm_flags|=PMF_COD1_PRONE;
    PM_Cod1TurretInput(&move);assert(!cmd->upmove&&(cmd->wbuttons&WBUTTON_COD1_PRONE));
    ps.pm_flags=0;
    cmd->angles[0]=ANGLE2SHORT(-55);cmd->angles[1]=ANGLE2SHORT(-167);
    PM_UpdateViewAngles(&ps,cmd,NULL);
    assert(!ps.viewangles[0]&&!ps.viewangles[1]);
    CG_Cod1TurretArc();
    PM_UpdateViewAngles(&ps,cmd,NULL);
    assert(ps.viewangles[0]==-23&&fabsf(ps.viewangles[1]+167)<.01f);
    ps.delta_angles[0]=0;
    cmd->angles[0]=ANGLE2SHORT(49);cmd->angles[1]=ANGLE2SHORT(-120);
    PM_UpdateViewAngles(&ps,cmd,NULL);
    assert(ps.viewangles[0]==38&&ps.viewangles[1]==-145);
    cmd->angles[1]-=ANGLE2SHORT(3);
    PM_UpdateViewAngles(&ps,cmd,NULL);
    assert(fabsf(ps.viewangles[1]+148)<.02f);
    ps.delta_angles[1]=0;
    cmd->angles[1]=ANGLE2SHORT(70);
    PM_UpdateViewAngles(&ps,cmd,NULL);
    assert(ps.viewangles[1]==145&&!other);
    ps.viewlocked_entNum=191;cmd->angles[1]=ANGLE2SHORT(174);
    PM_UpdateViewAngles(&ps,cmd,NULL);assert(ps.viewangles[1]==145);
    ps.viewlocked_entNum=184;
    const char *bad[]={"", "nan", "90junk", "inf", "361", "-1"};
    for(int i=0;i<6;i++){
        args[7]=bad[i];CG_Cod1TurretArc();assert(!cod1TurretArc.gun);
    }
    args[7]="45";argc=7;CG_Cod1TurretArc();assert(!cod1TurretArc.gun);
    argc=8;args[1]="184a";CG_Cod1TurretArc();assert(!cod1TurretArc.gun);
    ps.stats[STAT_COD1_MODE]=0;ps.delta_angles[1]=0;
    PM_UpdateViewAngles(&ps,cmd,NULL);
    assert(other&&fabsf(ps.viewangles[1]-174)<.01f);
    puts("PASS mounted player input, asymmetric arcs, wrap, reversal and stale commands");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pm = (GAME / "bg_pmove.c").read_text(encoding="utf-8")
    cg = (ROOT / "src/cgame/cg_servercmds.c").read_text(encoding="utf-8")
    begin = pm.index("/* The mounted gun owns movement")
    view = pm[begin:pm.index("\n}", pm.index("void PM_UpdateViewAngles(", begin)) + 2]
    begin = cg.index("static void CG_Cod1TurretArc(")
    client = cg[begin:cg.index("\n}", begin) + 2]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "view.c").write_text(CHECK.replace("@CODE@", view + "\n" + client), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        "/I" + str(ROOT / "src/qcommon"), "view.c", ROOT / "src/game/q_math.c",
                        "/link", "/opt:ref", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "view.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
