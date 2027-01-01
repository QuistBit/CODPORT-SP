"""Follow two GSC blend envelopes through actual client loop and PCM clocks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_blend_packet_test import ROOT, headers
from run_campaign_entity_knob_test import extract
from run_campaign_vehicle_event_test import CAMPAIGN

CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

#define ID_INLINE inline
enum { qfalse=0, qtrue=1, CA_ACTIVE=5, CS_COD1_SCRIPT_EFFECTS=1, FS_SEEK_SET=0,
       CHAN_AUTO=0, CHAN_LOCAL=1, CHAN_WEAPON=2, CHAN_VOICE=3, CHAN_LOCAL_SOUND=5, CHAN_ANNOUNCER=6,
       MAX_GENTITIES=1024, MAX_CHANNELS=80, MAX_STREAMING_SOUNDS=8, MAX_RAW_SAMPLES=64,
       MAX_SFX=20, MAX_QPATH=64, SND_CHUNK_SIZE=1024, SOUND_RANGE_DEFAULT=1250 };
typedef int fileHandle_t,qboolean;
typedef float vec3_t[3];
typedef struct sndBuffer_s {short sndChunk[SND_CHUNK_SIZE];struct sndBuffer_s*next;} sndBuffer;
typedef struct {int inMemory,defaultSound,soundCompressionMethod,soundLength;sndBuffer*soundData;char soundName[64];} sfx_t;
typedef struct {int cod1Alias,master_vol,leftvol,rightvol,doppler;float cod1Pitch,dopplerScale,oldDopplerScale;sfx_t*thesfx;} channel_t;
typedef struct {int left,right;} portable_samplepair_t;
typedef struct {int file,samples,kill,entnum,channel;char name[128];struct {int format,channels,width,rate,samples;}info;} streamingSound_t;
static struct {int s_soundStarted,s_soundMute,s_numSfx;float volCurrent;} snd={1,0,2,1};
static struct {int state;} cls={CA_ACTIVE};
static struct {struct {int stringOffsets[2];char stringData[100];}gameState;} cl;
static struct {int speed;} dma={22050};
static struct {float value;int integer;} vol={1},mute,*s_volume=&vol,*s_mute=&mute;
static sfx_t s_knownSfx[MAX_SFX];
static int s_soundtime,s_paintedtime,snd_vol=256,numStreamingSounds,s_rawend[8],s_rawpainted[8];
static streamingSound_t streamingSounds[8];
static portable_samplepair_t paintbuffer[64],s_rawVolume[8];
static vec3_t listener_origin;
static void *crit=&cl;
static int draws,opens,closes,registered,raw,position,displaced,started,ended,lockDepth;
static unsigned char wave[1048576];
static int bytes,offset,frames;
static sndBuffer chunks[128];
static int draw(void){++draws;return (draws*31)&32767;}
#define rand draw
#define Q_stricmp _stricmp
#define Q_strncpyz(d,s,n) snprintf(d,n,"%s",s)
#define ALab_Active() 0
#define ALab_LoadedReady(x) 0
#define ALab_LoadedRelease(i,c) ((void)0)
#define ALab_LoadedAbort(c) ((void)0)
#define ALab_ResetStream(i) ((void)0)
#define SCA_Reserved(i) 0
#define SCV_Reserved(i) 0
#define SCV_MasterActive() 0
#define CL_Cod1AmbientServerId() 81
#define CL_Cod1AmbientAuthorityReady() 1
#define SCV_EffectsEpoch() 72
#define Sys_EnterCriticalSection(lock) (++lockDepth)
#define Sys_LeaveCriticalSection(lock) (--lockDepth)
#define Sys_BeginStreamedFile(f,n) (++started)
#define Sys_EndStreamedFile(f) (++ended)
#define S_ByteSwapRawSamples(f,w,c,d) ((void)0)
#include "snd_cod1_alias.h"
#include "snd_cod1_loaded_owner.h"
#include "../game/bg_cod1_loop_sound.h"
static int S_Cod1AliasMasterActive(void);
static int SCL_DisplaceFinite(const C1LPacket*p){assert(p->sound.channel==3);++displaced;return 1;}
static int S_RegisterSound(const char*path,int compressed){
    assert(!compressed&&!strcmp(path,s_knownSfx[1].soundName));++registered;return 1;
}
/* The ambient cache has its own decoder tests. Supply the synthetic PCM
 * under a separate cache path and check the loop's live ownership here. */
typedef struct AmbientLease cod1AmbientSoundLease_t;
static int decodeCalls,decodeFailure;
static int SCA_DecodedPath(const char*source,char result[MAX_QPATH],const cod1AmbientSoundLease_t*lease,
                           int(*current)(void*),void*context){
    assert(!lease&&current&&current(context)&&lockDepth==1);
    assert(!strcmp(source,"sound/test/rumble.MP3"));++decodeCalls;
    if(decodeFailure==1)return 0;
    strcpy(result,"cod1cache/rumble.wav");
    if(decodeFailure==2)snd.s_soundMute=1;
    return 1;
}
static int FS_FOpenFileRead(const char*path,int*file,int unique){
    assert(!strcmp(path,decodeCalls?"cod1cache/rumble.wav":"sound/test/rumble.wav")&&unique);
    position=0;*file=13;opens++;return bytes;
}
static void FS_FCloseFile(int f){assert(f==13);++closes;}
static int FS_Seek(int f,int pos,int mode){assert(f==13&&!pos&&!mode);position=0;return 0;}
static int FS_Read(void*out,int n,int f){
    assert(f==13&&n>=0&&n<=bytes-position);memcpy(out,wave+position,n);position+=n;return n;
}
static int Sys_StreamedRead(void*buf,int stride,int n,int f){
    assert(stride==1&&started==ended+1);return FS_Read(buf,n,f);
}
static void S_SpatializeOrigin(vec3_t origin,int volume,int*l,int*r,float range){
    assert(range>0);*l=*r=volume;
}
static void S_Cod1SpatializeSlave(const float*origin,int volume,int*l,int*r,float min,float max,float cap){
    assert(cap<0&&max>=min);*l=*r=volume;
}
static void S_RawSamples(int n,int rate,int width,int channels,const unsigned char*b,float left,float right,int i){
    assert(n>0&&rate==dma.speed&&width==2&&channels==1&&left==right&&left>=0);
    assert(!memcmp(b,wave+offset+(raw%frames)*2,n*2));raw+=n;s_rawend[i]+=n;
}
@MIX@
@STREAM@
@OWNER@

static void put32(int pos,int x){memcpy(wave+pos,&x,4);}
static void fixtures(void){
    int i;
    offset=44;frames=91;bytes=offset+2*frames;
    memcpy(wave,"RIFF",4);memcpy(wave+8,"WAVEfmt ",8);memcpy(wave+36,"data",4);
    put32(4,bytes-8);put32(16,16);put32(20,65537);put32(24,22050);
    put32(28,44100);put32(32,(16<<16)+2);put32(40,frames*2);
    for(i=0;i<frames*2;i++)wave[44+i]=(unsigned char)(i*11+19);
    s_knownSfx[1].soundLength=1237;
    for(i=0;i<1237;i++)chunks[i/1024].sndChunk[i%1024]=(short)(i-402);
    chunks[0].next=chunks+1;
}
static void init(void){
    cod1LoopStreamRequest r={0};
    fixtures();s_knownSfx[1].inMemory=1;s_knownSfx[1].soundData=chunks;
    strcpy(s_knownSfx[1].soundName,"sound/test/rotor.wav");
    cl.gameState.stringOffsets[1]=1;assert(CQ_EncodeMetadata(cl.gameState.stringData+1,99,72));
    r.operation=C1L_RESET;r.incarnation=1;r.packet.sound.epoch=72;
    assert(S_Cod1LoopStream(&r));S_Cod1LoadedLoaded(s_knownSfx+1);
}
static cod1LoopStreamRequest make(int channel,int frame,float x){
    cod1LoopStreamRequest r={0};C1LPacket*p=&r.packet;C1LParameters k;
    r.operation=C1L_UPDATE;r.incarnation=1;r.frame=frame;
    p->entity_epoch=77;p->generation=11;p->live=1;p->native_parameters=C1L_BLEND;
    p->sound.epoch=72;p->sound.sequence=2*frame+channel;p->sound.entity=103+channel;
    p->sound.dist_min=channel==2?1550:500000;p->sound.dist_max=channel==2?5000:500000;
    p->sound.origin[0]=(float)frame;p->sound.channel=channel;
    strcpy(p->sound.path,channel==2?s_knownSfx[1].soundName:"sound/test/rumble.wav");
    strcpy(p->alias,channel==2?"rotor_low":"rumble_low");
    p->blend.second=channel==2?1.5f:1.25f;p->blend.pitch=1;p->blend.fraction=x;
    assert(C1L_BlendDraws(&p->blend,0,0,&k));p->refresh_gain=k.refresh_gain;
    assert(C1L_RequestValid(&r));return r;
}
static void endFrame(int frame){
    cod1LoopStreamRequest r={0};
    r.operation=C1L_END_FRAME;r.packet.sound.epoch=72;r.frame=frame;r.incarnation=1;
    assert(S_Cod1LoopStream(&r)&&!lockDepth);
}
static void singleVoice(int frame){
    SLDLane*l=sldLanes;
    cod1LoopStreamRequest r=make(2,frame,0),prior;
    C1LPacket*p=&r.packet;
    int start=s_paintedtime,wasDraws=draws,wasOpens=opens,wasRegistered=registered,j;
    uint64_t cursor;
    p->native_parameters=C1L_SAMPLE;p->sound.channel=3;
    strcpy(p->alias,"water_loop");
    p->range.volume_min=p->range.volume_max=p->range.pitch_min=p->range.pitch_max=1;
    p->refresh_gain=.8f;p->sound.dist_min=1200;p->sound.dist_max=3600;p->sound.origin[0]=3601;
    assert(C1L_RequestValid(&r)&&S_Cod1LoopStream(&r)==C1L_OUT_OF_RANGE);
    assert(draws==wasDraws&&registered==wasRegistered&&!l->active);endFrame(frame);
    r.frame++;p->sound.sequence++;p->sound.origin[0]=32;
    assert(S_Cod1LoopStream(&r)==C1L_PLAYING);prior=r;
    cursor=l->playback;
    assert(l->active&&cursor&&l->request.key.channel==CHAN_VOICE&&l->request.native_channel==C1SC_VOICE);
    assert(l->request.spatial&&!l->request.mix_mode&&!S_Cod1LoadedMasterActive());
    assert(draws==wasDraws+2&&registered==wasRegistered+1&&opens==wasOpens&&!numStreamingSounds);
    endFrame(frame+1);
    memset(paintbuffer,0,sizeof(paintbuffer));
    S_Cod1LoadedMix(s_paintedtime,64);
    assert(l->channel.master_vol>0);
    for(j=0;j<64;j++)assert(paintbuffer[j].left==chunks[0].sndChunk[j]*l->channel.master_vol);
    s_soundtime+=64;s_paintedtime+=64;
    r.frame++;p->sound.sequence++;p->sound.origin[0]=48;
    assert(S_Cod1LoopStream(&r)==C1L_PLAYING);
    assert(l->playback==cursor&&l->start==start&&l->request.origin[0]==48);
    assert(draws==wasDraws+2&&registered==wasRegistered+1&&opens==wasOpens&&!numStreamingSounds);
    p->generation++;assert(!S_Cod1LoopStream(&r)&&l->playback==cursor);p->generation--;
    prior.operation=C1L_STOP;prior.frame=r.frame;assert(!S_Cod1LoopStream(&prior)&&l->active);
    endFrame(frame+2);
    memset(paintbuffer,0,sizeof(paintbuffer));
    S_Cod1LoadedMix(s_paintedtime,64);
    for(j=0;j<64;j++)assert(paintbuffer[j].left==chunks[0].sndChunk[64+j]*l->channel.master_vol);
    s_soundtime+=64;s_paintedtime+=64;
    r.frame++;r.operation=C1L_STOP;assert(S_Cod1LoopStream(&r)&&!l->active);
    endFrame(frame+3);
}
static void cachedStream(int frame){
    cod1LoopStreamRequest r=make(3,frame,0);
    C1LPacket*p=&r.packet;
    int wasOpens=opens,wasCloses=closes;
    assert(!decodeCalls&&!numStreamingSounds);
    p->native_parameters=1;p->refresh_gain=.8f;
    p->range.volume_min=p->range.volume_max=p->range.pitch_min=p->range.pitch_max=1;
    strcpy(p->sound.path,"sound/test/rumble.MP3");
    assert(C1L_RequestValid(&r));
    for(decodeFailure=1;decodeFailure<=2;decodeFailure++){
        assert(!S_Cod1LoopStream(&r)&&!lockDepth&&decodeCalls==decodeFailure);
        assert(!numStreamingSounds&&!SCL_Reserved(7)&&opens==wasOpens&&closes==wasCloses);
        snd.s_soundMute=0;
    }
    decodeFailure=0;raw=0;
    for(int i=1;i<=2;i++){
        assert(S_Cod1LoopStream(&r)==C1L_PLAYING&&opens==wasOpens+1&&decodeCalls==3);
        assert(!strcmp(streamingSounds[7].name,p->sound.path)&&!strcmp(sclTracks[7].request.packet.sound.path,p->sound.path));
        endFrame(r.frame);
        assert(SCL_Tick(7)&&raw==64*i);
        s_soundtime+=64;s_paintedtime+=64;
        if(i==1){r.frame++;p->sound.sequence++;}
    }
    r.frame++;r.operation=C1L_STOP;
    assert(S_Cod1LoopStream(&r)&&!numStreamingSounds&&closes==wasCloses+1&&ended==started);
    endFrame(r.frame);
    puts("PASS cached stream identity, refresh, PCM rewind, decode failure and invalidated lease");
}
int main(void){
    int i,j,base,n=301;uint64_t cursor=0;
    cod1LoopStreamRequest a,b,bad,prior;
    init();
    a=make(2,1,1);a.packet.sound.origin[0]=5001;
    b=make(3,1,1);b.packet.sound.origin[0]=500001;
    assert(S_Cod1LoopStream(&a)==C1L_OUT_OF_RANGE&&S_Cod1LoopStream(&b)==C1L_OUT_OF_RANGE);
    assert(!draws&&!opens&&!registered);endFrame(1);
    for(i=0;i<n;i++){
        float x=(i<=150?i:300-i)/150.f;
        SLDLane*l=sldLanes;
        SCLTrack*t=sclTracks+7;
        a=make(2,i+2,x);b=make(3,i+2,x);
        assert(S_Cod1LoopStream(&a)==C1L_PLAYING);
        assert(S_Cod1LoopStream(&b)==C1L_PLAYING);
        if(!i){cursor=l->playback;prior=a;}
        assert(cursor&&cursor==l->playback&&l->start==0&&l->last_clock==s_paintedtime);
        assert(l->request.key.channel==CHAN_WEAPON&&l->request.native_channel==C1SC_WEAPON);
        assert(l->request.mix_mode==1&&S_Cod1LoadedMasterActive()&&S_Cod1LoadedUsesSfx(s_knownSfx+1));
        assert(l->request.origin[0]==(float)(i+2)&&l->channel.cod1Pitch==1);
        assert(l->channel.master_vol==(int)(127*a.packet.refresh_gain+.5f));
        assert(t->active&&t->gain==b.packet.refresh_gain&&t->effectiveRate==22050);
        assert(streamingSounds[7].channel==CHAN_VOICE&&numStreamingSounds==1);
        assert(draws==4&&opens==1&&registered==1&&displaced==1);
        if(i==80){
            assert(!S_Cod1LoopStream(&prior));prior.operation=C1L_STOP;assert(!S_Cod1LoopStream(&prior));
            bad=a;bad.packet.sound.origin[1]++;assert(!S_Cod1LoopStream(&bad));
            bad=b;bad.packet.sound.origin[1]++;assert(!S_Cod1LoopStream(&bad));
            bad=a;bad.packet.blend.fraction=NAN;assert(!S_Cod1LoopStream(&bad));
            assert(l->playback==cursor&&t->active);
        }
        endFrame(i+2);
        memset(paintbuffer,0,sizeof(paintbuffer));
        S_Cod1LoadedMix(s_paintedtime,64);
        for(j=0;j<64;j++){
            base=(i*64+j)%s_knownSfx[1].soundLength;
            assert(paintbuffer[j].left==chunks[base/1024].sndChunk[base%1024]*l->channel.master_vol);
            assert(paintbuffer[j].left==paintbuffer[j].right);
        }
        assert(SCL_Tick(7)&&raw==(i+1)*64);
        assert(s_rawVolume[7].left==(int)(256*b.packet.refresh_gain));
        s_soundtime+=64;s_paintedtime+=64;
    }
    a.operation=b.operation=C1L_STOP;a.frame=b.frame=n+2;
    assert(S_Cod1LoopStream(&a)&&S_Cod1LoopStream(&b));
    assert(!numStreamingSounds&&!S_Cod1LoadedMasterActive()&&!S_Cod1LoadedUsesSfx(NULL));
    assert(!sldLanes[0].active&&!sclTracks[7].active&&closes==1&&ended==started);
    endFrame(n+2);
    a=make(2,n+3,.6f);b=make(3,n+3,.6f);
    assert(S_Cod1LoopStream(&a)&&S_Cod1LoopStream(&b)&&draws==8&&registered==2&&opens==2);
    assert(sldLanes[0].playback!=cursor);
    endFrame(n+3);endFrame(n+4);
    assert(!numStreamingSounds&&!S_Cod1LoadedUsesSfx(NULL)&&closes==2&&started==ended);
    singleVoice(n+5);
    cachedStream(n+9);
    puts("PASS 301 paired PCM blocks and single loaded voice, stable cursors, stop and expiry");
    return 0;
}
"""


def source(folder):
    game = folder / "game"
    game.mkdir()
    client = folder / "client"
    client.mkdir()
    headers(game)
    (game / "bg_cod1_sound_channel.h").write_bytes((ROOT / "src/game/bg_cod1_sound_channel.h").read_bytes())
    base = ROOT / "src/client"
    overlay = CAMPAIGN / "src/client"
    for name in ("alias.h", "loaded_owner.h", "loop_sample.inc", "stream_wav.h", "loaded_loop.inc"):
        name = "snd_cod1_" + name
        path = overlay / name
        if not path.is_file():
            path = base / name
        (client / name).write_bytes(path.read_bytes())
    mix = extract(overlay / "snd_mix.c", "static void S_PaintChannelFrom16(", "/*\n")
    assert "void S_Cod1LoadedPaintFinite(" in mix
    stream = (overlay / "snd_cod1_loop_sound.inc").read_text(encoding="utf-8")
    stream = stream[:stream.index("/* 443440 refreshes")] + stream[stream.index('#include "snd_cod1_loop_sample.inc"'):]
    # The test runs the software mixer. No OpenAL device or finite speech owner is opened.
    al = extract(base / "snd_cod1_loaded_al.inc", "static void SLD_Bump(", "typedef struct {uint64_t operation;")
    al += """
    static int SLD_ApplyAL(int slot,const SLDLane*l,int clock,uint64_t op){
        return op==sldRevision && SLD_Current() && SLD_ResourceCurrent(l);
    }
    """
    owner = (base / "snd_cod1_loaded_owner.inc").read_text(encoding="utf-8")
    owner = owner.replace('#include "snd_cod1_loaded_al.inc"', al)
    return CHECK.replace("@MIX@", mix).replace("@STREAM@", stream).replace("@OWNER@", owner)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        code = source(path)
        (path / "client/test.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", ROOT / "src/game", "test.c",
                        "/link", "/incremental:no", "/stack:8388608"], cwd=path / "client", check=True)
        subprocess.run([path / "client/test.exe"], cwd=path / "client", check=True)


if __name__ == "__main__":
    main()
