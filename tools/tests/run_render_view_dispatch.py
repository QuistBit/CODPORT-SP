"""Verify native SP view, reload and flash dispatch through failed weapon switches."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage


def source(work):
    weapons = (work / "cg_weapons.c").read_text(encoding="utf-8")
    view = (work / "cg_cod1_viewmodel.h").read_text(encoding="utf-8")

    def routine(signature):
        start = view.index(signature)
        return view[start:view.index("\n}",start)+2]

    def dispatch(begin, end, reached):
        start = weapons.index(begin)
        return weapons[start:weapons.index(end,start)] + f"{reached}++;\n}}"

    return "\n".join((
        PREFIX,
        routine("static qboolean CG_Cod1ViewReady("),
        routine("static qboolean CG_Cod1SelectViewWeapon("),
        routine("qboolean CG_Cod1ReloadEvent("),
        DRAW,
        dispatch("void CG_AddViewWeapon( playerState_t *ps )", "// drop gun lower at higher fov", "donorModel"),
        dispatch("void CG_FireWeapon( centity_t *cent )", "// lightning gun only does this", "donorFire"),
        TEST,
    ))


def main(args, changes=None, directory=None):
    with tempfile.TemporaryDirectory(prefix="teamhud_dispatch_",dir=directory) as tmp:
        work = stage(Path(tmp))
        for path, content in (changes or {}).items():
            (work / Path(path).name).write_text(content,encoding="utf-8")
        if not (work / "cg_weapons.c").exists():
            shutil.copyfile(ROOT / "tools/source-revisions/campaign/src/cgame/cg_weapons.c",
                            work / "cg_weapons.c")
        (work / "probe.c").write_text(source(work), encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32",
               "/D_WINDOWS", "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy",
               "/I.", "/I../game", "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        if args.compile_units:
            subprocess.run(cmd + ["/c","cg_weapons.c"],cwd=work,check=True)
        subprocess.run(cmd + ["/wd4101","probe.c","/link","/OPT:REF","/incremental:no"],
                       cwd=work,check=True)
        subprocess.run([work / "probe.exe"],cwd=work,check=True)


PREFIX = r'''
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
#include "cg_cod1_render_test.h"
#include "../game/bg_cod1_viewprofile.h"
#include "../game/bg_cod1_fire_event.h"
#include <stdio.h>
cg_t cg;
cgs_t cgs;
vmCvar_t cg_brassTime,cg_drawGun;
weaponInfo_t cg_weapons[MAX_WEAPONS];
qboolean cg_renderTestActive;
static snapshot_t snapshot;
static int hWeaponSnd=77;
static int donorModel,donorFire,muzzles,lastMuzzle,lastFamily,played,registration,sounds,aliasWeapon;
static int recoil,world,failures;
static int cg_cod1ActiveRoot,cg_cod1ViewModel,cg_cod1GunTime,cg_cod1ShotTime,cg_cod1LastShot;
typedef struct {
    int model,hands,muzzleFx,switchSound,emptyReloadSound,extraSound[CW_VIEW_EXTRA],reloadSound;
} cgCod1ViewAssets;
static cgCod1ViewAssets cg_cod1Views[CW_MAX_DEFS];
#define CHECK(cond) do {if(!(cond)){printf("FAILED line %d: %s\n",__LINE__,#cond);failures++;}}while(0)

static qboolean CG_Cod1ViewReady(const cgCod1ViewAssets *v,int requested);
static void CG_Cod1ResetSway(void){}
static int CG_Cod1SwayVisible(const playerState_t *ps){return 1;}
qboolean CG_RenderTestFirstPerson(void){return qfalse;}
void CG_RegisterWeapon(int w){}
void QDECL CG_Error(const char *msg,...){abort();}
static qboolean CG_Cod1RegisterViewWeapon(weaponInfo_t *w,const cwDef_t *d){
    if(!registration)return qfalse;
    cg_cod1Views[CW_Find(d->name)].model=9;return qtrue;
}
static void CG_Cod1BindView(int root){
    cg_cod1ActiveRoot=root;cg_cod1ViewModel=cg_cod1Views[root].model;
}
static void CG_WeaponFireRecoil(int weapon){recoil++;}
static qboolean CG_Cod1WorldFire(const entityState_t *e){return world;}
static qboolean CG_Cod1PlayFireAlias(const entityState_t *e,qboolean last){aliasWeapon=e->weapon;return qtrue;}
static void CG_MachineGunEjectBrass(centity_t *cent){abort();}
void CG_Cod1EfxMuzzleShot(int fx,int family){muzzles++;lastMuzzle=fx;lastFamily=family;}
void trap_S_StartSound(vec3_t origin,int n,int channel,sfxHandle_t sound){sounds++;played=sound;}
'''

DRAW = r'''
static qboolean CG_Cod1DrawViewWeapon(void){
    return CG_Cod1SelectViewWeapon(&cg.predictedPlayerState);
}
'''

TEST = r'''
static void add(const char *name,int family,const char *type){
    int i=cwCount;
    char data[80];
    int n=snprintf(data,sizeof(data),"WEAPONFILE\\weaponType\\%s",type);
    CHECK(CW_Parse(cwDefs+i,name,data,n)>0);
    cwFamilyRoot[i]=family;cwCount++;
    cg_cod1Views[i].reloadSound=70+i;cg_cod1Views[i].muzzleFx=50+i;
}
static void reset(void){
    cg_cod1ActiveRoot=2;cg_cod1ViewModel=33;cg_cod1ShotTime=-10000;cg_cod1LastShot=0;
    sounds=played=recoil=muzzles=lastMuzzle=aliasWeapon=lastFamily=donorModel=donorFire=0;
}
int main(void){
    static centity_t player;
    playerState_t *ps=&cg.predictedPlayerState;
    entityState_t *e=&player.currentState;
    add("bar",0,"bullet");add("bar_slow",0,"bullet");add("mp40",2,"bullet");
    add("fraggrenade",3,"grenade");add("panzerfaust",4,"projectile");
    cwDefs[0].altIndex=1;cwDefs[1].altIndex=0;
    cgs.cod1MapEntities=qtrue;cgs.gametype=GT_SINGLE_PLAYER;
    cg.snap=&snapshot;cg.snap->ps.clientNum=ps->clientNum=e->number=e->clientNum=3;
    cg_drawGun.integer=1;cg.time=1234;e->event=EV_FIRE_WEAPON;
    ps->weapon=e->weapon=WP_BAR;ps->stats[STAT_COD1_MODE]=CW_ModeBit(WP_BAR);
    reset();CG_AddViewWeapon(ps);
    CHECK(!donorModel && cg_cod1ActiveRoot==-1 && !cg_cod1ViewModel);
    reset();CG_FireWeapon(&player);
    printf("rejected alternate: muzzle=%d family=%d ",lastMuzzle,lastFamily);
    CHECK(!muzzles && cg_cod1ActiveRoot==-1 && cg_cod1ShotTime==-10000 && !donorFire);
    reset();CHECK(CG_Cod1ReloadEvent(&player,1));CHECK(!sounds && !played);
    printf("reload=%d ",played);
    registration=1;reset();CG_AddViewWeapon(ps);CHECK(!donorModel && cg_cod1ActiveRoot==1);
    CG_FireWeapon(&player);
    CHECK(muzzles==1 && lastMuzzle==51 && lastFamily==1 && cg_cod1ShotTime==1234 && !donorFire);
    CHECK(CG_Cod1ReloadEvent(&player,1) && sounds==1 && played==71);
    ps->stats[STAT_COD1_MODE]=0;CG_FireWeapon(&player);
    CHECK(muzzles==2 && lastMuzzle==50 && lastFamily==1 && cg_cod1ActiveRoot==0);
    ps->weapon=e->weapon=WP_COLT;
    reset();CG_AddViewWeapon(ps);CG_FireWeapon(&player);
    CHECK(!donorFire && !donorModel && !muzzles && !recoil);
    CHECK(CG_Cod1ReloadEvent(&player,1) && !sounds);
    printf("unmapped: donorView=%d donorFire=%d ",donorModel,donorFire);
    reset();e->eventParm=5;CG_FireWeapon(&player);e->eventParm=0;
    CHECK(aliasWeapon==WP_PANZERFAUST && !muzzles && !donorFire);
    reset();world=1;CG_FireWeapon(&player);world=0;CHECK(!donorFire && !muzzles && !recoil);
    reset();cg.snap->ps.persistant[PERS_HWEAPON_USE]=1;CG_FireWeapon(&player);
    CHECK(sounds==1 && played==77 && !donorFire);cg.snap->ps.persistant[PERS_HWEAPON_USE]=0;
    reset();cgs.cod1MapEntities=qfalse;CG_AddViewWeapon(ps);CG_FireWeapon(&player);
    CHECK(donorModel==1 && donorFire==1 && recoil==1 && !CG_Cod1ReloadEvent(&player,1));
    reset();cgs.cod1MapEntities=qtrue;cgs.gametype=GT_WOLF;CG_AddViewWeapon(ps);CG_FireWeapon(&player);
    CHECK(donorModel==1 && donorFire==1 && recoil==1);
    printf("controls failures=%d\n",failures);
    return failures!=0;
}
'''


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    main(options())
