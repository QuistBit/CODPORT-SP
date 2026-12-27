"""MSVC x86 regression for local inventory ownership, reserve sharing and low ammo."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage


def function(source, signature):
    start = source.index(signature)
    return source[start:source.index("\n}", start)+2]


def main(args, override=None, directory=None):
    state = override or (ROOT / "src/cgame/cg_playerstate.c").read_text("utf-8")
    bg = (ROOT / "tools/source-revisions/campaign/src/game/bg_misc.c").read_text("utf-8")
    with tempfile.TemporaryDirectory(prefix="teamhud_ammo_", dir=directory) as tmp:
        work = stage(Path(tmp))
        inventory = (work / "../game/bg_cod1_inventory.h").read_text("utf-8")
        names = re.findall(r'case\s+WP_\w+\s*:\s*name\s*=\s*("[\w-]+")',
                           function(inventory, "static int CW_WeaponRoot("))
        assert len(names) >= 28
        # The real item table includes the RTCW carrier indices and SP aliases.
        table = bg[bg.index("gitem_t bg_itemlist[]"):bg.index("int bg_numItems =")]
        data = "\n".join([table, function(bg, "weapon_t BG_FindAmmoForWeapon("),
                          function(bg, "weapon_t BG_PlayerAmmoIndex("),
                          function(state, "void CG_CheckAmmo( void ) {")])
        test = PROBE.replace("/*definitions*/",data).replace("/*names*/",",".join(names))
        (work / "test.c").write_text(test,encoding="utf-8")
        cmd = ["cl","/nologo","/std:c11","/MT","/W3","/DNDEBUG","/DWIN32","/D_WINDOWS",
               "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/I.","/I../game","/I../renderer"]
        cmd += ["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(cmd + ["test.c","../game/q_math.c","../game/q_shared.c",
                              "/link","/OPT:REF","/incremental:no"],cwd=work,check=True)
        subprocess.run([work / "test.exe"],cwd=work,check=True)


PROBE = r'''
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "../game/bg_cod1_inventory.h"
#include <stdio.h>
cg_t cg;
cgs_t cgs;
static int sounds,failures;
static snapshot_t snap;
void QDECL Com_Error(int n,const char *msg,...){abort();}
void QDECL Com_Printf(const char *msg,...){abort();}
void trap_S_StartLocalSound(sfxHandle_t sfx,int channel) {
    if(sfx!=37 || channel!=CHAN_LOCAL_SOUND)abort();
    sounds++;
}
/*definitions*/

static void reset(int wp) {
    memset(&snap,0,sizeof(snap));
    cg.snap=&snap;cg.lowAmmoWarning=0;sounds=0;
    if(wp!=WP_NONE)COM_BitSet(snap.ps.weapons,wp);
}
static int check(int index,int warning,int sound) {
    CG_CheckAmmo();
    if(cg.lowAmmoWarning==warning && sounds==sound)return 1;
    printf("case %d: warning=%d sounds=%d expected %d/%d\n",
           index,cg.lowAmmoWarning,sounds,warning,sound);
    failures++;return 0;
}
int main(void) {
    const char *names[]={/*names*/};
    int i,high=0,managed=0,distinct=0,shared=0,aliases=0,okHigh=0;
    int pairs[][2]={
        {WP_KAR98K_PAVLOV,WP_KAR98K},{WP_M1CARBINE_MEDIC,WP_M1CARBINE},
        {WP_STEN_ENGINEER,WP_STEN},{WP_BROWNING30CAL,WP_BAR}
    };
    cgs.media.noAmmoSound=37;
    cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=qtrue;
    for(i=0;i<sizeof(names)/sizeof(names[0]);i++){
        if(cwCount>=CW_MAX_DEFS || strlen(names[i])>=sizeof(cwDefs[0].name))abort();
        strcpy(cwDefs[cwCount++].name,names[i]);
    }
    reset(WP_NONE);check(0,0,0);
    for(i=WP_FIRST;i<WP_NUM_WEAPONS;i++){
        int reserve,passed;
        if(!CW_WeaponDef(i))continue;
        managed++;
        reset(i);
        reserve=BG_PlayerAmmoIndex(&snap.ps,i);
        if(reserve<=0 || reserve>=MAX_WEAPONS)abort();
        if(reserve!=BG_FindAmmoForWeapon(i))distinct++;
        snap.ps.ammo[reserve]=5;
        passed=check(i,0,0);
        if(i>=32){high++;okHigh+=passed;}
    }
    for(i=0;i<sizeof(pairs)/sizeof(pairs[0]);i++){
        int variant=pairs[i][0],base=pairs[i][1];
        reset(variant);COM_BitSet(snap.ps.weapons,base);
        if(BG_PlayerAmmoIndex(&snap.ps,variant)!=base)abort();
        snap.ps.ammo[base]=3;
        shared+=check(100+variant,1,1);
        check(200+variant,1,1);
        snap.ps.ammo[base]=0;check(300+variant,2,1);
        snap.ps.ammo[base]=5;check(400+variant,0,1);
    }
    /* A low word bit must not confer ownership of the weapon 32 slots up. */
    reset(WP_LUGER);
    if(WP_LUGER+32!=WP_BAR)abort();
    snap.ps.ammo[WP_BAR]=5;aliases+=check(501,2,1);
    snap.ps.ammo[WP_LUGER]=4;aliases+=check(502,1,1);
    /* Unmanaged actors and builds with no loaded definitions keep donor indices. */
    reset(WP_MP40);snap.ps.aiChar=1;
    snap.ps.ammo[BG_FindAmmoForWeapon(WP_MP40)]=5;check(601,0,0);
    cwCount=0;reset(WP_MP40);
    snap.ps.ammo[BG_FindAmmoForWeapon(WP_MP40)]=5;check(602,0,0);
    reset(WP_MP40);check(603,2,1);
    printf("managed=%d high=%d/%d distinct=%d shared=%d/4 alias=%d/2 failures=%d\n",
           managed,okHigh,high,distinct,shared,aliases,failures);
    return failures || high<18 || managed<28 || !distinct;
}
'''


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    main(parser.parse_args())
