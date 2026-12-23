"""Receive the three HUD packet variants and draw timed localized text in CGAME.
Pass ordered --pak archives to read original English StringEd and font resources.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_cod1_script_hud.h"
void QDECL Com_Printf(const char*fmt,...){(void)fmt;}
void QDECL Com_Error(int n,const char*fmt,...){abort();}
static const char *args[COD1_SCRIPT_HUD_MAX_ARGC];
static char marker[COD1_SCRIPT_HUD_MARKER_BYTES],rendered[8192];
static int argc_,active,quads,pics,opened,cgIntroMusicPending,interrupted;
static float firstX,firstY,lastAlpha;
vec4_t g_color_table[8];
static struct {int gametype;struct {int vidWidth,vidHeight;}glconfig;} cgs;
static struct {int time,snap;}cg;
static FILE *file;
static int trap_FS_FOpenFile(const char *path,int *f,int mode){
    long n;
    assert(!file&&mode==FS_READ);*f=0;
    file=fopen(path,"rb");if(!file)return -1;
    fseek(file,0,SEEK_END);n=ftell(file);rewind(file);
    *f=1;opened++;return (int)n;
}
static void trap_FS_Read(void*out,int size,int f){assert(f==1&&file&&size>0&&(int)fread(out,1,size,file)==size);}
static void trap_FS_FCloseFile(int f){assert(f==1&&file);fclose(file);file=NULL;}
static void trap_Cvar_Register(vmCvar_t*v,const char*k,const char*d,int flags){v->value=(float)atof(d);}
static void trap_Cvar_Update(vmCvar_t*v){(void)v;}
static void trap_Cvar_VariableStringBuffer(const char*k,char*out,int n){
    Q_strncpyz(out,!strcmp(k,"loc_language")?"0":"english",n);
}
static int trap_Argc(void){return argc_;}
static void trap_Argv(int i,char*b,int cap){assert(i<argc_);Q_strncpyz(b,args[i],cap);}
static const char*CG_ConfigString(int k){assert(k==CS_COD1_SCRIPT_HUD);return marker;}
static int trap_R_RegisterShaderNoMip(const char*key){assert(key&&*key);return 7;}
static void trap_R_SetColor(const float*c){active=!!c;if(c)lastAlpha=c[3];}
static void trap_R_DrawStretchPic(float x,float y,float w,float h,float a,float b,float u,float v,int shader){
    assert(active&&shader==7&&isfinite(x)&&isfinite(y)&&w>=0&&h>=0);
    if(!quads){firstX=x;firstY=y;}
    quads++;if(interrupted)cg.time++;
}
static void CG_DrawPic(float x,float y,float w,float h,int material){assert(material==7&&active);pics++;}
static void CG_Cod1IntroMusicFrame(void){}
static void CG_Printf(const char*fmt,...){abort();}
static const char*CG_Cod1PromptLocalize(const char*k){return k;}
#include "cg_cod1_locale.h"
@LOCALIZE@
@DRAW@
static void send(const cod1ScriptHud_t*s,int expected){
    char command[COD1_SCRIPT_HUD_PACKET_BYTES],*p;
    assert(CH_Encode(command,sizeof(command),s));
    p=command;argc_=0;
    while(p){
        assert(argc_<COD1_SCRIPT_HUD_MAX_ARGC);
        args[argc_++]=p;p=strchr(p,' ');if(p)*p++=0;
    }
    assert(argc_==expected);
    CG_Cod1HudElementsCommand();
}
static void paint(int time,int count){
    cg.time=time;quads=pics=0;rendered[0]=0;
    CHC_DrawIntro(cgCod1HudElements.incarnation,cgCod1HudElements.epoch,time);
    assert(!file&&!active);
    if(count)assert(quads&&quads==(int)(2*strlen(rendered))&&!strstr(rendered,"%s"));
    else assert(!quads);
}
int main(void){
    static const char *labels[]={"PAVLOV_REINFORCEMENTS_ARRIVING","PEGASUSDAY_REINFORCEMENTS_ARRIVING","POWCAMP_TIMER"};
    cod1ScriptHud_t s={0};
    cg.snap=1;cg.time=500;cgs.gametype=GT_SINGLE_PLAYER;cgs.glconfig.vidWidth=640;cgs.glconfig.vidHeight=480;
    CG_Cod1HudElementsReset(qtrue);assert(CH_Marker(marker,sizeof(marker),7));
    CG_Cod1HudElementsConfigChanged(CS_COD1_SCRIPT_HUD);
    s.epoch=7;s.owner=3;s.sequence=1;s.alive=1;s.index=255;s.generation=1;s.font_scale=1;s.alpha=255;
    s.server_time=500;
    send(&s,18);paint(500,0);assert(cgCod1HudElements.sequence==1);
    s.content=1;strcpy(s.text,"black");s.width=640;s.height=480;s.sequence++;
    send(&s,26);paint(500,0);assert(pics==1&&CG_Cod1HudElementsOwnsPregameFade());
    s.content=4;s.timer_end=62000;s.text[0]=0;s.width=s.height=0;
    s.x=460;s.y=150;s.align_y=1;
    for(int i=0;i<3;i++){
        strcpy(s.label,labels[i]);s.sequence++;send(&s,32);
        paint(1000,1);assert(strstr(rendered,"1:01")&&!strstr(rendered,labels[i]));
        paint(61999,1);assert(strstr(rendered,"0:01"));
        paint(62000,1);assert(strstr(rendered,"0:00"));
    }
    assert(opened>=4);
    s.content=2;s.label[0]=0;strcpy(s.text,"A");s.timer_end=0;
    s.from_x=100;s.from_y=100;s.x=300;s.y=200;s.move_start=62000;s.move_ms=2000;
    s.fade_start=62000;s.fade_ms=2000;s.from_alpha=255;s.alpha=0;s.sequence++;
    send(&s,32);paint(62000,1);assert(lastAlpha==1);
    float x0=firstX,y0=firstY;
    paint(63000,1);assert(fabs(firstX-x0-100)<.01&&fabs(firstY-y0-50)<.01&&lastAlpha==.5f);
    paint(64000,0);
    s.alpha=255;send(&s,32);paint(64000,0);
    s.sequence++;s.epoch=6;send(&s,32);paint(64000,0);
    s.epoch=7;s.sequence++;s.generation=2;send(&s,32);paint(64000,1);
    s.sequence++;s.generation=1;s.alive=0;send(&s,32);paint(64000,1);
    interrupted=1;cg.time=64000;quads=0;CHC_DrawIntro(cgCod1HudElements.incarnation,7,cg.time);
    assert(!active&&quads==1&&!chfBusy);interrupted=0;
    s.generation=2;s.sequence++;send(&s,32);paint(64001,0);
    marker[0]=0;CG_Cod1HudElementsConfigChanged(CS_COD1_SCRIPT_HUD);
    assert(!cgCod1HudElements.epoch&&!chfFonts[0].ready);
    printf("PASS CGAME 3 labels, 9 timer renders, glyph motion, fade, retirement, stale epochs and generations, %d file loads\n",opened);
    return 0;
}
"""


def source():
    def read(name):
        return (ROOT / "src/cgame" / name).read_text(encoding="utf-8")
    objectives = read("cg_cod1_objectives.h")
    localized = objectives[objectives.index("static const char *CG_Cod1LocalizeComposed("):
                           objectives.index("static float CG_Cod1ObjectiveText(")]
    hud = read("cg_cod1_hud_elements.inc")
    draw = (hud[:hud.index("static void CHC_Needle(")]
            + hud[hud.index("static void CHC_Position("):hud.index("void CG_Cod1HudElementsDraw(")])
    font = read("cg_cod1_hud_font.inc")
    mark = "CHF_Compose(text,sizeof(text),label,localized);"
    assert font.count(mark) == 1
    font = font.replace(mark, mark + "strcpy(rendered,text);")
    draw = draw.replace('#include "cg_cod1_hud_font.inc"', font)
    return CHECK.replace("@LOCALIZE@", localized).replace("@DRAW@", draw)


def files(work, archives):
    keys = ["fonts/fontimage_12.dat"] + [f"localizedstrings/english/{p}.str"
                                       for p in ("pavlov", "pegasusday", "powcamp")]
    if archives:
        for path in archives:
            with zipfile.ZipFile(path) as pak:
                for name in pak.namelist():
                    key = name.replace("\\", "/").lower()
                    if key in keys:
                        target = work / key
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(pak.read(name))
        assert all((work / key).is_file() for key in keys)
        return
    (work / "fonts").mkdir()
    font = bytearray(20552)
    for i in range(32, 127):
        struct.pack_into("<3fii4f", font, i*80+8, 8, 0, 9, 8, 9, 0, 0, 1, 1)
        struct.pack_into("<6s", font, i*80+48, b"glyph")
    struct.pack_into("<ff", font, 20480, 1, 10)
    (work / keys[0]).write_bytes(font)
    for i, key in enumerate(keys[1:]):
        target = work / key
        target.parent.mkdir(parents=True, exist_ok=True)
        name = "TIMER" if i == 2 else "REINFORCEMENTS_ARRIVING"
        label = ("Test ", "Time %s", "T %s /")[i]
        target.write_text(f'REFERENCE {name}\nLANG_ENGLISH "{label}"\n', encoding="ascii")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--pak", type=Path, action="append", default=[])
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        files(path, args.pak)
        (path / "client.c").write_text(source(), encoding="utf-8")
        (path / "q_shared.c").write_bytes((ROOT / "src/game/q_shared.c").read_bytes())
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DCGAMEDLL", "/I", CAMPAIGN / "src/game",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "/I", ROOT / "src/cgame",
                        "client.c", "q_shared.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                       cwd=path, check=True)
        subprocess.run([path / "client.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
