#!/usr/bin/env python3
"""Exercise retained SP mode selection with real prediction and HUD submission.

The x86 fixture runs the alternate-fire edge, selects a second weapon and
selects the first again. --main or --manifest streams installed SP WeaponDefs
into the test. Without either argument, use a small synthetic registry.
"""
from pathlib import Path
import subprocess
import tempfile

import run_campaign_bound_prediction_test as prediction
import run_render_inventory_empty_variant as inventory
from run_render_inventory_fire_event import read
from run_render_inventory_quiet import function
from run_render_inventory_selection import definitions, options
from run_render_material_efx_sampling import stage


def payload(args):
    if args.main or args.manifest:
        return definitions(args)

    def word(n):
        return n.to_bytes(4,"little")

    def field(s):
        return word(len(s))+s.encode("ascii")

    base=(r"WEAPONFILE\weaponSlot\primary\weaponType\bullet\clipSize\12\maxAmmo\60"
          r"\dropTime\0.32\raiseTime\0.24\altSwitchTime\0.15")
    data={"mp40":base+r"\displayName\test_mp40\hudIcon\mp40"}
    for w in ("bar","mp44","fg42","ppsh","thompson"):
        alt=w+"_test"
        weapon=base+r"\displayName\test_"+w
        data[w]=weapon+rf"\altWeapon\{alt}\hudIcon\{w}\modeIcon\primary\modeName\standard"
        data[alt]=weapon+rf"\altWeapon\{w}\hudIcon\{alt}\modeIcon\other\modeName\alternate"
    return word(len(data))+b"".join(field(k)+field(v) for k,v in sorted(data.items()))


def source(override=None):
    hud=override or read("cgame/cg_cod1_hud.h")
    reg=hud.rindex("for(i=0;i<CW_Count()",0,hud.index("codHud.modeIcons[i]="))
    loader=inventory.source()
    loader=loader[loader.index("static struct {char name[64],text[CW_TEXT_SIZE]"):loader.index("static playerState_t *setup(")]
    return "\n".join((
        prediction.CLIENT.split("@ADJUST@")[0],
        function(read("cgame/cg_ents.c"),"void CG_AdjustPositionForMover("),
        '#include <fcntl.h>\n#include <io.h>\n#include "../game/bg_cod1_inventory.h"',
        hud[:hud.index('#include "cg_cod1_scope.h"')],
        hud[hud.index("typedef struct {"):hud.index("void CG_Cod1HudReset(")],
        STUBS,loader,
        hud[hud.index("static float CodHud_Scale("):hud.index("static int CodHud_Init(")],
        "static void materials(void){ int i;",
        hud[reg:hud.index("codHud.stance[0]=",reg)],"}",
        function(hud,"static float CodHud_WeaponNameAlpha("),
        function(hud,"static const char *CodHud_WeaponPart("),
        hud[hud.index("/* Retail cgame (0x3002b520)"):hud.index("/* CGAME 10670")],
        function(hud,"static void CodHud_Draw("),
        TEST,
    ))


STUBS=r"""
#define CHECK(x) do{if(!(x)){printf("line %d %s\n",__LINE__,#x);exit(2);}}while(0)
vmCvar_t cg_hudAlpha,cg_drawStatus;
static const char *paths[CW_MAX_DEFS*4+1];
static int pathCount,mainIcon[2],secondary,modeIcon,icons;
static char label[256];
static snapshot_t first;
const char *CG_Cod1LocaleLookup(const char *s){return s;}
const char *CG_translateString(const char *s){return s;}
static const char *CG_Cod1KeyLabel(int key,char *out,int n){out[0]=0;return out;}
int trap_Key_GetKey(const char *s){return 0;}
void trap_Cvar_VariableStringBuffer(const char *name,char *out,int size){Q_strncpyz(out,"0",size);}
void trap_R_SetColor(const float *rgba){}
qhandle_t trap_R_RegisterShaderNoMip(const char *s){
    int i;
    for(i=1;i<=pathCount;i++)if(!Q_stricmp(paths[i],s))return i;
    CHECK(pathCount<CW_MAX_DEFS*4);
    paths[++pathCount]=s;
    return pathCount;
}
void trap_R_DrawStretchPic(float x,float y,float w,float h,float a,float b,float c,float d,qhandle_t shader){
    if(!shader)return;
    if(y==10){CHECK(icons<2);mainIcon[icons++]=shader;}
    else if(y>=42 && y<=74 && h==32){CHECK(!secondary);secondary=shader;}
    else if(y==430.375f && w==20 && h==20){CHECK(!modeIcon);modeIcon=shader;}
}
static float CodHud_TextWidth(const char *s,float scale){return (float)strlen(s);}
static void CodHud_Text(float x,float y,const char *s,float scale){}
static void CodHud_TextAlpha(float x,float y,const char *s,float scale,float alpha){
    if(y==446 && alpha>0)Q_strncpyz(label,s,sizeof(label));
}
static void CodHud_Compass(void){}
static void CodHud_Scope(void){}
static void CodHud_Crosshair(const playerState_t *ps){}
static void CodHud_FriendlyFire(const playerState_t *ps){}
"""


TEST=r"""
static int cases,holstered,returning,wrongSmall,wrongLarge,wrongAlt,wrongMode,wrongName;
static int exact(const char *key,const cwDef_t *d,int shader){
    const char *path=CW_String(d,key);
    return (!*path && !shader) || (shader>0 && shader<=pathCount && !Q_stricmp(paths[shader],path));
}
static void checkHud(int w,int slot,const cwDef_t *current,int phase){
    playerState_t before=first.ps,prior=cg.predictedPlayerState;
    const cwDef_t *selected=phase==1?CW_WeaponDef(WP_MP40):current;
    const cwDef_t *other=CW_Get(selected->altIndex);
    const char *mode=CW_String(selected,"modeName");
    char expected[256];
    int alt=current!=CW_WeaponDef(w);
    int which=slot==CW_SLOT_PRIMARY?1:0;
    int a,b,c,d,e;
    secondary=modeIcon=icons=0;label[0]=0;
    CodHud_Draw();
    CHECK(!memcmp(&before,&first.ps,sizeof(before)) && !memcmp(&prior,&cg.predictedPlayerState,sizeof(prior)));
    CHECK(icons==2 && exact("hudIcon",CW_WeaponDef(WP_MP40),mainIcon[1-which]));
    Com_sprintf(expected,sizeof(expected),"%s%s%s",CW_String(selected,"displayName"),*mode?" / ":"",mode);
    a=phase==1 && !exact("hudIcon",current,mainIcon[which]);
    b=phase==2 && !exact("hudIcon",current,mainIcon[which]);
    c=other?!exact("hudIcon",other,secondary):secondary!=0;
    d=!exact("modeIcon",selected,modeIcon);
    e=strcmp(expected,label)!=0;
    if(phase==0 || !alt){
        CHECK(exact("hudIcon",current,mainIcon[which]) && !c && !d && !e);
    }else{
        if(phase==1)++holstered;else ++returning;
        wrongSmall+=a;wrongLarge+=b;wrongAlt+=c;wrongMode+=d;wrongName+=e;
    }
    ++cases;
}
static void tick(int w,int button){
    first.serverTime=first.ps.commandTime;
    cg.oldTime=cg.time;cg.time=first.ps.commandTime+20;
    latest=2;
    ring[1].serverTime=first.ps.commandTime;
    ring[1].weapon=first.ps.weapon;
    ring[1].wbuttons=WBUTTON_COD1_STANCE;
    ring[2]=ring[1];ring[2].serverTime=cg.time;ring[2].weapon=w;ring[2].buttons=button;
    CG_PredictPlayerState();
    CHECK(cg.predictedPlayerState.commandTime==cg.time);
    first.ps=cg.predictedPlayerState;
    BG_PlayerStateToEntityState(&first.ps,&cg.predictedPlayerEntity.currentState,qfalse);
}
static void ready(int w,int button){
    int i;
    for(i=0;i<80;i++){
        tick(w,i?0:button);
        if(first.ps.weapon==w && first.ps.weaponstate==WEAPON_READY && first.ps.weaponTime<=0)return;
    }
    CHECK(0);
}
static void cycle(int w,int slot,int alternate){
    playerState_t *ps=&first.ps;
    const cwDef_t *root=CW_WeaponDef(w),*other=CW_Get(root->altIndex);
    const cwDef_t *current=alternate?other:root;
    CHECK(root && other && CW_Get(other->altIndex)==root);
    CHECK(strcmp(CW_String(root,"hudIcon"),CW_String(other,"hudIcon")));
    CHECK(strcmp(CW_String(root,"modeIcon"),CW_String(other,"modeIcon")));
    CHECK(strcmp(CW_String(root,"modeName"),CW_String(other,"modeName")));
    memset(&cg,0,sizeof(cg));memset(&first,0,sizeof(first));memset(ring,0,sizeof(ring));
    memset(&codHud,0,sizeof(codHud));materials();
    ps->commandTime=1000;ps->pm_type=PM_NORMAL;ps->stats[STAT_HEALTH]=ps->stats[STAT_MAX_HEALTH]=100;
    ps->groundEntityNum=ENTITYNUM_NONE;ps->gravity=800;ps->speed=190;ps->viewheight=DEFAULT_VIEWHEIGHT;
    ps->weapon=w;ps->weaponstate=WEAPON_READY;
    COM_BitSet(ps->weapons,w);COM_BitSet(ps->weapons,WP_MP40);
    ps->cod1Slots[slot]=w;ps->cod1Slots[3-slot]=WP_MP40;
    ps->ammoclip[BG_FindClipForWeapon(w)]=ps->ammoclip[BG_FindClipForWeapon(WP_MP40)]=5;
    ps->stats[STAT_COD1_MODE]|=COD1_BLOCK_AUTO_PICKUP;
    cg.predictedPlayerState=*ps;cg.validPPS=qtrue;
    BG_PlayerStateToEntityState(ps,&cg.predictedPlayerEntity.currentState,qfalse);
    cg.snap=&first;cg.time=cg.weaponSelectTime=1000;cg.weaponSelect=w;
    ready(w,alternate?BUTTON_GESTURE:0);
    CHECK(CW_PSDef(ps)==current);
    checkHud(w,slot,current,0);
    cg.weaponSelect=WP_MP40;cg.weaponSelectTime=cg.time;
    ready(WP_MP40,0);
    CHECK(CW_PSDef(ps)==CW_WeaponDef(WP_MP40));
    CHECK(!!(ps->stats[STAT_COD1_MODE]&CW_ModeBit(w))==alternate);
    checkHud(w,slot,current,1);
    cg.weaponSelect=w;cg.weaponSelectTime=cg.time;
    tick(w,0);
    CHECK(ps->weapon==WP_MP40 && ps->weaponstate==WEAPON_DROPPING);
    checkHud(w,slot,current,2);
    ready(w,0);
    CHECK(CW_PSDef(ps)==current);
    checkHud(w,slot,current,0);
}
int main(void){
    const int test[]={WP_BAR,WP_THOMPSON,WP_MP44,WP_PPSH,WP_FG42};
    int i,slot,alt;
    load();
    cgs.cod1MapEntities=qtrue;cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    cgs.glconfig.vidWidth=640;cgs.glconfig.vidHeight=480;
    cg_hudAlpha.value=1;cg_drawStatus.integer=1;
    pmove_fixed.integer=0;pmove_msec.integer=8;
    cg_errorDecay.integer=100;cg_errorDecay.value=100;
    bg_prone_yawcap.integer=85;bg_prone_softyawedge.integer=1;
    for(i=0;i<sizeof(test)/sizeof(*test);i++)for(slot=1;slot<=2;slot++)for(alt=0;alt<2;alt++)
        cycle(test[i],slot,alt);
    printf("files=%d frames=%d holstered=%d returning=%d incorrect_small=%d large=%d second=%d modeIcon=%d modeName=%d\n",
        files,cases,holstered,returning,wrongSmall,wrongLarge,wrongAlt,wrongMode,wrongName);
    CHECK(cases==80 && holstered==10 && returning==10);
    return (wrongSmall||wrongLarge||wrongAlt||wrongMode||wrongName);
}
"""


def run(args,override=None,directory=None,expected=0):
    data=payload(args)
    flags=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory(prefix="inventory_hud_",dir=directory) as tmp:
        host=Path(tmp)
        work=stage(host)
        units=("cgame/cg_predict.c","game/bg_pmove.c","game/bg_slidemove.c",
               "game/bg_misc.c","game/cod_jump_land.c","game/cod_step.c")
        for rel in units:
            (host / rel).write_text(read(rel),encoding="utf-8")
        (work / "test.c").write_text(source(override),encoding="utf-8")
        cmd=["cl","/nologo","/std:c11","/MT","/W3","/fp:precise","/DWIN32","/D_WINDOWS",
             "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/Gw","/I.","/I../game",
             "/I../renderer","/I../qcommon",*flags,"test.c",*(host/p for p in units),
             "../game/q_math.c","../game/q_shared.c","/link","/OPT:REF","/incremental:no"]
        subprocess.run(cmd,cwd=work,check=True)
        status=subprocess.run([work / "test.exe"],cwd=work,input=data)
        if status.returncode!=expected:
            raise SystemExit("test failed "+str(status.returncode))


if __name__=="__main__":
    run(options())
