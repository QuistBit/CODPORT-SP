#!/usr/bin/env python3
"""Exercise missing RTCW selection sounds through the actual x86 CGAME and mixer.
The only file access for sound is the optional PK3 name census. The sound fixture
uses S_LoadSound's failure return value and never loads or plays any audio.
"""
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

import run_render_inventory_empty_variant as inventory
from run_render_inventory_quiet import function
from run_render_inventory_selection import options
from run_render_material_common import ROOT, archive_paths
from run_render_material_efx_sampling import stage


def read(rel):
    p = ROOT / "tools/source-revisions/campaign/src" / rel
    return (p if p.exists() else ROOT / "src" / rel).read_text("utf-8")


SOUND = r"""
#include "snd_local.h"
#include <stdio.h>
static cvar_t zero;
#define Com_Memset memset
static cvar_t *cl_cacheGathering=&zero;
#define Cbuf_ExecuteText(...) ((void)0)
cvar_t *com_developer=&zero,*s_show=&zero,*s_defaultsound=&zero;
static struct { int state; } cls;
static int listener_number;
int s_paintedtime;
static vec3_t listener_origin;
snd_t snd;
channel_t s_channels[MAX_CHANNELS];
streamingSound_t streamingSounds[MAX_STREAMING_SOUNDS];
static float sReverbAliasGain[MAX_CHANNELS];
static sndBuffer silence;
#define MAX_SFX 4
static sfx_t s_knownSfx[MAX_SFX];
#define ALab_StopVoice(i) ((void)0)
#define S_Cod1LoadedCacheReset() ((void)0)
#define S_Cod1LoadedInvalidate(s) 1
#define S_Cod1LoadedLoaded(s) ((void)0)
#define S_Cod1AliasStartAllowed(...) 1
#define S_SpatializeOrigin(...) ((void)0)
#define S_Cod1SpatializeSlave(...) ((void)0)
#define Com_DPrintf(...) ((void)0)
#define Sys_Milliseconds() 100
#define SND_setup() ((void)0)
#define SND_malloc() (&silence)
qboolean S_LoadSound(sfx_t *sfx){
    if(!strcmp(sfx->soundName,"sound/weapons/change.wav"))return qfalse;
    if(strcmp(sfx->soundName,"positive.wav"))abort();
    sfx->soundData=&silence;sfx->soundLength=123;return qtrue;
}
@SOUND@

int start(int occupied, int event){
    int i,valid;
    memset(streamingSounds,0,sizeof(streamingSounds));
    snd.s_soundStarted=qtrue;
    cls.state=CA_ACTIVE;
    S_ChannelSetup();
    S_BeginRegistration();
    if(s_knownSfx[0].soundLength!=8)abort();
    for(i=0;i<8;i++)if(s_knownSfx[0].soundData->sndChunk[i])abort();
    if(S_RegisterSound("sound/weapons/change.wav",qfalse)!=0)abort();
    valid=S_RegisterSound("positive.wav",qfalse);if(valid<=0)abort();
    if(occupied){
        /* Exhaustion and a concurrent stream are independent boundary controls. */
        while(S_ChannelMalloc()){}
        for(i=0;i<MAX_CHANNELS;i++){
            s_channels[i].thesfx=s_knownSfx+valid;
            s_channels[i].entnum=0;
            s_channels[i].entchannel=CHAN_WEAPON;
            s_channels[i].allocTime=i;
            s_channels[i].threadReady=qtrue;
        }
    }
    if(event){
        streamingSounds[1].file=1;
        streamingSounds[1].entnum=0;
        streamingSounds[1].channel=CHAN_WEAPON;
    }
    return valid;
}
int count(int h){
    int i,n=0;
    for(i=0;i<MAX_CHANNELS;i++)if(s_channels[i].threadReady&&s_channels[i].entchannel==CHAN_WEAPON&&
        s_channels[i].thesfx==s_knownSfx+h&&s_channels[i].entnum==0)n++;
    return n;
}
int killed(void){return streamingSounds[1].kill;}
void stopAll(void){S_StartSoundEx(NULL,0,CHAN_WEAPON,0,SND_CUTOFF_ALL);}
"""


def sound():
    dma=read("client/snd_dma.c")
    declarations=("void S_ChannelFree(", "channel_t*  S_ChannelMalloc(", "void S_ChannelSetup() {",
        "static long S_HashSFXName(", "static sfx_t *S_FindName(", "void S_DefaultSound(",
        "void S_BeginRegistration(", "void S_memoryLoad(", "sfxHandle_t S_RegisterSound(")
    part=[function(dma,s) for s in declarations]
    part.append(function(dma[dma.index("void S_StartSoundEx("):],"static int S_ThreadStartSoundExParams("))
    part.append(function(dma,"void S_StartSoundEx("))
    part.append(function(dma,"void S_StartSound( vec3_t origin"))
    return SOUND.replace("@SOUND@","\n".join(part))


DRIVER = r"""
static void reconcile(playerState_t *ps,playerState_t *ops) {
    @RECONCILE@
}
int main(void){
    int w,occupied,event,mode,missing=0,bumped=0,stopped=0,controls=0;
    int total=0;
    static const int primary[]={WP_STEN_ENGINEER,WP_MP44,WP_KAR98K,WP_BAR};
    playerState_t *ps,old;
    load();
    for(w=0;w<(int)(sizeof(primary)/sizeof(*primary));++w)for(occupied=0;occupied<=1;occupied++)
    for(event=0;event<=1;event++)for(mode=0;mode<3;mode++){
        int valid=start(occupied,event);
        int before=count(valid);
        int src=primary[w],dst=mode==2?WP_THOMPSON:WP_LUGER;
        ps=setup(src,1);
        CHECK(CW_WeaponDef(src)&&CW_WeaponDef(dst)&&src!=dst);
        cg.predictedPlayerState=*ps;
        @REGISTER@
        CHECK(!cgs.media.selectSound);
        CHECK(!count(0)&&!killed());
        if(mode==2){
            old=*ps;
            COM_BitClear(ps->weapons,src);
            ps->cod1Slots[1]=0;
            grant(ps,dst,1,1,0);
            ps->weapon=dst;
            reconcile(ps,&old);
        }else{
            grant(ps,dst,CW_SLOT_PISTOL,1,0);cg.predictedPlayerState=*ps;
            CHECK(CG_Cod1CycleSlot(mode?1:-1));
        }
        if(cg.weaponSelect!=dst)printf("w=%d mode=%d dst=%d selected=%d\n",w,mode,dst,cg.weaponSelect);
        CHECK(cg.weaponSelect==dst&&cg.weaponSelectTime==cg.time);
        ++total;
        missing+=count(0);
        bumped+=before-count(valid);
        stopped+=killed();
    }
    for(mode=0;mode<5;mode++){
        int valid=start(0,0);
        ps=setup(WP_STEN_ENGINEER,1);
        cgs.media.selectSound=mode?0:valid;
        if(mode==1)cgs.cod1MapEntities=qfalse;
        if(mode==2)cgs.gametype=cg_gameType.integer=GT_TEAM;
        if(mode==3)ps->aiChar=1;
        if(mode==4)cg.weaponSelect=WP_VENOM;
        CG_FinishWeaponChange(cg.weaponSelect,mode==4?WP_MAUSER:WP_LUGER);
        CHECK(count(mode?0:valid)==1);
        ++controls;
    }
    {
        int valid=start(1,1);
        CHECK(count(valid)>0&&!killed());
        stopAll();
        CHECK(!count(valid)&&killed());
        ++controls;
    }
    printf("files=%d cases=%d default_channel=%d displaced_at_capacity=%d stream_cut=%d controls=%d\n",
           files,total,missing,bumped,stopped,controls);
    return missing||bumped||stopped;
}
"""


def cgame(override=None):
    weapon=override or read("cgame/cg_weapons.c")
    s=inventory.source(weapon).split("static void frame(")[0]
    s=s.replace("#define CG_PlaySwitchSound(a,b) (++changes)", "weaponInfo_t cg_weapons[MAX_WEAPONS];")
    s=s.replace("void trap_S_StartSound(vec3_t origin,int n,int channel,sfxHandle_t sfx){}",
        """int start(int occupied,int event), count(int),killed(void);
void stopAll(void);
void S_StartSound(vec3_t,int,int,sfxHandle_t);
sfxHandle_t S_RegisterSound(const char *,qboolean);
sfxHandle_t trap_S_RegisterSound(const char *sample){return S_RegisterSound(sample,qfalse);}
void trap_S_StartSound(vec3_t origin,int n,int channel,sfxHandle_t sfx){S_StartSound(origin,n,channel,sfx);}""")
    marker="void CG_FinishWeaponChange( int lastweap, int newweap ) {"
    assert s.count(marker)==1
    s=s.replace(marker,function(weapon,"void CG_PlaySwitchSound( int lastweap, int newweap ) {")+"\n"+marker)
    transition=read("cgame/cg_playerstate.c")
    a=transition.index("int selected=CW_ReconcileSelection(")
    b=transition.index(";",transition.index("CG_FinishWeaponChange(",a))+1
    register=next(line.strip() for line in read("cgame/cg_main.c").splitlines()
                  if 'cgs.media.selectSound = trap_S_RegisterSound(' in line)
    return s+DRIVER.replace("@RECONCILE@",transition[a:b]).replace("@REGISTER@",register)


def run(args, override=None, directory=None, expected=0):
    data=inventory.payload(args)
    if args.main or args.manifest:
        for path in archive_paths(args):
            with zipfile.ZipFile(path) as z:
                if any(k.lower().replace("\\","/").startswith("sound/weapons/change.") for k in z.namelist()):
                    raise ValueError("This archive includes a switch sound. Test a valid handle separately.")
    with tempfile.TemporaryDirectory(prefix="inventory_sound_",dir=directory) as tmp:
        work=stage(Path(tmp))
        for name in ("snd_local.h","snd_public.h","snd_al_lab.h"):
            (work/name).write_text(read("client/"+name),encoding="utf-8")
        (work/"test.c").write_text(cgame(override),encoding="utf-8")
        (work/"mixer.c").write_text(sound(),encoding="utf-8")
        flags=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl","/nologo","/std:c11","/MT","/W3","/DNDEBUG","/DWIN32","/D_WINDOWS",
                        "/DCGAMEDLL","/D_CRT_SECURE_NO_WARNINGS","/Gy","/I.","/I../game","/I../renderer",
                        *flags,"test.c","mixer.c","../game/q_math.c","../game/q_shared.c",
                        "/link","/OPT:REF","/incremental:no"],cwd=work,check=True)
        status=subprocess.run([work/"test.exe"],cwd=work,input=data)
        if status.returncode!=expected:
            raise SystemExit("test failed "+str(status.returncode))


if __name__=="__main__":
    run(options())
