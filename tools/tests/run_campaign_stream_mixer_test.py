"""Run campaign CGAME dispatch against the actual ENGINE stream service with silent PCM."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"


def source():
    mixer = (GAME.parent / "client/snd_cod1_voice.inc").read_text(encoding="utf-8")
    # Keep open, close, RIFF inspector, seek/read lease checks and stream tick.
    mixer = (mixer[mixer.index('#include "snd_cod1_stream_wav.h"'):mixer.index("static uint64_t SCV_EffectsEpoch")] +
             mixer[mixer.index("static int scvBusy;"):mixer.index("static const float *SCV_Origin")] +
             mixer[mixer.index("static int SCV_Tick"):])
    game = (ROOT / "src/cgame/cg_cod1_voice.inc").read_text(encoding="utf-8")
    # Leave training presentation and subtitle rendering outside this test.
    game = (game[game.index("typedef struct"):game.index("/* The authored opening")] +
            game[game.index("static int CGV_Scope"):game.index("void CG_Cod1VoiceSubtitleDraw")])
    dma=(GAME.parent/"client/snd_dma.c").read_text(encoding="utf-8")
    begin=dma.index("static void S_WriteRawSamples(")
    raw=dma[begin:dma.index("\n}",begin)+2]
    files=(ROOT/"src/qcommon/files.c").read_text(encoding="utf-8")
    start=files.index("int FS_Cod1VoiceOpen(")
    gate=files[start:files.index("\n}",start)+2]
    return CHECK.replace("/* OPEN */",gate).replace("/* RAW */",raw).replace("/* ENGINE */", mixer).replace("/* CGAME */", game)


CHECK = r"""
#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>
#include <assert.h>
#include "bg_cod1_script_sound.h"
#include "bg_cod1_voice_packet.h"
enum {MAX_STREAMING_SOUNDS=12, MAX_RAW_SAMPLES=4096, CA_ACTIVE=1,
      CHAN_VOICE=3,CHAN_LOCAL=5,CHAN_AUTO=0,qtrue=1,FS_SEEK_SET=0};
typedef int fileHandle_t;
typedef struct {int file,samples,entnum,channel,kill;
 struct {int format,channels,width,rate,samples;}info;char name[256];}streamingSound_t;
typedef unsigned char byte;
typedef struct {int left,right;} portable_samplepair_t;
#define Com_DPrintf(...) ((void)0)
static streamingSound_t streamingSounds[MAX_STREAMING_SOUNDS];
static struct {int left,right;} s_rawVolume[MAX_STREAMING_SOUNDS];
static int s_rawend[MAX_STREAMING_SOUNDS],s_rawpainted[MAX_STREAMING_SOUNDS];
static int s_soundtime,s_paintedtime,numStreamingSounds,lockDepth,opens,closes,displacements;
static struct {int speed;} dma={8000};
static struct {int state;} cls={CA_ACTIVE};
static struct {int s_soundStarted,s_soundMute;} snd={1,0};
static void *crit=&snd;
static uint64_t cgCod1ScriptQuakeIncarnation=2,cgCod1ScriptQuakeEpoch=7;
static int CL_Cod1AmbientAuthorityReady(void){return 1;}
static uint32_t CL_Cod1AmbientServerId(void){return 17;}
static uint64_t SCV_EffectsEpoch(void){return cgCod1ScriptQuakeEpoch;}
static void Sys_EnterCriticalSection(void *p){assert(p==crit);lockDepth++;}
static void Sys_LeaveCriticalSection(void *p){assert(p==crit&&lockDepth>0);lockDepth--;}
static int SCA_Reserved(int i){return 0;}
static int S_Cod1MusicPath(const char*from,char*to,int n){
 assert(strlen(from)<(size_t)n);strcpy(to,from);return 1;
}
static int SCL_Reserved(int i){return 0;}
static void ALab_ResetStream(int i){assert(i>=MAX_STREAMING_SOUNDS&&i<MAX_STREAMING_SOUNDS+160);}
static int SCL_DisplaceLoop(const cod1VoiceRequest *r){
 assert(r->packet.sound.channel==3);displacements++;return 1;
}
static struct {int open,position,begun;} file[16];
static unsigned char wav[44+1600]; /* 100 ms of silence at 8 kHz */
static void wave(void){
 memcpy(wav,"RIFF\x64\x06\x00\x00WAVEfmt \x10\x00\x00\x00"
        "\x01\x00\x01\x00\x40\x1f\x00\x00\x80\x3e\x00\x00\x02\x00\x10\x00"
        "data\x40\x06\x00\x00",44);
}
static int FS_FOpenFileRead(const char*p,int*f,int unique){
 assert(unique&&lockDepth);
 for(int i=1;i<16;i++)if(!file[i].open){
  ++opens;file[i].open=1;file[i].position=0;*f=i;return sizeof(wav);
 }
 assert(0);return -1;
}
enum {MAX_FILE_HANDLES=64};
static struct {struct {struct {void *o;} file;} handleFiles;} fsh[MAX_FILE_HANDLES];
/* OPEN */
static void freeHandles(int count){
 for(int i=1;i<MAX_FILE_HANDLES;i++)fsh[i].handleFiles.file.o=i>count?&fsh:NULL;
}
static void resetAfterIO(void);
static int interruptIO;
static int FS_Seek(int f,int n,int origin){
 assert(!n&&origin==FS_SEEK_SET&&file[f].open);file[f].position=0;return 0;
}
static int FS_Read(void *p,int n,int f){
 assert(file[f].open&&n>=0&&file[f].position<=(int)sizeof(wav)-n);
 memcpy(p,wav+file[f].position,n);file[f].position+=n;return n;
}
static void FS_FCloseFile(int f){
 assert(file[f].open&&!file[f].begun);file[f].open=0;++closes;
}
static void Sys_BeginStreamedFile(int f,int n){
 assert(file[f].open&&!file[f].begun&&file[f].position==44);file[f].begun=1;
}
static void Sys_EndStreamedFile(int f){
 assert(file[f].open&&file[f].begun);file[f].begun=0;
}
static int shortRead;
static int Sys_StreamedRead(void *p,int size,int n,int f){
 assert(file[f].begun&&size==1);
 if(shortRead)return 0;
 int got=FS_Read(p,n,f);
 if(interruptIO){interruptIO=0;resetAfterIO();}
 return got;
}
#define SCV_Gains(t,l,r) (*(l)=*(r)=1)
#define Q_strncpyz(p,s,n) strcpy((p),(s))
#define S_ByteSwapRawSamples(f,w,c,p) ((void)0)
/* RAW */
/* ENGINE */
static void resetAfterIO(void){S_Cod1VoiceModuleReset();}
static struct {int time;} cg={500};
static struct {char mapname[64];} cgs;
static int cgBriefing;
static void CGV_BriefingStart(const C1NPacket*p,uint64_t epoch){assert(0);}
#define Q_stricmp _stricmp
#define trap_Cod1VoiceStream S_Cod1VoiceStream
static const char*CG_Cod1LocaleLookupSubtitle(const char*s){return s;}
static int replies,argc;
static char *argv[C1V_ARGC];
static C1DReport sent[1024];
static char code[1024];
static int split(char*b,char**a){
 int n=0;
 for(char*t=strtok(b," ");t;t=strtok(NULL," ")){assert(n<C1V_ARGC);a[n++]=t;}
 return n;
}
static void trap_SendClientCommand(const char*p){
 char b[C1D_CAPACITY],*a[C1V_ARGC];
 assert(replies<1024&&strlen(p)<sizeof(b));strcpy(b,p);
 int n=split(b,a);assert(n==C1D_ARGC);
 code[replies]=p[2];
 if(p[2]=='d')assert(C1D_Decode(n,(const char*const*)a,&sent[replies]));
 else assert(C1V_ControlDecode(n,(const char*const*)a,&sent[replies],'f'));
 ++replies;
}
static int trap_Argc(void){return argc;}
static void trap_Argv(int i,char*b,int n){assert(i<argc&&n>(int)strlen(argv[i]));strcpy(b,argv[i]);}
/* CGAME */
static C1VPacket packet(unsigned channel){
 C1VPacket p={0};
 Cod1SoundPacket*v=&p.sound.sound;
 v->epoch=7;v->sequence=46;v->entity=80;v->channel=channel;
 v->gain=.8f;v->pitch=1;v->dist_min=50;v->dist_max=2500;
 strcpy(v->path,"sound/fx/test.wav");
 p.sound.session=15;p.sound.generation=3;
 return p;
}
static int slot(int sequence){
 for(int i=1;i<=scvUpper;i++)if(SCV_Reserved(i)&&
    scvTracks[i].request.packet.sound.sequence==(unsigned)sequence)return i;
 return 0;
}
static void playAt(int seq,int voice,int ms,int owner){
 char b[C1V_CAPACITY];
 C1VPacket p=packet(voice==2?5:voice?3:0);
 p.sound.sound.sequence=seq;p.sound.sound.entity=owner;
 p.sound.sound.epoch=cgCod1ScriptQuakeEpoch;
 if(voice==1){strcpy(p.subtitle,"SUBTITLE_TEST");p.mix_mode=1;}
 int prev=replies;
 assert(C1V_EncodePacket(b,sizeof(b),&p));
 argc=split(b,argv);CG_Cod1VoiceCommand();
 assert(!lockDepth&&replies==prev+1&&code[prev]==(ms?'d':'f'));
 assert(sent[prev].identity.sequence==(unsigned)seq&&sent[prev].duration==ms);
 if(ms)assert(slot(seq)&&S_Cod1VoiceMixerAt(slot(seq))->stream.channel==(voice==2?CHAN_LOCAL:voice?CHAN_VOICE:CHAN_AUTO));
}
static void play(int seq,int voice,int ms){playAt(seq,voice,ms,80);}
static void stop(int seq,int generation){
 C1DReport r={0};char b[C1D_CAPACITY];
 C1VPacket p=packet(0);
 r.identity=C1N_PacketIdentity(&p.sound);
 r.identity.epoch=cgCod1ScriptQuakeEpoch;
 r.identity.sequence=seq;r.identity.generation=generation;
 assert(C1V_ControlEncode(b,sizeof(b),&r,'x'));argc=split(b,argv);CG_Cod1VoiceStopCommand();
}
static void drain(int seq){
 int i=slot(seq);
 assert(i&&SCV_Tick(i)&&scvTracks[i].draining&&SCV_Tick(i)&&SCV_Reserved(i));
 s_soundtime+=800;cg.time+=100;
 assert(SCV_Tick(i)&&!SCV_Reserved(i));
}
static void empty(void){
 assert(!cgvAuto.used&&!scvAuto.used&&opens==closes&&!lockDepth&&!numStreamingSounds&&!scvCount&&!scvUpper&&!scvFiles&&!scvBytes);
 for(int i=0;i<CGV_Limit();i++)assert(!cgvTracks[i].active);
}
int main(void){
 /* Under a full-scale Q8 sample * 2.0, the old 32-bit product wraps.
  * Also exercise cancellation before a single final saturation. */
 {
  SCVSum sum={0};
  portable_samplepair_t full={32767*256,-32768*256},vol={512,512};
  for(int i=0;i<SCV_CAPACITY;i++)SCV_Mix(&sum,full,vol);
  assert(sum.left==32767LL*512*SCV_CAPACITY&&sum.right==-32768LL*512*SCV_CAPACITY);
  assert(SCV_Narrow(sum.left)==INT32_MAX&&SCV_Narrow(sum.right)==INT32_MIN);
  full.left=-full.left;full.right=-full.right;
  for(int i=0;i<SCV_CAPACITY;i++)SCV_Mix(&sum,full,vol);
  assert(!sum.left&&!sum.right);
 }
 wave();
 play(1,1,100);play(2,0,100);play(3,2,100);
 assert(scvCount==3&&SCV_MasterActive()&&displacements==1&&cgvCaption==80);
 int original=slot(1),retired=slot(2);
 play(4,1,100);
 assert(slot(4)==original&&!slot(1)&&slot(2)&&slot(3)&&scvCount==3&&displacements==2);
 stop(2,2);stop(1,3);assert(slot(2)&&slot(4));
 cod1VoiceRequest wrong=scvTracks[retired].request;
 wrong.operation=C1V_STREAM_STOP;wrong.packet.session++;
 assert(S_Cod1VoiceStream(&wrong)<0&&slot(2));
 drain(2);play(5,0,100);assert(slot(5)==retired);
 int prev=replies;
 CG_Cod1VoiceFrame();
 assert(replies==prev+1&&code[prev]=='f'&&sent[prev].identity.sequence==2&&sent[prev].duration==100);
 assert(slot(5)&&slot(4)&&slot(3)&&cgvCaption==80&&scvCount==3);
 stop(5,3);assert(!slot(5)&&slot(3)&&slot(4));
 shortRead=1;assert(SCV_Tick(slot(3))&&!slot(3));shortRead=0;
 CG_Cod1VoiceFrame();
 assert(replies==prev+2&&code[prev+1]=='f'&&sent[prev+1].identity.sequence==3&&!sent[prev+1].duration);
 assert(!scvAuto.used&&!cgvAuto.used&&slot(4)&&cgvCaption==80);
 drain(4);CG_Cod1VoiceFrame();assert(cgvCaption==-1&&replies==prev+3);empty();
 puts("PASS independent auto streams, replacement, stale stops, drain after reuse and short reads");
 for(int i=10;i<21;i++)play(i,0,100);
 assert(scvCount==11&&scvFiles==SCV_FILES&&scvBytes==1600);
 shortRead=1;play(21,0,0);shortRead=0;
 assert(scvCount==11&&slot(10)&&slot(20));
 stop(15,3);play(22,0,100);assert(scvCount==11&&!slot(15)&&slot(22));
 ++cgCod1ScriptQuakeEpoch;++cgCod1ScriptQuakeIncarnation;CG_Cod1VoiceFrame();empty();
 play(1,0,100);play(2,0,100);play(3,1,100);
 prev=replies;--cg.time;CG_Cod1VoiceFrame();assert(replies==prev+3);empty();
 play(4,0,100);drain(4);stop(4,3);CG_Cod1VoiceFrame();empty();
 puts("PASS owned PCM short read, reset, time reversal and explicit stop after drain");
 for(int i=5;i<5+C1V_AUTO_TRACKS;i++){play(i,0,100);drain(i);}
 assert(cgvAuto.used==C1V_AUTO_TRACKS&&scvAuto.used==C1V_AUTO_TRACKS&&!numStreamingSounds);
 play(200,0,0);prev=replies;CG_Cod1VoiceFrame();
 assert(replies==prev+C1V_AUTO_TRACKS);
 for(int i=0;i<C1V_AUTO_TRACKS;i++)assert(code[prev+i]=='f'&&
   sent[prev+i].identity.sequence==5u+i&&sent[prev+i].duration==100);
 empty();play(201,0,100);stop(201,3);empty();
 freeHandles(0);prev=opens;play(202,1,0);assert(opens==prev);empty();
 freeHandles(1);play(203,1,100);assert(!scvFiles&&scvBytes==1600);freeHandles(63);
 drain(203);CG_Cod1VoiceFrame();empty();
 freeHandles(2);play(204,1,100);assert(scvFiles==1&&!scvBytes);
 /* Reentrant reset after the I/O callback retired the track. */
 interruptIO=1;assert(SCV_Tick(slot(204)));assert(!interruptIO&&!scvCount);
 ++cgCod1ScriptQuakeEpoch;++cgCod1ScriptQuakeIncarnation;CG_Cod1VoiceFrame();empty();
 /* A private PCM read interrupted by a module reset must never publish. */
 freeHandles(1);interruptIO=1;play(1,1,0);
 assert(!interruptIO&&!scvCount);
 ++cgCod1ScriptQuakeEpoch;++cgCod1ScriptQuakeIncarnation;CG_Cod1VoiceFrame();empty();
 /* Failure to prepare replacement PCM preserves the old owner. */
 play(1,1,100);shortRead=1;play(2,1,0);shortRead=0;
 assert(slot(1)&&!slot(2)&&scvCount==1&&scvBytes==1600);
 SCV_CutEntity(80,-1);assert(SCV_Tick(slot(1))&&!slot(1));
 CG_Cod1VoiceFrame();empty();freeHandles(63);
 puts("PASS VFS 0,1,2 free handles, reentrant reset on read, failed replacement, entity stop");
 /* m469 has 16 distinct owners. The first, eighth and fifteenth
  * packets share an automatic alias, each with its own waiter. */
 wav[44]=100;
 for(int n=4;n<=32;n*=2){
  ++cgCod1ScriptQuakeEpoch;++cgCod1ScriptQuakeIncarnation;CG_Cod1VoiceFrame();
  streamingSounds[0].file=42;streamingSounds[3].file=41;
  for(int j=0;j<n;j++)playAt(5+j,j%7!=0,100,203+j);
  assert(scvCount==n&&scvFiles<=SCV_FILES&&opens-closes==scvFiles);
  prev=replies;
  for(int i=1;i<=scvUpper;i++){
   assert(SCV_Tick(i)&&scvTracks[i].draining);
   assert(S_Cod1VoiceMixerAt(i)->raw[s_soundtime&(MAX_RAW_SAMPLES-1)].left==100*256);
  }
  CG_Cod1VoiceFrame();assert(replies==prev);
  s_soundtime+=800;cg.time+=100;
  for(int i=1;i<=scvUpper;i++)assert(SCV_Tick(i));
  CG_Cod1VoiceFrame();assert(replies==prev+n);
  for(int j=0;j<n;j++){
   int found=0;
   for(int i=prev;i<replies;i++)if(sent[i].identity.sequence==5u+j){
    ++found;assert(code[i]=='f'&&sent[i].identity.entity==203u+j&&sent[i].duration==100);
   }
   assert(found==1);
  }
  assert(streamingSounds[0].file==42&&streamingSounds[3].file==41);
  empty();
 }
 puts("PASS 4/8/16/32 mixed identity starts, PCM samples, real drains, independent legacy streams");
 ++cgCod1ScriptQuakeEpoch;++cgCod1ScriptQuakeIncarnation;CG_Cod1VoiceFrame();
 for(int j=0;j<32;j++)playAt(1+j,1,100,101+j);
 for(int j=0;j<C1V_AUTO_TRACKS;j++)playAt(33+j,0,100,210);
 assert(scvCount==SCV_CAPACITY&&scvFiles==SCV_FILES);
 playAt(161,1,0,405);
 assert(scvCount==SCV_CAPACITY&&scvFiles==SCV_FILES);
 playAt(162,1,100,105);assert(!slot(5)&&slot(162));
 ++cgCod1ScriptQuakeEpoch;++cgCod1ScriptQuakeIncarnation;CG_Cod1VoiceFrame();empty();
 S_Cod1VoiceModuleReset();empty();
 puts("PASS 32 voice + 128 auto, over-cap refusal, replacement and teardown");
 puts("PASS 128 pending drains on one entity, bounded capacity and slot reuse");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "stream.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME.parent / "client"), "/I" + str(ROOT / "src/client"),
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "stream.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "stream.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
