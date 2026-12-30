"""MSVC x86 control for the DirectSound startup return codes and order."""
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
#define SECONDARY_BUFFER_SIZE 4096
enum { COM, V8, V1, INIT, COOP, HW, SW, PLAY, CAPS, PAINT, SUBMIT, TEARDOWN, PCM, TOTAL };
static HRESULT statuses[TOTAL];
static int calls[TOTAL],pcm,dsound_init,sample16;
static unsigned c1dsResult[6]; /* Optional runtime diagnostics reset at startup. */
static DWORD gSndBufSize;
static unsigned char ring[SECONDARY_BUFFER_SIZE];
static struct {HWND hWnd;} g_wv;
static struct {int integer;} hz={22},*s_khz=&hz;
static struct {int channels,samplebits,speed,samples,submission_chunk;unsigned char *buffer;} dma;
static IDirectSound device;
static IDirectSoundBuffer buffer;
static IDirectSoundVtbl deviceVt;
static IDirectSoundBufferVtbl bufferVt;
static LPDIRECTSOUND pDS;
static LPDIRECTSOUNDBUFFER pDSBuf;
static char logText[2048],trace[64];
static int ntrace;
static HRESULT step(int stage){
    assert(stage>=0 && stage<TOTAL && ntrace<62);
    trace[ntrace++]="c81iohsplbuxt"[stage];trace[ntrace]=0;
    calls[stage]++;
    return statuses[stage];
}
static void Com_Printf(const char *fmt,...){
    size_t n=strlen(logText);
    va_list ap;va_start(ap,fmt);
    assert(vsnprintf(logText+n,sizeof(logText)-n,fmt,ap)>0);
    va_end(ap);
}
static void Com_DPrintf(const char *fmt,...){}
static int Cvar_VariableIntegerValue(const char *name){assert(!strcmp(name,"s_e0331Pcm"));return pcm;}
static qboolean E0331PcmInit(void){step(PCM);return qtrue;}
static void SNDDMA_BeginPainting(void){step(PAINT);dma.buffer=ring;}
static void SNDDMA_Submit(void){assert(dma.buffer==ring);step(SUBMIT);dma.buffer=NULL;}
static void SNDDMA_Shutdown(void){step(TEARDOWN);pDS=NULL;pDSBuf=NULL;dsound_init=0;}
static HRESULT createDevice(int version,void **result){
    HRESULT hr=step(version);
    *result=FAILED(hr)?NULL:&device;
    return hr;
}
#define CoInitialize(arg) step(COM)
#define CoCreateInstance(clsid,outer,context,iid,result) createDevice(strstr(#clsid,"8")?V8:V1,result)
static HRESULT WINAPI initialize(LPDIRECTSOUND self,LPCGUID guid){
    assert(self==&device && !guid);return step(INIT);
}
static HRESULT WINAPI coop(LPDIRECTSOUND self,HWND win,DWORD level){
    assert(self==&device && win==g_wv.hWnd && level==DSSCL_PRIORITY);return step(COOP);
}
static HRESULT WINAPI createBuffer(LPDIRECTSOUND self,LPCDSBUFFERDESC d,LPDIRECTSOUNDBUFFER *out,LPUNKNOWN other){
    HRESULT hr;int stage=d->dwFlags&DSBCAPS_LOCHARDWARE?HW:SW;
    assert(self==&device && !other && d->dwSize==sizeof(*d));
    assert(d->dwFlags==((stage==HW?DSBCAPS_LOCHARDWARE:DSBCAPS_LOCSOFTWARE) |
                          (calls[V1]?0:DSBCAPS_GETCURRENTPOSITION2)));
    assert(d->dwBufferBytes==SECONDARY_BUFFER_SIZE && d->lpwfxFormat->nChannels==2 &&
           d->lpwfxFormat->nSamplesPerSec==22050 && d->lpwfxFormat->wBitsPerSample==16 &&
           d->lpwfxFormat->nBlockAlign==4 && d->lpwfxFormat->nAvgBytesPerSec==88200);
    hr=step(stage);*out=hr==DS_OK?&buffer:NULL;return hr;
}
static HRESULT WINAPI play(LPDIRECTSOUNDBUFFER self,DWORD one,DWORD two,DWORD flags){
    assert(self==&buffer && !one && !two && flags==DSBPLAY_LOOPING);return step(PLAY);
}
static HRESULT WINAPI caps(LPDIRECTSOUNDBUFFER self,LPDSBCAPS out){
    HRESULT hr=step(CAPS);assert(self==&buffer && out->dwSize==sizeof(*out));
    out->dwBufferBytes=hr==DS_OK?SECONDARY_BUFFER_SIZE:0xffffffffu;
    return hr;
}
'''
POST=r'''
static void prep(void){
    memset(statuses,0,sizeof(statuses));memset(calls,0,sizeof(calls));memset(ring,127,sizeof(ring));
    logText[0]=trace[0]=0;pcm=dsound_init=ntrace=0;pDS=NULL;pDSBuf=NULL;
    gSndBufSize=0;sample16=0;
}
static void fail(int s){statuses[s]=(HRESULT)(0x80040000UL+s);}
static void run(int expect,const char *order){
    assert(SNDDMA_Init()==expect);
    if(strcmp(trace,order))fprintf(stderr,"observed %s expected %s\n",trace,order);
    assert(!strcmp(trace,order));
    if(pcm){assert(!*logText);return;}
    assert(dsound_init==expect);
    if(expect){
        assert(calls[TEARDOWN]==0 && sample16==1 && gSndBufSize==SECONDARY_BUFFER_SIZE &&
            dma.speed==22050 && dma.channels==2 && dma.samplebits==16 &&
            dma.submission_chunk==1 && dma.samples==SECONDARY_BUFFER_SIZE/2 &&
            ring[0]==0 && ring[SECONDARY_BUFFER_SIZE-1]==0);
    }else{
        assert(calls[TEARDOWN]==1 && !gSndBufSize && !calls[PAINT] && !calls[SUBMIT] &&
               ring[0]==127 && ring[SECONDARY_BUFFER_SIZE-1]==127);
    }
}
static void message(int s,const char *where){
    char label[150];snprintf(label,sizeof(label),"%s=0x%08lx",where,(unsigned long)statuses[s]);
    if(CANDIDATE)assert(strstr(logText,label));
    else assert(!strstr(logText,label));
}
int main(void){
    deviceVt.Initialize=initialize;deviceVt.SetCooperativeLevel=coop;deviceVt.CreateSoundBuffer=createBuffer;
    bufferVt.Play=play;bufferVt.GetCaps=caps;device.lpVtbl=&deviceVt;buffer.lpVtbl=&bufferVt;
    prep();run(1,"c8iohplbu");assert(!strstr(logText,"DirectSound init:"));
    prep();statuses[COM]=S_FALSE;run(1,"c8iohplbu");assert(!strstr(logText,"DirectSound init:"));
    prep();pcm=1;run(1,"t");
    prep();fail(COM);run(1,"c8iohplbu");message(COM,"CoInitialize");
    prep();fail(V8);run(1,"c81iohplbu");assert(!strstr(logText,"DirectSound init:"));
    prep();fail(V8);fail(V1);run(0,"c81x");message(V8,"CoCreateInstance8");message(V1,"CoCreateInstance");
    prep();fail(INIT);run(1,"c8iohplbu");message(INIT,"Initialize");
    prep();fail(INIT);fail(COOP);run(0,"c8iox");message(INIT,"Initialize");message(COOP,"SetCooperativeLevel");
    prep();fail(COOP);run(0,"c8iox");message(COOP,"SetCooperativeLevel");
    prep();fail(HW);run(1,"c8iohsplbu");assert(!strstr(logText,"DirectSound init:"));
    prep();fail(V8);fail(HW);run(1,"c81iohsplbu");assert(!strstr(logText,"DirectSound init:"));
    prep();fail(HW);fail(SW);run(0,"c8iohsx");message(HW,"CreateSoundBuffer(hardware)");message(SW,"CreateSoundBuffer(software)");
    prep();fail(PLAY);run(0,"c8iohpx");message(PLAY,"Play");
    prep();fail(CAPS);run(0,"c8iohplx");message(CAPS,"GetCaps");
    prep();statuses[CAPS]=S_FALSE;run(0,"c8iohplx");message(CAPS,"GetCaps");
    puts(CANDIDATE?"DirectSound startup: 15 paths with exact HRESULT diagnostics":"DirectSound baseline: 15 paths, no HRESULT diagnostics");
    return 0;
}
'''
def source(w):
    def fn(name):
        a,b,c,d,e,f=definition(w,name)
        return w[a:f]
    candidate=int('DirectSound init: CoInitialize' in w)
    return PRE+f'\n#define CANDIDATE {candidate}\n'+fn('SNDDMA_InitDS')+'\n'+fn('SNDDMA_Init')+'\n'+POST
def run(win,asan=False,legacy=False,tmpdir=None):
    assert ('DirectSound init: CoInitialize' in win)!=legacy
    code=source(win)
    with tempfile.TemporaryDirectory(prefix='team902dsi_',dir=tmpdir)as folder:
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
    run((base/'win32/win_snd.c').read_text('utf-8'),opts.asan,opts.legacy)
if __name__=='__main__':main()
