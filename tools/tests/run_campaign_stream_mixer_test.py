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
    return CHECK.replace("/* ENGINE */", mixer).replace("/* CGAME */", game)


CHECK = r"""
#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>
#include <assert.h>
#include "bg_cod1_script_sound.h"
#include "bg_cod1_voice_packet.h"
enum {MAX_STREAMING_SOUNDS=12, MAX_RAW_SAMPLES=4096, CA_ACTIVE=1,
      CHAN_VOICE=3,CHAN_AUTO=0,qtrue=1,FS_SEEK_SET=0};
typedef int fileHandle_t;
typedef struct {int file,samples,entnum,channel,kill;
 struct {int format,channels,width,rate,samples;}info;char name[256];}streamingSound_t;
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
static int SCL_Reserved(int i){return 0;}
static void ALab_ResetStream(int i){assert(i>0&&i<MAX_STREAMING_SOUNDS);}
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
 return shortRead?0:FS_Read(p,n,f);
}
#define SCV_Gains(t,l,r) (*(l)=*(r)=1)
#define Q_strncpyz(p,s,n) strcpy((p),(s))
#define S_ByteSwapRawSamples(f,w,c,p) ((void)0)
static void S_RawSamples(int frames,int rate,int width,int channels,unsigned char*p,float l,float r,int i){
 assert(width==2&&channels==1&&rate==8000&&frames==800);s_rawend[i]+=frames;
}
/* ENGINE */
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
 for(int i=1;i<MAX_STREAMING_SOUNDS;i++)if(SCV_Reserved(i)&&
    scvTracks[i].request.packet.sound.sequence==(unsigned)sequence)return i;
 return 0;
}
static void play(int seq,int voice,int ms){
 char b[C1V_CAPACITY];
 C1VPacket p=packet(voice?3:0);
 p.sound.sound.sequence=seq;
 p.sound.sound.epoch=cgCod1ScriptQuakeEpoch;
 if(voice){strcpy(p.subtitle,"SUBTITLE_TEST");p.mix_mode=1;}
 int prev=replies;
 assert(C1V_EncodePacket(b,sizeof(b),&p));
 argc=split(b,argv);CG_Cod1VoiceCommand();
 assert(!lockDepth&&replies==prev+1&&code[prev]==(ms?'d':'f'));
 assert(sent[prev].identity.sequence==(unsigned)seq&&sent[prev].duration==ms);
 if(ms)assert(slot(seq)&&streamingSounds[slot(seq)].channel==(voice?CHAN_VOICE:CHAN_AUTO));
}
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
 assert(!cgvAuto.used&&!scvAuto.used&&opens==closes&&!lockDepth&&!numStreamingSounds);
 for(int i=0;i<CGV_Limit();i++)assert(!cgvTracks[i].active);
}
int main(void){
 wave();
 play(1,1,100);play(2,0,100);play(3,0,100);
 assert(numStreamingSounds==3&&SCV_MasterActive()&&displacements==1&&cgvCaption==80);
 int original=slot(1),retired=slot(2);
 play(4,1,100);
 assert(slot(4)==original&&!slot(1)&&slot(2)&&slot(3)&&numStreamingSounds==3&&displacements==2);
 stop(2,2);stop(1,3);assert(slot(2)&&slot(4));
 cod1VoiceRequest wrong=scvTracks[retired].request;
 wrong.operation=C1V_STREAM_STOP;wrong.packet.session++;
 assert(S_Cod1VoiceStream(&wrong)<0&&slot(2));
 drain(2);play(5,0,100);assert(slot(5)==retired);
 int prev=replies;
 CG_Cod1VoiceFrame();
 assert(replies==prev+1&&code[prev]=='f'&&sent[prev].identity.sequence==2&&sent[prev].duration==100);
 assert(slot(5)&&slot(4)&&slot(3)&&cgvCaption==80&&numStreamingSounds==3);
 stop(5,3);assert(!slot(5)&&slot(3)&&slot(4));
 shortRead=1;assert(SCV_Tick(slot(3))&&!slot(3));shortRead=0;
 CG_Cod1VoiceFrame();
 assert(replies==prev+2&&code[prev+1]=='f'&&sent[prev+1].identity.sequence==3&&!sent[prev+1].duration);
 assert(!scvAuto.used&&!cgvAuto.used&&slot(4)&&cgvCaption==80);
 drain(4);CG_Cod1VoiceFrame();assert(cgvCaption==-1&&replies==prev+3);empty();
 puts("PASS independent auto streams, replacement, stale stops, drain after reuse and short reads");
 for(int i=10;i<21;i++)play(i,0,100);
 play(21,0,0);assert(numStreamingSounds==11&&slot(10)&&slot(20));
 stop(15,3);play(22,0,100);assert(numStreamingSounds==11&&!slot(15)&&slot(22));
 ++cgCod1ScriptQuakeEpoch;++cgCod1ScriptQuakeIncarnation;CG_Cod1VoiceFrame();empty();
 play(1,0,100);play(2,0,100);play(3,1,100);
 prev=replies;--cg.time;CG_Cod1VoiceFrame();assert(replies==prev+3);empty();
 play(4,0,100);drain(4);stop(4,3);CG_Cod1VoiceFrame();empty();
 puts("PASS physical slot exhaustion, reset, time reversal and explicit stop after drain");
 for(int i=5;i<5+C1V_AUTO_TRACKS;i++){play(i,0,100);drain(i);}
 assert(cgvAuto.used==C1V_AUTO_TRACKS&&scvAuto.used==C1V_AUTO_TRACKS&&!numStreamingSounds);
 play(200,0,0);prev=replies;CG_Cod1VoiceFrame();
 assert(replies==prev+C1V_AUTO_TRACKS);
 for(int i=0;i<C1V_AUTO_TRACKS;i++)assert(code[prev+i]=='f'&&
   sent[prev+i].identity.sequence==5u+i&&sent[prev+i].duration==100);
 empty();play(201,0,100);stop(201,3);empty();S_Cod1VoiceModuleReset();empty();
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
