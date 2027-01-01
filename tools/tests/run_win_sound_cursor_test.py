"""MSVC x86 control for the DirectSound clock, status and submission gates."""
import argparse,sys,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/actor_benchmark'))
from instrument import definition

PRE=r'''
#define WIN32_LEAN_AND_MEAN
#define COBJMACROS
#define DIRECTSOUND_VERSION 0x0800
#include <windows.h>
#include <mmsystem.h>
#include <dsound.h>
#include <stdint.h>
#include <stdio.h>
#include <stdarg.h>
#include <assert.h>
#include <string.h>
#include <stdlib.h>
#undef assert
#define assert(expr) do { if(!(expr)) {fprintf(stderr,"check failed at %d: %s\n",__LINE__,#expr); exit(3);} } while(0)
typedef int qboolean;
#define qtrue 1
#define qfalse 0
#define MAX_STREAMING_SOUNDS 2
static struct {
    int samples, channels, submission_chunk, speed;
    unsigned char *buffer;
} dma = {1024,2,1,22050,NULL};
static struct {int s_soundStarted,s_soundMute,s_soundPainted,volTime2,volTime1;
    float volFadeFrac,volStart,volTarget,volCurrent;} snd;
typedef struct {float value;} testVar;
static testVar ahead={.045f},prestep={0};
static testVar *s_mixahead=&ahead,*s_mixPreStep=&prestep;
static int s_soundtime, s_paintedtime, dsound_init=1, sample16=1, e0331Sink;
static DWORD gSndBufSize=2048,locksize;
static LPDIRECTSOUNDBUFFER pDSBuf;
static unsigned char ring[2048];
static HRESULT statusHr,positionHr,playHr,restoreHr,lockHr,unlockHr;
static unsigned statusCalls,positions,locks,unlocks,plays,restores,closed,paints,ticks,reports;
static unsigned PCMcursor,PCMbegin,PCMsubmit;
static DWORD flags=DSBSTATUS_PLAYING,samplePos;
static uint64_t e0331Qpc;
static unsigned stops;
static HRESULT stopHr;
static HRESULT WINAPI stopCall(LPDIRECTSOUNDBUFFER p) {
    ++stops;
    if(stopHr==DS_OK)flags&=~DSBSTATUS_PLAYING;
    return stopHr;
}
static int failStatusAt,stillLost;
static HRESULT WINAPI statusCall(LPDIRECTSOUNDBUFFER p,LPDWORD value) {
    ++statusCalls;
    if(failStatusAt==(int)statusCalls)statusHr=DSERR_INVALIDCALL;
    *value=statusHr==DS_OK?flags:DSBSTATUS_BUFFERLOST;
    return statusHr;
}
static HRESULT WINAPI positionCall(LPDIRECTSOUNDBUFFER p,LPDWORD current,LPDWORD writer) {
    ++positions;*current=positionHr==DS_OK?samplePos:0;*writer=0;
    return positionHr;
}
static HRESULT WINAPI restoreCall(LPDIRECTSOUNDBUFFER p) {
    ++restores;if(restoreHr==DS_OK&&!stillLost){flags=0;statusHr=DS_OK;lockHr=DS_OK;}
    return restoreHr;
}
static HRESULT WINAPI playCall(LPDIRECTSOUNDBUFFER p,DWORD a,DWORD b,DWORD mode) {
    ++plays;assert(mode==DSBPLAY_LOOPING);
    if(playHr==DS_OK)flags=DSBSTATUS_PLAYING;
    return playHr;
}
static HRESULT WINAPI lockCall(LPDIRECTSOUNDBUFFER p,DWORD pos,DWORD size,
     LPVOID *data,LPDWORD length,LPVOID *other,LPDWORD length2,DWORD how) {
    ++locks;assert(!pos&&size==sizeof(ring));
    *data=(LPVOID)ring;*length=size;*other=NULL;*length2=0;return lockHr;
}
static HRESULT WINAPI unlockCall(LPDIRECTSOUNDBUFFER p,LPVOID data,DWORD n,LPVOID data2,DWORD n2){
    ++unlocks;assert(data==ring&&n==sizeof(ring)&&!data2&&!n2);return unlockHr;
}
static void Com_Printf(const char*fmt,...){(void)fmt;++reports;}
static void S_Shutdown(void){++closed;}
static void S_StopAllSounds(void){assert(!"Unexpected overflow");}
static int E0331PcmCursor(void){++PCMcursor;return 80;}
static void E0331PcmBegin(void){++PCMbegin;dma.buffer=ring;}
static void E0331PcmSubmit(void){++PCMsubmit;dma.buffer=NULL;}
static int Sys_Milliseconds(void){return 5000;}
static void S_Cod1ReverbFrame(unsigned now){(void)now;}
static int ALab_MonotonicClock(void){return 0;}
static int ALab_Active(void){return 0;}
static void ALab_Skip(int n){(void)n;}
static int S_Cod1VoiceMixerUpper(void){return 1;}
static int SCV_Reserved(int i){return i==1;}
static int SCV_Tick(int i){++ticks;return 1;}
static void S_ScanChannelStarts(void){}
static void S_PaintChannels(int endtime){++paints;assert(dma.buffer==ring);}
'''
POST=r'''
int main(void){
    static IDirectSoundBufferVtbl funcs;
    static IDirectSoundBuffer device;
    unsigned stamp,before,calls;
    funcs.GetCurrentPosition=positionCall;funcs.GetStatus=statusCall;
    funcs.Stop=stopCall;
    funcs.Restore=restoreCall;funcs.Play=playCall;funcs.Lock=lockCall;funcs.Unlock=unlockCall;
    device.lpVtbl=&funcs;pDSBuf=&device;snd.s_soundStarted=1;
    samplePos=200;S_Update_Mix();
    assert(s_soundtime==50&&s_paintedtime==50&&ticks==1&&paints==1&&locks==1&&unlocks==1);
    statusHr=DSERR_INVALIDCALL;positionHr=DSERR_INVALIDCALL;
    S_Update_Mix();
#ifndef CANDIDATE
    /* Both failed outputs poisoned the old path. */
    assert(ticks==2&&paints==2&&s_soundtime==512&&restores==1&&plays==1);
    puts("baseline falsified: failed cursor wrapped and failed status requested Restore");
    return 0;
#else
    assert(!dma.buffer&&s_soundtime==50&&s_paintedtime==50);
    assert(positions==1&&ticks==1&&paints==1&&locks==1&&unlocks==1&&!restores&&!plays);
    for(int i=1;i<47;i++)S_Update_Mix();
    assert(reports==6&&positions==1&&ticks==1);
    statusHr=DS_OK;
    S_Update_Mix();
    assert(reports==8&&positions==2&&ticks==1&&s_soundtime==50&&s_paintedtime==50);
    positionHr=DS_OK;samplePos=240;S_Update_Mix();
    assert(reports==9&&s_soundtime==60&&s_paintedtime==60&&ticks==2&&paints==2);
    samplePos=20;S_Update_Mix();
    assert(s_soundtime==517&&s_paintedtime==517&&ticks==3&&paints==3);
    stamp=positions;
    dsound_init=0;S_Update_Mix();dsound_init=1;
    pDSBuf=NULL;S_Update_Mix();pDSBuf=&device;
    assert(positions==stamp&&s_soundtime==517&&ticks==3);
    flags=DSBSTATUS_BUFFERLOST;restoreHr=DSERR_INVALIDCALL;S_Update_Mix();
    assert(positions==stamp&&restores==1&&!plays&&ticks==3);
    restoreHr=DS_OK;stillLost=1;S_Update_Mix();
    assert(positions==stamp&&restores==2&&!plays&&ticks==3);
    stillLost=0;failStatusAt=(int)statusCalls+2;S_Update_Mix();
    assert(positions==stamp&&restores==3&&!plays&&ticks==3);
    failStatusAt=0;statusHr=DS_OK;playHr=DSERR_INVALIDCALL;S_Update_Mix();
    assert(positions==stamp&&restores==3&&plays==1&&ticks==3);
    playHr=DS_OK;samplePos=32;S_Update_Mix();
    assert(positions==stamp+1&&plays==2&&ticks==4&&s_soundtime==520);
    statusHr=DSERR_BUFFERLOST;samplePos=40;S_Update_Mix();
    assert(restores==4&&plays==3&&ticks==5&&s_soundtime==522&&!dma.buffer);
    /* Status can fail between the valid cursor read and the actual lock. */
    failStatusAt=(int)statusCalls+2;samplePos=48;
    before=paints;calls=locks;S_Update_Mix();
    assert(!dma.buffer&&locks==calls&&paints==before&&unlocks==calls);
    SNDDMA_BeginPainting();SNDDMA_Submit();
    assert(locks==calls&&unlocks==calls);
    statusHr=DS_OK;failStatusAt=0;lockHr=DSERR_BUFFERLOST;
    S_Update_Mix();assert(locks==calls+2&&paints==before+1&&!dma.buffer);
    calls=locks;before=unlocks;stillLost=1;lockHr=DSERR_BUFFERLOST;
    S_Update_Mix();assert(locks==calls+3&&unlocks==before&&!dma.buffer);
    stillLost=0;lockHr=DSERR_INVALIDPARAM;S_Update_Mix();
    assert(closed==1&&!dma.buffer&&unlocks==before);
    lockHr=DS_OK;unlockHr=DSERR_INVALIDCALL;S_Update_Mix();
    assert(c1dsResult[C1DS_UNLOCK].errors==1&&!dma.buffer);
    unlockHr=DS_OK;S_Update_Mix();assert(!c1dsResult[C1DS_UNLOCK].errors);
    calls=statusCalls;e0331Sink=1;S_Update_Mix();
    assert(calls==statusCalls&&PCMcursor==1&&PCMbegin==1&&PCMsubmit==1);
    /* A paused diagnostic sink must not admit a cursor read. Rebase QPC
     * on resume so the first frame cannot consume the entire queued ring. */
    SNDDMA_Pause(qtrue);
    assert(!stops && SNDDMA_GetDMAPos()<0 && PCMcursor==1);
    SNDDMA_Pause(qfalse);
    assert(e0331Qpc && SNDDMA_GetDMAPos()==80 && PCMcursor==2);
    e0331Sink=0;
    samplePos=72;
    assert(SNDDMA_GetDMAPos()==36);
    before=positions;calls=plays;
    SNDDMA_Pause(qtrue);
    assert(stops==1 && !(flags&DSBSTATUS_PLAYING));
    for(int i=0;i<200;i++){
        SNDDMA_Pause(qtrue);
        assert(SNDDMA_GetDMAPos()<0);
    }
    assert(stops==1&&positions==before&&plays==calls);
    /* Explicit teardown can still clear a stopped ring without Play. */
    SNDDMA_BeginPainting();assert(dma.buffer==ring);SNDDMA_Submit();
    assert(!dma.buffer && plays==calls);
    SNDDMA_Pause(qfalse);
    assert(SNDDMA_GetDMAPos()==36 && plays==calls+1);
    assert(SNDDMA_GetDMAPos()==36 && plays==calls+1);
    stopHr=DSERR_INVALIDCALL;SNDDMA_Pause(qtrue);
    assert(stops==2 && SNDDMA_GetDMAPos()<0 && c1dsResult[C1DS_STOP].errors==1);
    stopHr=DS_OK;SNDDMA_Pause(qtrue);
    assert(stops==3 && !c1dsResult[C1DS_STOP].errors);
    flags=DSBSTATUS_BUFFERLOST;before=restores;
    SNDDMA_Pause(qfalse);
    assert(SNDDMA_GetDMAPos()==36 && plays==calls+2 && restores==before+1);
    puts("DirectSound guard and recovery controls passed");
    return 0;
#endif
}
'''
def source(w,s):
    def fn(t,name):
        a,b,c,d,e,f=definition(t,name)
        return t[a:f]
    candidate='DS_Accept(' in w
    checks=w[w.index('enum { C1DS_STATUS'):w.index('/*\n==================\nSNDDMA_Shutdown')]if candidate else ''
    return PRE+('\n#define CANDIDATE 1\n'if candidate else '')+fn(w,'DSoundError')+'\n'+checks+'\n'+'\n'.join([
        fn(w,'SNDDMA_Pause') if candidate else '',
        fn(w,'SNDDMA_GetDMAPos'),fn(w,'SNDDMA_BeginPainting'),fn(w,'SNDDMA_Submit'),
        fn(s,'S_GetSoundtime'),fn(s,'S_Update_Mix')])+'\n'+POST
def run(win,snd,asan=False,legacy=False,tmpdir=None):
    assert ('DS_Accept(' in win)!=legacy
    code=source(win,snd)
    with tempfile.TemporaryDirectory(prefix='team902ds_',dir=tmpdir)as folder:
        d=Path(folder)
        (d/'ds.c').write_text(code,encoding='utf-8')
        cmd=['cl.exe','/nologo','/TC','/O2','/MT','/std:c11','/W2','/Fe:ds.exe','ds.c','/link','/INCREMENTAL:NO']
        if asan:cmd.insert(1,'/fsanitize=address')
        p=subprocess.run(cmd,cwd=d,capture_output=True)
        if p.returncode:raise RuntimeError((p.stdout+p.stderr).decode('utf8','replace')[:1180])
        p=subprocess.run([d/'ds.exe'],cwd=d,capture_output=True,timeout=15)
        if p.returncode:raise RuntimeError(p.returncode,(p.stdout+p.stderr).decode('utf8','replace')[:1000])
        print('asan',asan,p.stdout.decode().strip())
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    parser.add_argument('--legacy',action='store_true')
    opts=parser.parse_args()
    base=ROOT/'tools/source-revisions/campaign/src'
    run((base/'win32/win_snd.c').read_text('utf-8'),(base/'client/snd_dma.c').read_text('utf-8'),opts.asan,opts.legacy)
if __name__=='__main__':main()
