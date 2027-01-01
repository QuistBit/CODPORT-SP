"""Verify the client sound gate with the campaign update and clear paths."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_win_sound_cursor_test import ROOT, definition

STUB = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef int qboolean;
enum {qfalse, qtrue};
enum {CA_DISCONNECTED, CA_CONNECTING, CA_CHALLENGING, CA_CONNECTED,
      CA_LOADING, CA_PRIMED, CA_ACTIVE, CA_CINEMATIC};
static struct { int state; } cls;
static struct { int demoplaying; } clc;
typedef struct { int integer; } setting;
static setting local={1},paused,debug;
static setting *com_sv_running=&local,*cl_paused=&paused,*s_show=&debug;
static struct { int s_soundStarted,s_soundMute,s_soundPainted,s_clearSoundBuffer;
                float volCurrent,volStart,volTarget; int volTime1,volTime2; } snd;
static struct { int speed; } dma={44100};
static struct { struct { int data,active; unsigned deadline; } core; unsigned now; } sReverb;
static int crit,hidden,loops,reads,spatial,mixes,clears,s_soundtime,s_paintedtime;
static unsigned clockMs,s_holdStart;
static qboolean s_playbackHeld,device;
#define MAX_CHANNELS 1
typedef struct { struct {char soundName[8];} *thesfx; int leftvol,rightvol; } channel_t;
static channel_t s_channels[MAX_CHANNELS];
static unsigned Sys_Milliseconds(void){return clockMs;}
static int Cvar_VariableIntegerValue(const char *n){assert(!strcmp(n,"cg_norender"));return hidden;}
static void Com_Printf(const char *p,...){assert(0);}
static void SNDDMA_Pause(qboolean p){device=p;}
static void Sys_EnterCriticalSection(int lock){assert(!crit);crit=1;}
static void Sys_LeaveCriticalSection(int lock){assert(crit);crit=0;}
static void S_ThreadRespatialize(void){assert(crit&&!device);++spatial;}
static void S_UpdateStreamingSounds(void){assert(crit&&!device);++reads;}
static void S_AddLoopSounds(void){assert(!device);++loops;}
static void S_Update_Mix(void){
    assert(crit&&!device);++mixes;
    s_soundtime+=50;s_paintedtime+=50;snd.s_soundPainted=1;
}
static void S_ClearSounds(qboolean streams,qboolean music){assert(streams&&music);++clears;}
"""

TEST = r"""
static void check(int sent,int held){
    assert(device==held && s_playbackHeld==held && !crit);
    assert(loops==sent && spatial==sent && reads==sent && mixes==sent);
    assert(s_soundtime==sent*50 && s_paintedtime==sent*50);
}
int main(void){
    cls.state=CA_ACTIVE;paused.integer=1;
    S_Update();check(0,0);
    snd.s_soundStarted=1;
    cls.state=CA_DISCONNECTED;S_Update();check(1,0);
    paused.integer=0;cls.state=CA_CHALLENGING;
    S_FadeAllSounds(0,0);check(1,1);
    S_ClearSoundBuffer(qtrue);
    assert(clears==1 && !snd.s_clearSoundBuffer);
    for(int state=CA_CONNECTING;state<=CA_PRIMED;++state){
        cls.state=state;clockMs+=800;
        S_Update();check(1,1);
    }
    cls.state=CA_ACTIVE;hidden=1;
    S_Update();check(1,1);
    paused.integer=1;
    for(int i=0;i<200;++i){
        clockMs+=16;S_Update();S_UpdateThread();check(1,1);
    }
    paused.integer=0;
    S_Update();check(1,1);
    hidden=0;S_Update();check(2,0);
    assert(clears==1);
    sReverb.core.active=sReverb.core.data=1;
    sReverb.now=clockMs;sReverb.core.deadline=clockMs+500;
    paused.integer=1;S_Update();
    for(int i=0;i<4096;i++){clockMs+=20;S_Update();}
    check(2,1);assert(clears==1);
    paused.integer=0;S_Update();check(3,0);
    assert(sReverb.now==clockMs && sReverb.core.deadline==clockMs+500);
    /* A sound created during a hold must only shift by its own age. */
    clockMs=0xfffffff0u;paused.integer=1;S_Update();
    clockMs+=12;sReverb.now=clockMs;sReverb.core.deadline=clockMs+90;
    clockMs+=96;paused.integer=0;S_Update();check(4,0);
    assert(sReverb.now==clockMs && sReverb.core.deadline==clockMs+90);
    paused.integer=1;S_Update();check(4,1);
    S_ClearSoundBuffer(qtrue);assert(clears==2);
    cls.state=CA_DISCONNECTED;S_Update();check(5,0);
    cls.state=CA_CINEMATIC;S_Update();check(6,0);
    cls.state=CA_ACTIVE;clc.demoplaying=1;S_Update();check(7,0);
    clc.demoplaying=0;local.integer=0;S_Update();check(8,0);
    local.integer=1;snd.s_soundMute=1;S_Update();check(8,1);
    paused.integer=0;S_Update();check(8,0);
    snd.s_soundMute=0;S_Update();check(9,0);
    puts("PASS load, click, pause, reverb, teardown and local client ownership");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    dma = (ROOT / "tools/source-revisions/campaign/src/client/snd_dma.c").read_text("utf-8")
    code = [STUB]
    for name in ("S_ResumeReverbClock", "S_ClientHoldsPlayback", "S_HoldPlayback",
                 "S_ClearSoundBuffer", "S_UpdateThread", "S_Update", "S_FadeAllSounds"):
        begin, *_, end = definition(dma, name)
        code.append(dma[begin:end])
    code.append(TEST)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "hold.c").write_text("\n".join(code), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "hold.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "hold.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
