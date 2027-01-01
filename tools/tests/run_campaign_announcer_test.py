"""Send loaded C1S/C1N effects through the actual CGAME command and DMA channel code."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import extract, routine, ROOT
from run_campaign_reverb_mix_test import stage


def fixture(folder):
    stage(folder, True)
    client = folder / "src/client"
    dma = client / "snd_dma.c"
    math = ROOT / "src/game/q_math.c"
    parts = [
        '#include <assert.h>',
        extract(dma, '#include "snd_local.h"', "void S_Play_f("),
        extract(dma, "snd_t snd;", "/*\n==============="),
        routine(math, "vec_t VectorLength("),
        routine(math, "vec_t VectorNormalize("),
        routine(math, "void VectorRotate("),
        STUBS,
        routine(dma, "void S_ChannelFree( channel_t *v ) {"),
        routine(dma, "channel_t*  S_ChannelMalloc() {"),
        routine(dma, "void S_ChannelSetup() {"),
        extract(dma, "void S_SpatializeOrigin( vec3_t origin, int master_vol", "/*\n====================\nS_StartSound"),
        routine(dma, "static int S_ThreadStartSoundExParams( vec3_t origin, int entityNum, int entchannel, sfxHandle_t sfxHandle, int flags,\n"
                     "    float gain, float cod1Pitch, float cod1DistMin, float cod1DistMax, qboolean cod1Alias, float cod1SlaveCap ) {"),
        '#include "../game/bg_cod1_sound_duration.h"',
        routine(dma, "int S_Cod1SoundDuration("),
        routine(dma, "int S_StartSoundCod1("),
        routine(dma, "void S_ThreadRespatialize() {"),
        CHECK,
    ]
    (client / "announcer.c").write_text("\n".join(parts), encoding="utf-8")


STUBS = r"""
clientStatic_t cls;
int Sys_Milliseconds(void){return 150;}
void ALab_StopVoice(int slot){assert(slot>=0&&slot<MAX_CHANNELS);}
void QDECL Com_Printf(const char *fmt,...){assert(0);}
void QDECL Com_DPrintf(const char *fmt,...){}
static int S_Cod1AliasMasterActive(void){return 0;}
static void SCV_CutEntity(int entity,int channel){assert(entity>0&&channel!=CHAN_AUTO);}
#define Com_Error(...) assert(0)
#define Com_Memset memset
"""


CHECK = r"""
#include "../game/bg_cod1_sound_notify_packet.h"
#include "../game/bg_cod1_sound_channel.h"
static uint64_t cgCod1ScriptQuakeIncarnation=6,cgCod1ScriptQuakeEpoch=91;
static struct {int clientNum;} cg;
static cvar_t cg_debugEvents;
static C1DReport report;
static char *argvTest[C1N_ARGC];
static int argcTest,starts,reports,registrations;
static int trap_Argc(void){return argcTest;}
static void trap_Argv(int i,char *out,int n){
    assert(i>=0&&i<argcTest&&strlen(argvTest[i])<(unsigned)n);
    strcpy(out,argvTest[i]);
}
static int split(char *line,char **args,int capacity){
    int n=0;
    for(char *p=strtok(line," ");p;p=strtok(NULL," ")){assert(n<capacity);args[n++]=p;}
    return n;
}
static void trap_SendClientCommand(const char *reply){
    char line[C1D_CAPACITY],*a[C1D_ARGC];
    assert(strlen(reply)<sizeof(line));strcpy(line,reply);
    int n=split(line,a,C1D_ARGC);
    assert(C1D_Decode(n,(const char *const *)a,&report));++reports;
}
static int trap_S_RegisterSound(const char *path){
    assert(!strcmp(path,"sound/fx/fly.wav"));++registrations;return 1;
}
#define CG_Printf(...) ((void)0)
#define trap_Cod1SoundDuration S_Cod1SoundDuration
#define trap_Cod1StartAliasSound(...) do{assert(S_StartSoundCod1(__VA_ARGS__));++starts;}while(0)
#include "cg_cod1_script_sound.inc"
#include "cg_cod1_sound_notify.inc"

static void dispatch(C1NPacket *p,int notify,int bad){
    char line[C1N_CAPACITY];
    assert(notify?C1N_EncodePacket(line,sizeof(line),p):C1S_Encode(line,sizeof(line),&p->sound));
    argcTest=split(line,argvTest,C1N_ARGC);
    if(bad)argvTest[6]="00000007";
    if(notify)CG_Cod1NotifySoundCommand();else CG_Cod1ScriptSoundCommand();
}
static channel_t *find(int entity,int channel){
    for(int i=0;i<MAX_CHANNELS;++i){
        channel_t *ch=s_channels+i;
        if(ch->thesfx&&ch->entnum==entity&&ch->entchannel==channel)return ch;
    }
    return NULL;
}
static void verify(int entity){
    channel_t *ch=find(entity,CHAN_ANNOUNCER);
    assert(ch&&ch->threadReady&&ch->cod1Alias&&ch->fixed_origin&&ch->cod1Pitch==1.f);
    assert(ch->master_vol==152&&ch->leftvol==152&&ch->rightvol==152);
    assert(ch->cod1DistMin==100000.f&&!ch->cod1DistMax);
}
int main(void){
    static sndBuffer samples;
    static cvar_t show;
    C1NPacket p={0};
    assert(!C1SC_Spatial(C1SC_ANNOUNCER));
    cls.state=CA_ACTIVE;s_show=&show;dma.speed=22050;dma.channels=2;
    snd.s_soundStarted=1;snd.s_numSfx=2;
    s_knownSfx[1].inMemory=1;s_knownSfx[1].soundLength=22050;s_knownSfx[1].soundData=&samples;
    S_ChannelSetup();
    p.session=25;p.generation=3;p.sound.epoch=91;p.sound.sequence=1;
    strcpy(p.sound.path,"sound/fx/fly.wav");p.sound.entity=100;p.sound.channel=C1S_ANNOUNCER;
    p.sound.gain=1.5f*C1S_ALIAS_GAIN;p.sound.pitch=1;p.sound.origin[0]=4000;p.sound.dist_min=100000;
    dispatch(&p,0,1);dispatch(&p,1,1);
    assert(!starts&&!reports&&!registrations);
    dispatch(&p,0,0);dispatch(&p,0,0);
    assert(starts==1&&registrations==1&&!reports);verify(100);
    ++p.sound.sequence;p.sound.entity=101;p.sound.origin[0]=-4500;
    dispatch(&p,1,0);dispatch(&p,1,0);
    assert(starts==2&&registrations==2&&reports==1&&report.duration==1000);
    assert(report.identity.sequence==2&&report.identity.entity==101&&report.identity.generation==3);
    verify(100);verify(101);
    ++p.sound.sequence;p.sound.channel=2;
    dispatch(&p,0,0);
    channel_t *weapon=find(101,CHAN_WEAPON);
    assert(weapon&&!weapon->leftvol&&!weapon->rightvol);
    listener_origin[0]=30000;S_ThreadRespatialize();
    verify(100);verify(101);
    assert(!weapon->leftvol&&!weapon->rightvol&&!S_Cod1AnnouncerAlias(0,CHAN_ANNOUNCER));
    ++p.sound.sequence;p.sound.entity=102;p.sound.channel=C1S_ANNOUNCER;
    p.sound.dist_min=120;p.sound.dist_max=600;p.sound.pitch=.95f;
    assert(!C1S_ValidPlayback(&p.sound,1));
    dispatch(&p,0,0);
    channel_t *far=find(102,CHAN_ANNOUNCER);
    assert(far&&far->cod1Pitch==.95f&&far->cod1DistMax==600);
    assert(far->leftvol==152&&far->rightvol==152);
    assert(!S_StartSoundCod1(p.sound.origin,102,CHAN_WEAPON,1,p.sound.gain,p.sound.pitch,120,600));
    assert(!find(102,CHAN_WEAPON));
    p.sound.channel=C1S_CHANNEL_COUNT;
    assert(!C1S_Valid(&p.sound));
    p.sound.channel=C1S_ANNOUNCER;
    strcpy(p.sound.path,"sound/fx/fly.mp3");assert(!C1S_Valid(&p.sound));
    puts("PASS C1S/C1N announcer emitter overlap, DMA gain, spatial control, duplicate and invalid commands");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        fixture(folder)
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/D_WINDOWS", "/DWIN32",
                        "/Isrc/client", "/Isrc/game", "/Isrc/qcommon", "/I" + str(ROOT / "src/cgame"),
                        "src/client/announcer.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=folder, check=True)
        subprocess.run([folder / "announcer.exe"], cwd=folder, check=True)


if __name__ == "__main__":
    main()
