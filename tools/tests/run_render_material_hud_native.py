"""Offline x86 HUD submission test. Optional local PK3 inputs are streamed to stdin."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

from run_render_material_common import ROOT, archive_paths
from run_render_material_efx_sampling import stage

NAMES = ("bar", "fraggrenade", "panzerfaust", "fg42", "springfield")


def weapons(args):
    # Small synthetic cases exercise both center and side registrations.
    if not args.main and not args.manifest:
        return [("WEAPONFILE\\" + spec).encode("ascii") for spec in (
            r"reticleSide\side\reticleSideSize\8\hipSpreadStandMin\1\hipSpreadMax\6",
            r"reticleCenter\center\reticleCenterSize\32",
            r"reticleSide\arc\reticleSideSize\24\reticleMinOfs\17",
            r"adsOverlayShader\quarter\adsOverlayReticle\FG42\adsOverlayWidth\220\adsOverlayHeight\220",
            r"adsOverlayShader\quarter\adsOverlayReticle\Springfield\adsOverlayWidth\220\adsOverlayHeight\220")]
    entries = {}
    paths = ["weapons/sp/" + name for name in NAMES]
    for path in archive_paths(args):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                key = info.filename.lower().replace("\\", "/")
                if key in paths:
                    if not 0 < info.file_size < 16384:
                        raise ValueError(f"Bad size for {key}")
                    entries[key] = archive.read(info)
    return [entries[key] for key in paths]


def extract(hud):
    # Keep the actual registry, motion, scope, viewport and crosshair logic.
    # Marker entities and drawing unrelated to these layers are out of scope.
    def body(a, b):
        start = hud.index(a)
        end = hud.index("\n}", hud.index(b, start)) + 2
        return hud[start:end] + "\n"
    return (hud[:hud.index("static float CodHud_TextWidth(")] +
            body("static float CodHud_CompassSize(", "static float CodHud_CompassSize(") +
            body("static void CodHud_CompassLayers(" if "CodHud_CompassLayers(" in hud else
                 "static void CodHud_Compass(void)", "static void CodHud_Scope(void)") +
            body("enum { CODHUD_CENTER=" if "CODHUD_CENTER=" in hud else "static void CodHud_Crosshair(",
                 " CodHud_Crosshair("))


def receipt_code(rtc):
    def fn(signature):
        start = rtc.index(signature)
        return rtc[start:rtc.index("\n}", start)+2] + "\n"
    return ('#include "../game/bg_cod1_render_range.h"\n' +
            rtc[rtc.index("typedef struct {"):rtc.index('#include "cg_cod1_render_batch.inc"')] +
            rtc[rtc.index("static const char *const rtcZoneNames"):rtc.index("void CG_RenderTestStop(")] +
            fn("static int RTC_PlanOrigin(") + fn("static void RTC_Plan(") + fn("static void RTC_Info(") +
            fn("static int RTC_Material(") + rtc[rtc.index("static void RTC_Quad("):])


def main(args, changes=None, directory=None):
    data = b"".join(len(chunk).to_bytes(4, "little") + chunk for chunk in weapons(args))
    with tempfile.TemporaryDirectory(prefix="teamhud_test_", dir=directory) as tmp:
        src = Path(tmp) / "src"
        src.mkdir()
        work = stage(src)
        shutil.copyfile(ROOT / "src/cgame/cg_draw.c", work / "cg_draw.c")
        for path, content in (changes or {}).items():
            (work / Path(path).name).write_text(content, encoding="utf-8")
        hud = (work / "cg_cod1_hud.h").read_text(encoding="utf-8")
        has_range = (work / "cg_cod1_render_hud.inc").exists()
        rtc = (work / "cg_cod1_render_test.inc").read_text(encoding="utf-8")
        probe = PREFIX + extract(hud) + (RANGE if has_range else "") + RECEIPT + receipt_code(rtc) + TEST
        (work / "probe.c").write_text(probe, encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32",
               "/D_WINDOWS", "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy",
               "/I.", "/I../game", "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        if args.compile_units:
            header = args.menudef or ROOT / "main/ui/menudef.h"
            dest = Path(tmp) / "main/ui"
            dest.mkdir(parents=True)
            shutil.copyfile(header, dest / "menudef.h")
            subprocess.run(cmd + ["/c", "cg_draw.c", "cg_ents.c"], cwd=work, check=True)
        subprocess.run(cmd + ["probe.c", "../game/q_math.c", "../game/q_shared.c",
                              "/link", "/OPT:REF", "/incremental:no"], cwd=work, check=True)
        subprocess.run([work / "probe.exe"], cwd=work, input=data, check=True)


PREFIX = r'''
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "cg_local.h"
typedef struct {struct {fontInfo_t textFont;} Assets;} displayContextDef_t;
#include "cg_cod1_render_test.h"
#include <io.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdarg.h>
cg_t cg;
cgs_t cgs;
displayContextDef_t cgDC;
qboolean cg_renderTestActive;
vmCvar_t cg_hudDamageIconTime,cg_hudCompassSize,cg_hudCompassSpringyPointers,cg_drawCrosshair,cg_paused;
vmCvar_t cg_drawGun,cg_crosshairAlpha,cg_crosshairAlphaMin,cg_crosshairNoGun;
static int fails,missing,warnings,bad2d,bad3d,markers,prints,accept;
static int scenes,clears,poly,pics,draws,handles[24],red,green,blue,opacity;
static vec4_t current;
static float firstX;
static unsigned geometry;
static int ADSmask;
#define EXPECT(cond) do { if(!(cond)){ if(fails<10) printf("FAIL %d: %s\n",__LINE__,#cond); fails++; } } while(0)
static void digest(const void *src,int size) {
    const byte *p=(const byte *)src; int i;
    for(i=0;i<size;i++) geometry=(geometry^p[i])*16777619u;
}
void QDECL CG_Printf(const char*fmt,...) {
    char text[512]; va_list va;
    va_start(va,fmt); vsnprintf(text,sizeof(text),fmt,va); va_end(va);
    if(strstr(text,"missing compass layers")) warnings++;
    if(strstr(text,"stage=client zone=H page=-1")) {
        prints++;
        if(strstr(text," accepted=1 name=")) accept++;
    }
}
void QDECL Com_Printf(const char*s,...){abort();}
void QDECL Com_Error(int n,const char*s,...){abort();}
int trap_FS_FOpenFile(const char*s,fileHandle_t*f,fsMode_t mode){*f=1;return 20552;}
void trap_FS_FCloseFile(fileHandle_t f){}
void trap_R_RegisterFont(const char*n,int size,fontInfo_t*f){}
qhandle_t trap_R_RegisterShaderNoMip(const char *s) {
    const char *names[]={"gfx/hud/hud@compassback.tga","gfx/hud/hud@compasshighlight.tga",
                         "gfx/hud/hud@compassface.tga","gfx/hud/hud@compass_arrow.tga",
                         "hudSoftLine","hudSoftLineH"};
    int i;
    for(i=0;i<6;i++) if(!strcmp(s,names[i])) return missing&(1<<i)?0:i+1;
    if(!strcmp(s,CW_String(CW_Get(0),"reticleSide")))return (missing&64)?0:7;
    if(!strcmp(s,CW_String(CW_Get(1),"reticleCenter")))return (missing&128)?0:8;
    if(!strcmp(s,CW_String(CW_Get(2),"reticleSide")))return 9;
    if(!strcmp(s,CW_String(CW_Get(3),"adsOverlayShader")))return (missing&256)?0:10;
    return 11;
}
void trap_R_SetColor(const float *color) {
    int i;for(i=0;i<4;i++)current[i]=color?color[i]:1;
}
void trap_R_DrawStretchPic(float x,float y,float w,float h,float u,float v,float u2,float v2,qhandle_t shader){
    float bounds[]={x,y,w,h,u,v,u2,v2};
    EXPECT(draws<24 && w>0 && h>0);
    if(!shader)bad2d++;
    if(shader==10 && u!=u2 && v!=v2){
        /* Test both mirrored axes, excluding the existing masked edge fills. */
        const float sx=cgs.glconfig.vidWidth/640.0f, sy=cgs.glconfig.vidHeight/480.0f;
        const float radius=220.0f*(sx<sy?sx:sy);
        EXPECT(fabs(w-radius)<.001f && fabs(h-radius)<.001f);
        EXPECT(fabs(x+(u2? w:0)-cgs.glconfig.vidWidth*.5f)<.001f);
        EXPECT(fabs(y+(v2? h:0)-cgs.glconfig.vidHeight*.5f)<.001f);
    }
    if(draws<24)handles[draws++]=shader;
    digest(&shader,sizeof(shader));digest(bounds,sizeof(bounds));digest(current,sizeof(current));
    if(shader==5 || shader==6)EXPECT(current[0]==0 && current[1]==0 && current[2]==0 && current[3]>.99f);
    if(shader==10 || shader<=4)EXPECT(current[0]==1 && current[1]==1 && current[2]==1 && current[3]>.99f);
    pics++;
}
void trap_R_ClearScene(void){clears++;}
void trap_R_AddPolyToScene(qhandle_t shader,int n,const polyVert_t*v) {
    int i;
    if(!shader)bad3d++;
    EXPECT(n==4 && draws<24);
    if(draws<24)handles[draws++]=shader;
    if(!poly)firstX=v[0].xyz[1];
    digest(&shader,sizeof(shader));digest(v,4*sizeof(*v));
    red=v[0].modulate[0];green=v[0].modulate[1];blue=v[0].modulate[2];opacity=v[0].modulate[3];
    for(i=0;i<4;i++)EXPECT(!memcmp(v[i].modulate,v[0].modulate,4));
    poly++;
}
void trap_R_RenderScene(const refdef_t *rd) {
    int dims[]={rd->x,rd->y,rd->width,rd->height};
    EXPECT(rd->rdflags==RDF_NOWORLDMODEL && rd->width>0 && rd->height>0);
    digest(dims,sizeof(dims));scenes++;
}
static void CodHud_Allies(float yaw,float size,float x,float y){markers++;}
static void CodHud_Tanks(float yaw,float size,float x,float y){markers++;}
static void CodHud_ObjectiveMarkers(float yaw,float size,float x,float y){markers++;}
qhandle_t CG_Cod1ScopeShader(void){return ADSmask;}
void CG_Cod1ScopeCenter(float *x,float *y){*x=cgs.glconfig.vidWidth*.5f;*y=cgs.glconfig.vidHeight*.5f;}
static void reset(void){
    scenes=clears=poly=pics=draws=markers=prints=accept=warnings=0;
    geometry=2166136261u;trap_R_SetColor(NULL);
}
'''

RANGE = r'''
#define HAVE_HUD_SAMPLE 1
#include "cg_cod1_render_hud.inc"
'''

RECEIPT = r'''
static int mode=1,background;
static struct { int state; } rtcBatch;
void trap_Cvar_VariableStringBuffer(const char *key,char *s,int n){
    int i;
    if(sscanf(key,"rt_row%d",&i)==1)Com_sprintf(s,n,"-1 7 -1 %d 0 image hud 0 0 0 sample%d",i,i);
    else if(!strcmp(key,"rt_count")) Q_strncpyz(s,"8",n);
    else if(!strcmp(key,"rt_hud")) Com_sprintf(s,n,"%d",mode);
    else if(!strcmp(key,"rt_bg")) Com_sprintf(s,n,"%d",background);
    else Q_strncpyz(s,"0",n);
}
qhandle_t trap_R_RegisterShader(const char*s){abort();return 0;}
static void RTC_Step(void){}
void CG_RenderTestLabel(float x,float y,const char *label,float scale){abort();}
'''

TEST = r'''
static snapshot_t snapshot;
static void load(void){
    static const char *names[]={"bar","fraggrenade","panzerfaust","fg42","springfield"};
    int i,n;
    _setmode(_fileno(stdin),_O_BINARY);
    for(i=0;i<5;i++){
        if(fread(&n,4,1,stdin)!=1 || n<1 || n>=CW_TEXT_SIZE || fread(cwInput,1,n,stdin)!=(size_t)n ||
           CW_Parse(&cwDefs[i],names[i],cwInput,n)<0){printf("parse failed %d %s\n",i,CW_Error());exit(2);}
        cwFamilyRoot[i]=i;cwCount++;
    }
    cg.snap=&snapshot;cg_drawCrosshair.integer=cg_drawGun.integer=1;
    cg_hudCompassSize.value=cg_crosshairAlpha.value=1;cg_crosshairAlphaMin.value=.7f;
    cg.refdef.fov_x=95;cg.refdef.fov_y=65;cg_renderTestActive=qtrue;
    cgs.media.whiteShader=12;
}
static void checkCompass(void){
    int bits,j,n;
    for(bits=0;bits<16;bits++){
        missing=bits;reset();CG_Cod1HudReset();
        EXPECT(CodHud_Init() && CodHud_Init());CodHud_Compass();
        n=0;
        for(j=0;j<4;j++) if(!(bits&(1<<j))){EXPECT(handles[n]==j+1);n++;}
        EXPECT(draws==n && warnings==(bits!=0));
        EXPECT(clears==scenes && scenes==poly && markers==3);
        if(!bits)printf("compass %d %08x ",cgs.glconfig.vidWidth,geometry);
    }
    missing=0;reset();CG_Cod1HudReset();CodHud_Init();
    cg_hudCompassSize.value=0;CodHud_Compass();EXPECT(!draws && !markers);
    cg_hudCompassSize.value=1;
}
static void checkReticles(void) {
    playerState_t *ps=&cg.predictedPlayerState;
    int i;
    memset(ps,0,sizeof(*ps));ps->weapon=WP_BAR;ps->stats[STAT_HEALTH]=100;
    reset();CodHud_Crosshair(ps);
    EXPECT(poly==4 && !pics && scenes==1 && opacity==255 && green==255 && handles[0]==7);
    printf("hip %08x ",geometry);
    ps->aimSpreadScaleFloat=255;
    reset();CodHud_Crosshair(ps);
    EXPECT(poly==4 && opacity==179);
    printf("spread %08x ",geometry);
    ps->stats[STAT_COD1_EDGES]=C1FF14Pack(0,C1FF14_BLOCK);
    reset();CodHud_Crosshair(ps);EXPECT(poly==4 && red==255 && green==blue && opacity==179);
    printf("block %d,%d,%d,%d ",red,green,blue,opacity);
    ps->weapon=WP_GRENADE_PINEAPPLE;
    reset();CodHud_Crosshair(ps);EXPECT(pics==1 && !poly && handles[0]==8);
    ps->stats[STAT_COD1_EDGES]=0;ps->weapon=WP_PANZERFAUST;
    reset();CodHud_Crosshair(ps);EXPECT(poly==4 && !pics && handles[0]==9);
    ps->weapon=WP_BAR;ps->stats[STAT_COD1_ADS]=1000;
    reset();CodHud_Crosshair(ps);EXPECT(!draws);
    ADSmask=10;
    for(i=0;i<2;i++){
        ps->weapon=i?WP_SPRINGFIELD:WP_FG42;
        reset();CodHud_Crosshair(ps);EXPECT(!draws);CodHud_Scope();
        EXPECT(!poly && pics==11-i && handles[0]==10 && handles[8]==5 && handles[9]==6);
        printf("scope%d %08x ",i,geometry);
    }
    puts("");
}
static void shots(void){
    int n1,n2;
    rtc.cam=1;rtc.zone=7;rtc.page=-1;rtc.slot=-1;rtcBatch.state=2;
    reset();RTC_Plan(1);CG_RenderTestOverlay();n1=accept;EXPECT(n1==8);
    reset();CG_RenderTestOverlay();EXPECT(!prints);
    reset();RTC_Plan(2);CG_RenderTestOverlay();n2=accept;
    printf("H receipts adjacent %d/%d ",n1,n2);
#ifdef HAVE_HUD_SAMPLE
    EXPECT(n2==8);
#endif
    rtcBatch.state=0;
    reset();RTC_Plan(3);CG_RenderTestOverlay();EXPECT(!prints);
}
#ifdef HAVE_HUD_SAMPLE
static void samples(void) {
    int b,slot;
    static const int expected[]={4,4,4,4,1,4,11,10};
    static const int logs[]={4,1,1,1,1,1,3,3};
    static const int absent[]={8,64,64,64,128,0,16,256};
    playerState_t saved=cg.predictedPlayerState;
    codCompass_t compass=codHud.compassMotion;
    cg_renderTestActive=qfalse;reset();EXPECT(!CG_RenderTestHudSample(0,1)&&!draws);
    cg_renderTestActive=qtrue;EXPECT(!CG_RenderTestHudSample(8,1)&&!draws);
    mode=2;rtcBatch.state=2;rtc.page=-1;
    for(b=0;b<3;b++) for(slot=0;slot<8;slot++){
        background=b;rtc.slot=slot;
        reset();RTC_Plan(10+b*8+slot);CG_RenderTestOverlay();
        EXPECT(draws==2+expected[slot] && accept==logs[slot] && prints==accept);
        EXPECT(handles[0]==12 && handles[1]==12 && !markers);
        reset();CG_RenderTestOverlay();EXPECT(prints==0 && draws==2+expected[slot]);
        reset();RTC_Plan(100+b*8+slot);CG_RenderTestOverlay();EXPECT(accept==logs[slot]);
    }
    EXPECT(!memcmp(&saved,&cg.predictedPlayerState,sizeof(saved)));
    EXPECT(!memcmp(&compass,&codHud.compassMotion,sizeof(compass)));
    for(slot=0;slot<8;slot++)if(absent[slot]){
        missing=absent[slot];reset();CG_Cod1HudReset();rtc.slot=slot;
        RTC_Plan(201+slot);CG_RenderTestOverlay();
        EXPECT(accept==logs[slot]-1 && prints==logs[slot]);
    }
    missing=0;CG_Cod1HudReset();CodHud_Init();
    reset();cg_drawCrosshair.integer=0;rtc.slot=1;CG_RenderTestOverlay();
    EXPECT(accept==0 && prints==1 && draws==2);cg_drawCrosshair.integer=1;
    reset();mode=0;CG_RenderTestOverlay();EXPECT(!draws);
    reset();mode=2;CG_RenderTestOverlay();EXPECT(accept==1 && draws==6);
    printf("samples 24/24+7 missing ");
}
#endif
int main(void){
    int i;
    static const int sizes[][2]={{640,480},{960,600},{1008,432},{1280,1024},{960,540}};
    load();
    for(i=0;i<sizeof(sizes)/sizeof(sizes[0]);i++){
        cgs.glconfig.vidWidth=cg.refdef.width=sizes[i][0];
        cgs.glconfig.vidHeight=cg.refdef.height=sizes[i][1];
        checkCompass();checkReticles();
    }
    shots();
#ifdef HAVE_HUD_SAMPLE
    samples();
#endif
    printf("invalid2D=%d invalid3D=%d failures=%d\n",bad2d,bad3d,fails);
    return fails||bad2d||bad3d;
}
'''


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--main", type=Path)
    source.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    parser.add_argument("--menudef", type=Path, help="Local build input main/ui/menudef.h")
    return parser.parse_args()


if __name__ == "__main__":
    main(options())
