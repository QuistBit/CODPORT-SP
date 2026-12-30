"""Run the reverb command parser and the live DMA mixer against owned mono PCM."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN


def stage(folder, campaign):
    pending = [Path("src/client/snd_dma.c"), Path("src/client/snd_mix.c"),
               Path("src/cgame/cg_cod1_reverb.inc")]
    copied = set()
    while pending:
        path = pending.pop()
        if path in copied:
            continue
        copied.add(path)
        source = CAMPAIGN / path if campaign and (CAMPAIGN / path).is_file() else ROOT / path
        target = folder / path
        target.parent.mkdir(exist_ok=True, parents=True)
        data = source.read_bytes()
        target.write_bytes(data)
        for part in re.findall(rb'(?m)^\s*#\s*include\s+"([^"]+)"', data):
            inc = (ROOT / path.parent / part.decode("ascii")).resolve().relative_to(ROOT)
            if (campaign and (CAMPAIGN / inc).is_file()) or (ROOT / inc).is_file():
                pending.append(inc)


def fixture(folder, campaign):
    from run_campaign_entity_knob_test import extract, routine
    client = folder / "src/client"
    dma = client / "snd_dma.c"
    mix = (client / "snd_mix.c").read_text(encoding="utf-8")
    assert mix.index("S_Cod1ReverbMix(paintbuffer") < mix.index("S_TransferPaintBuffer( end );")
    if campaign:
        assert mix.index("S_Cod1LoadedMix(s_paintedtime") < mix.index("S_Cod1ReverbMix(paintbuffer")
    voice = client / "snd_cod1_voice.inc"
    loop = client / "snd_cod1_loop_sound.inc"
    parts = [
        extract(dma, '#include "snd_local.h"', "void S_Play_f("),
        extract(dma, "snd_t snd;", "/*\n==============="),
        routine(ROOT / "src/game/q_math.c", "vec_t VectorLength("),
        extract(voice, '#include "../game/bg_cod1_voice_stream.h"', "static SCVLease SCV_Lease("),
        extract(voice, "static int SCV_MasterActive(", "static void SCV_Gains("),
        extract(loop, '#include "../game/bg_cod1_loop_sound.h"', "static SCLLease SCL_Lease("),
    ]
    if campaign:
        owner = client / "snd_cod1_loaded_owner.inc"
        parts.extend([extract(owner, "typedef struct {", "/* Original loaded pools"),
                      extract(owner, "int S_Cod1LoadedMasterActive(", "void S_Cod1LoadedMix(")])
    parts.append('#include "snd_cod1_reverb.inc"')
    (client / "fixture.inc").write_text("\n".join(parts), encoding="utf-8")


CHECK = r"""
#include <assert.h>
#include "src/client/fixture.inc"

clientActive_t cl;
clientStatic_t cls;
static cvar_t pauseSetting, volume, mute;
cvar_t *cl_paused = &pauseSetting;
static int lockDepth, now, module = 141, al, warnings;
static char *game;
static unsigned sends;
int ALab_Active(void) {return al;}
int ALab_LoadedReady(int rate) {return 0;}
unsigned CL_Cod1AmbientServerId(void) {return module;}
int CL_Cod1AmbientAuthorityReady(void) {return module!=0;}
void Sys_EnterCriticalSection(void *lock) {assert(lock==crit);++lockDepth;}
void Sys_LeaveCriticalSection(void *lock) {assert(lock==crit&&lockDepth>0);--lockDepth;}
int Sys_Milliseconds(void) {return now;}
void QDECL Com_Printf(const char *fmt,...) {++warnings;}
char *Cvar_VariableString(const char *name) {
    return !strcmp(name,"fs_cdpath") && game ? game : ".";
}

static uint64_t cgCod1ScriptQuakeIncarnation=6,cgCod1ScriptQuakeEpoch=91;
static struct {int cod1MapEntities,serverCommandSequence;} cgs={1,1};
static const char *args[4]={"reverb","stoneroom","0.7","3"};
static int argcTest=4,retire;
static int trap_Argc(void){return argcTest;}
static const char* CG_Argv(int i) {
    static char shared[1024];
    assert(i>=0&&i<4);
    if(i==retire)++cgCod1ScriptQuakeIncarnation;
    snprintf(shared,sizeof(shared),"%s",args[i]);
    return shared;
}
#include "src/cgame/cg_cod1_reverb.inc"
void trap_Cod1SetReverb(const cod1ReverbRequest_t *r) {
    assert(!strcmp(r->room,args[1]) && r->epoch==cgCod1ScriptQuakeEpoch);
    assert(r->wet==(float)strtod(args[2],NULL));
    ++sends;
    S_Cod1SetReverb(r);
}

static portable_samplepair_t paint[PAINTBUFFER_SIZE];
static sndBuffer chunks[2];
static void scene(uint64_t epoch) {
    cl.gameState.stringOffsets[CS_COD1_SCRIPT_EFFECTS]=1;
    assert(CQ_EncodeMetadata(cl.gameState.stringData+1,COD1_SCRIPT_QUAKE_METADATA_CAPACITY,epoch));
}
static void init(void) {
    crit=&cl;
    cls.state=CA_ACTIVE;
    dma.speed=22050;dma.channels=2;
    snd.s_soundStarted=1;snd.s_numSfx=2;snd.volCurrent=1;
    s_mute=&mute;s_volume=&volume;volume.value=1;
    now=300;
    scene(91);
    s_knownSfx[1].inMemory=qtrue;
    s_knownSfx[1].soundLength=SND_CHUNK_SIZE+3;
    s_knownSfx[1].soundData=chunks;
    chunks[0].next=chunks+1;
    for(int i=0;i<SND_CHUNK_SIZE+3;i++)
        chunks[i/SND_CHUNK_SIZE].sndChunk[i%SND_CHUNK_SIZE]=(short)(i%11*201-1000);
}
static void command(void) {
    assert(CG_Cod1ReverbDuration(3.f)==3000&&CG_Cod1ReverbDuration(-1.f)==0);
    assert(CG_Cod1ReverbDuration(1e12f)==0);
    argcTest=3;CG_Cod1ReverbCommand();argcTest=4;
    for(retire=1;retire<=3;retire++)CG_Cod1ReverbCommand();
    retire=0;
    args[2]="nan";CG_Cod1ReverbCommand();
    args[2]="0.7";args[3]="2ms";CG_Cod1ReverbCommand();
    args[3]="3";cgs.cod1MapEntities=0;CG_Cod1ReverbCommand();
    cgs.cod1MapEntities=1;
    assert(!sends);
    CG_Cod1ReverbCommand();
    assert(sends==1&&!lockDepth);
    if(!game) {
        assert(!sReverb.core.data&&warnings==1);
        assert(C1SW_Init(&sReverb.core,dma.speed,64));
        sReverb.core.wet=1;
        sReverb.server=module;sReverb.epoch=91;sReverb.now=now;
        for(int i=0;i<26;i++){
            sReverb.rooms[i].damping=.4f;
            sReverb.rooms[i].predelay=.01f;
            sReverb.rooms[i].time=.9f;
            sReverb.rooms[i].wet=.8f;
        }
        C1SW_Room(&sReverb.core,sReverb.rooms,0,now);
        CG_Cod1ReverbCommand();
    }
    assert(sReverb.core.data&&sReverb.core.room==5&&sReverb.level[0]==0&&sReverb.level[1]==.7f);
}
static void transition(void) {
    unsigned cursor=sReverb.core.write;
    S_Cod1ReverbFrame(now+=1500);
    assert(fabsf(sReverb.level[0]-.35f)<1e-6f);
    pauseSetting.integer=1;
    S_Cod1ReverbFrame(now+=6000);
    S_Cod1ReverbMix(paint,0,96);
    assert(fabsf(sReverb.level[0]-.35f)<1e-6f&&cursor==sReverb.core.write);
    pauseSetting.integer=0;
    S_Cod1ReverbFrame(now+=1501);
    assert(sReverb.level[0]==.7f&&!sReverb.level[2]);
    for(int i=0;i<96;i++)assert(!paint[i].left&&!paint[i].right);
    assert(SR_Gain(.8f,NULL,1250,.3f,1)==.3f&&SR_Gain(.8f,NULL,1250,.3f,0)==.8f);
    vec3_t v={2000,0,0};
    assert(!SR_Gain(.8f,v,1250,-1,0));
    assert(!lockDepth);
}
static void sourcePhase(void) {
    int length=s_knownSfx[1].soundLength;
    for(int loop=0;loop<2;loop++)for(int k=1;k<=8;k++) {
        float pitch=k*.25f;
        int offset=(int)((length-7)/pitch);
        memset(sReverb.mono,0,sizeof(sReverb.mono));
        assert(SR_Loaded(s_knownSfx+1,pitch,offset,130,loop,549));
        for(int i=0;i<130;i++){
            int index=(int)((offset+i)*pitch);
            int sample=loop||index<length?((index%length)%11)*201-1000:0;
            assert(sReverb.mono[i]==sample*549);
        }
    }
}
static void sources(void) {
    int i,send=SR_Level(1,.8f);
    assert(send>0);
    s_channels[0].thesfx=s_knownSfx+1;
    s_channels[0].cod1Alias=1;
    s_channels[0].cod1Pitch=1;
    s_channels[0].cod1SlaveCap=-1;
    s_channels[0].entchannel=CHAN_LOCAL;
    sReverbAliasGain[0]=.8f;
    memset(sReverb.mono,0,sizeof(sReverb.mono));
    assert(!SR_Aliases(0,128,1));
    s_channels[0].entchannel=CHAN_WEAPON;
    assert(SR_Aliases(0,128,1));
    for(i=0;i<128;i++)assert(sReverb.mono[i]==chunks[0].sndChunk[i]*send);
    s_channels[0].thesfx=NULL;
    snd.numLoopSounds=1;
    snd.loopSounds[0].sfx=s_knownSfx+1;
    snd.loopSounds[0].vol=204;
    snd.loopSounds[0].range=1250;
    snd.loopSounds[0].cod1SlaveCap=.9f;
    assert(SR_Aliases(0,128,1));
    for(i=0;i<128;i++)assert(sReverb.mono[i]==2*chunks[0].sndChunk[i]*send);
    snd.numLoopSounds=0;
#ifdef SND_COD1_LOADED_OWNER_H
    SLDLane*l=sldLanes;
    l->active=1;l->gain=.8f;l->channel.cod1Pitch=1;
    l->start=0;l->last_clock=128;
    sldScene.incarnation=1;sldScene.epoch=91;sldScene.server=module;
    l->request.key.channel=CHAN_WEAPON;
    l->request.key.handle=1;
    l->request.key.resource=sldResources[1]=99;
    l->sfx=s_knownSfx+1;l->data=chunks;l->length=l->sfx->soundLength;
    l->rate=sldResourceRates[1]=dma.speed;
    assert(SR_Aliases(0,128,1));
    for(i=0;i<128;i++)assert(sReverb.mono[i]==3*chunks[0].sndChunk[i]*send);
    l->finite=1;
    assert(SR_Aliases(0,128,1));
    sldResources[1]++;
    assert(!SR_Aliases(0,128,1));
    sldResources[1]--;l->last_clock--;
    assert(!SR_Aliases(0,128,1));
    l->active=0;
#endif
    memset(sReverb.mono,0,sizeof(sReverb.mono));
    for(i=1;i<=2;i++){
        streamingSounds[i].file=41;
        streamingSounds[i].info.channels=1;
        s_rawend[i]=MAX_RAW_SAMPLES+5;
        for(int j=0;j<20;j++)
            s_rawsamples[i][(MAX_RAW_SAMPLES-15+j)&(MAX_RAW_SAMPLES-1)].left=(j-10)*256;
    }
    scvTracks[1].file=41;scvTracks[1].active=scvTracks[1].primed=1;
    scvTracks[1].outputRate=dma.speed;
    scvTracks[1].request.packet.sound.gain=.8f;
    scvTracks[1].request.packet.sound.epoch=91;
    scvTracks[1].request.incarnation=scvIncarnation=2;scvModule=module;
    sclTracks[2].file=41;sclTracks[2].active=sclTracks[2].begun=1;
    sclTracks[2].outputRate=dma.speed;sclTracks[2].gain=.8f;
    sclTracks[2].request.packet.sound.epoch=91;
    sclTracks[2].request.incarnation=sclIncarnation=4;sclServer=module;
#ifdef SND_COD1_VOICE_POOL_H
    static SCVOutput voice;
    scvUpper = 1;
    voice.stream = streamingSounds[1];voice.end = s_rawend[1];
    memcpy(voice.raw,s_rawsamples[1],sizeof(voice.raw));
    scvTracks[1].mix = &voice;
#endif
    assert(SR_Streams(MAX_RAW_SAMPLES-15,32,1));
    for(i=0;i<20;i++)assert(sReverb.mono[i]==2*(i-10)*send);
    assert(!sReverb.mono[20]);
#ifdef SND_COD1_VOICE_POOL_H
    /* Both pools can carry the same numeric index. Use different signed
     * samples to catch both omission and accidental double inclusion. */
    sclTracks[1]=sclTracks[2];sclTracks[2].active=0;
    for(i=0;i<20;i++)s_rawsamples[1][(MAX_RAW_SAMPLES-15+i)&(MAX_RAW_SAMPLES-1)].left=3*256;
    memset(sReverb.mono,0,sizeof(sReverb.mono));
    assert(SR_Streams(MAX_RAW_SAMPLES-15,32,1));
    for(i=0;i<20;i++)assert(sReverb.mono[i]==(i-7)*send);
    /* The private source can also be PCM with no open handle. */
    scvTracks[1].file=voice.stream.file=0;
    scvTracks[1].source=(unsigned char *)&voice;
    scvTracks[1].sourceBytes=1;
    streamingSounds[1].file++;
    memset(sReverb.mono,0,sizeof(sReverb.mono));
    assert(SR_Streams(MAX_RAW_SAMPLES-15,32,1));
    for(i=0;i<20;i++)assert(sReverb.mono[i]==(i-10)*send);
    scvTracks[1].position=2;
    assert(!SR_Streams(MAX_RAW_SAMPLES-15,32,1));
    streamingSounds[1].file--;scvTracks[1].position=0;
    voice.stream.kill=1;
    memset(sReverb.mono,0,sizeof(sReverb.mono));
    assert(SR_Streams(MAX_RAW_SAMPLES-15,32,1));
    for(i=0;i<20;i++)assert(sReverb.mono[i]==3*send);
    sclTracks[1].active=0;voice.stream.kill=0;voice.stream.file++;
    puts("PASS independent wet sends with matching legacy and voice indices");
#else
    streamingSounds[1].file++;
#endif
    sclTracks[2].request.incarnation++;
    assert(!SR_Streams(MAX_RAW_SAMPLES-15,32,1));
    scvTracks[1].active=sclTracks[2].active=0;
}
static void output(void) {
    int clock=0,nonzero=0,tail=0;
    s_channels[0].thesfx=s_knownSfx+1;
    for(int block=0;block<40;block++){
        memset(paint,0,sizeof(paint));
        if(block==6)s_channels[0].thesfx=NULL;
        S_Cod1ReverbMix(paint,clock,257);
        for(int j=0;j<257;j++)if(paint[j].left||paint[j].right){
            nonzero++;
            if(block>=6)tail++;
        }
        clock+=257;
    }
    assert(nonzero&&tail);
    unsigned offset=sReverb.core.cursor[0];
    args[1]="CAVE";args[2]="0.4";args[3]="-1";CG_Cod1ReverbCommand();
    assert(sReverb.core.room==8&&sReverb.core.cursor[0]==offset);
    S_Cod1ReverbFrame(++now);
    assert(sReverb.level[0]==.4f);
    mute.value=1;
    memset(paint,0,sizeof(paint));
    S_Cod1ReverbMix(paint,clock,PAINTBUFFER_SIZE);
    for(int i=0;i<PAINTBUFFER_SIZE;i++)assert(!paint[i].left&&!paint[i].right);
    mute.value=0;
    scene(92);
    CG_Cod1ReverbCommand();
    assert(sReverb.epoch==91);
    paint[0].left=501;
    S_Cod1ReverbMix(paint,clock,257);
    assert(!sReverb.core.data&&paint[0].left==501);
    S_Cod1ReverbReset();
    assert(!lockDepth);
    printf("PASS reverb send, %d affected frames, %d tail, reset and dry preservation\n",nonzero,tail);
}
int main(int argc,char **argv){
    if(argc==2)game=argv[1];
    init();command();transition();sourcePhase();sources();output();
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--game", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    for campaign in (False, True):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            stage(folder, campaign)
            fixture(folder, campaign)
            (folder / "test.c").write_text(CHECK, encoding="utf-8")
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/D_WINDOWS", "/DWIN32",
                            "/Isrc/client", "/Isrc/game", "/Isrc/qcommon", "test.c",
                            "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                           cwd=folder, check=True)
            subprocess.run([folder / "test.exe"], cwd=folder, check=True)
            if args.game:
                subprocess.run([folder / "test.exe", args.game.resolve()], cwd=folder, check=True)


if __name__ == "__main__":
    main()
