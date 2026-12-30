"""Verify terminal Sound on script-world FX using the real CGAME admission path.

The fixture VFS supplies only ordinary loaded SFX metadata. No WAV data is
read or played. --main or --manifest supplies the user's original .efx and
effect aliases. All rendering and mixer checks end at their trap boundaries.
"""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

import run_render_material_efx_impact as impact
from run_render_material_common import archive_paths
from run_render_material_efx_sampling import stage

ROOTS = (
    "atmosphere/cloudflash1", "atmosphere/longrangeflash_altocloud",
    "atmosphere/lowlevelburst", "atmosphere/overhill_flash",
    "explosions/pathfinder_explosion", "impacts/glass_shatter2",
)
PARTICLE = b"Particle\n{\nlife 500\nshaders [ gfx/test/glow ]\n}\n"
CUE = b"Sound\n{\nsounds [ fxprobe ]\n}\n"
MODEL = (b"Emitter\n{\nflags useModel usePhysics\ncount 2\nlife 330\n"
         b"velocity 12 0 20\nbounce 0.6\nmodels [ xmodel/fixture_a xmodel/fixture_b ]\n}\n")
FREE = (b"Emitter\n{\nflags useModel impactKills\nlife 440\n"
        b"angleDelta 4 9 2\nvelocity 0 0 21\nmodels [ xmodel/fixture_b ]\n}\n")
HEADER = (b"name,sequence,file,vol_min,vol_max,pitch_min,pitch_max,dist_min,dist_max,"
          b"channel,type,probability,loop,masterslave,loadspec,subtitle\n")
ROW = b"fxprobe,1,fx/fixture.wav,1,1,1,1,100,900,auto,loaded,1,nonlooping,,,\n"


def inputs(paths):
    rows = {
        "fx/test/world.efx": PARTICLE + CUE,
        "fx/test/wrap.efx": (b"Particle\n{\nflags deathFx\nlife 199\nshaders [ gfx/test/parent ]\n"
                             b"deathfx [ test/world ]\n}\n"),
        "soundaliases/fixture.csv": HEADER + ROW,
        "sound/fx/fixture.wav": b"x",
    }
    negative = (
        CUE, CUE + PARTICLE, PARTICLE + CUE + CUE, PARTICLE + CUE + PARTICLE,
        PARTICLE + CUE.replace(b"fxprobe", b""),
        PARTICLE + CUE.replace(b"fxprobe", b"fxprobe fxprobe"),
        PARTICLE + CUE.replace(b"fxprobe", b"../fxprobe"),
        PARTICLE + CUE.replace(b"fxprobe", b"no_such_alias"),
        PARTICLE + CUE.replace(b"sounds", b"delay 20\nsounds"),
        PARTICLE + CUE.replace(b"sounds", b"count 1\nsounds"),
        PARTICLE + CUE.replace(b"sounds", b"life 1000\nsounds"),
        PARTICLE + CUE.replace(b"sounds", b"sounds [ fxprobe ]\nsounds"),
        rows["fx/test/wrap.efx"] + CUE,
        MODEL + PARTICLE + CUE, PARTICLE + MODEL + CUE,
        FREE + CUE + MODEL, MODEL + CUE + CUE,
        MODEL + CUE.replace(b"sounds", b"delay 1\nsounds"),
        MODEL.replace(b"life", b"delay 80\nlife") + CUE,
        FREE.replace(b"life", b"wind 25\nlife") + CUE,
        MODEL.replace(b"usePhysics", b"expensivePhysics usePhysics") + CUE,
        MODEL.replace(b"useModel", b"useModel impactFx").replace(
            b"models [", b"impactFx [ test/world ]\nmodels [") + CUE,
        MODEL.replace(b"models [", b"spawnflags orgOnSphere\nmodels [") + CUE,
        rows["fx/test/wrap.efx"].replace(b"test/world", b"test/burst"),
    )
    for i, data in enumerate(negative):
        rows[f"fx/test/reject{i}.efx"] = data
    for i, (old, new) in enumerate((
        (b"loaded", b"streamed"), (b"nonlooping", b"looping"),
        (b",auto,", b",weapon,"), (b"fixture.wav", b"missing.wav"),
        (b"1,1,100,900", b"0.1,1,100,900"),
        (b",900,", b",50,"), (b",1,nonlooping", b",0,nonlooping"),
        (b",loaded,", b",invalid,"), (b",,,", b",,othermap,"),
        (b",,,", b",master,,"), (b",,,", b",,,SUBTITLE_TEST"),
        (b"fx/fixture.wav", b"../fixture.wav"),
    )):
        name = f"reject{i}".encode()
        rows["soundaliases/fixture.csv"] += ROW.replace(b"fxprobe", name).replace(old, new)
        rows[f"fx/test/rejectrow{i}.efx"] = PARTICLE + CUE.replace(b"fxprobe", name)
    limits = len(rows)
    rows["fx/test/burst.efx"] = MODEL + FREE + CUE
    if paths:
        wanted = {"fx/" + stem + ".efx" for stem in ROOTS}
        for path in paths:
            with zipfile.ZipFile(path) as pak:
                for member in pak.infolist():
                    key = member.filename.replace("\\", "/").lower()
                    if key in wanted or key in ("soundaliases/iw_sound.csv", "soundaliases/iw_sound2.csv"):
                        rows[key] = pak.read(member)
                    elif key.startswith(("sound/explosions/", "sound/glass/")) and key.endswith(".wav") and member.file_size:
                        # Presence only, never read audio or pass it to the executable.
                        rows[key] = b"x"
        if wanted - rows.keys():
            raise ValueError(f"Missing local FX {sorted(wanted - rows.keys())}")
    data = struct.pack("<II", len(rows), limits)
    for name, raw in rows.items():
        key = name.encode("ascii")
        data += struct.pack("<II", len(key), len(raw)) + key + raw
    return data


MAIN = r"""
static vec3_t origin={30,50,100},dir={0,0,1};
static int listed,registered,sounded,negative,roots,legacy,frames,mode;
static int modelCalls,failModel,clearModel,solidCount=-1,burstSamples;
int CG_Cod1RenderTestSolidCount(void){return solidCount;}
qhandle_t trap_R_RegisterModel(const char *s){
    static const char *names[]={"xmodel/fixture_a","xmodel/fixture_b","xmodel/gib_glass1","xmodel/gib_glass2"};
    for(int i=0;i<4;i++)if(!Q_stricmp(s,names[i])){
        if(mode!=(i<2?4:3))abort();
        ++modelCalls;
        if(failModel && !--failModel)return 0;
        if(clearModel && !--clearModel)CG_Cod1EfxScriptClear();
        return 101+i;
    }
    abort();return 0;
}
static int regAction,mixAction,mixId,mixCheck,listedAction,heard[512];
static int deviceState,checkedDevice,forceSecond,mutedFrames;
void trap_Cvar_VariableStringBuffer(const char *name,char *b,int n){
    const char *state="1";
    if(!strcmp(name,"s_cod1DeviceActive")){
        ++checkedDevice;
        if(deviceState==1 || deviceState==5)state="0";
        if(deviceState==2)state="";
        if(deviceState==3)state="00";
        if(deviceState==4)state="2";
        if(deviceState==5)CG_Cod1EfxScriptClear();
    }
    if(n<=(int)strlen(state))abort();
    strcpy(b,state);
}
static unsigned savedRandom[STEPS];
static unsigned referenceHash,soundHash;
static int lookup(const char*path){
    unsigned i;
    for(i=0;i<count;i++)if(!Q_stricmp(files[i].path,path))return i+1;
    return 0;
}
int trap_Cod1FS_GetFileList(const char*p,const char*e,char*b,int n) {
    unsigned i;
    int rows=0;
    if(strcmp(p,"soundaliases")||strcmp(e,".csv")||n<=0)abort();
    ++listed;
    for(i=0;i<count;i++)if(!strncmp(files[i].path,"soundaliases/",13)){
        int length=(int)strlen(files[i].path+13)+1;
        if(length>=n)abort();
        memcpy(b,files[i].path+13,length);n-=length;b+=length;++rows;
    }
    if(listedAction){int f=listedAction;listedAction=0;
        if(f==1)CG_Cod1EfxScriptClear();
        else if(f==2)CG_Cod1EfxShutdown();
        else if(f==3)strcpy(cgs.mapname,"maps/burnville.bsp");
        else if(f==4)return -1;
    }
    return rows;
}
sfxHandle_t trap_S_RegisterSound(const char*s){
    int id=lookup(s);
    if(!id||files[id-1].n!=1||strncmp(s,"sound/",6))abort();
    if((mode==0 || mode==4) && Q_stricmp(s,"sound/fx/fixture.wav"))abort();
    if(mode==3 && Q_stricmpn(s,"sound/glass/",12))abort();
    if(mode==1 && Q_stricmpn(s,"sound/explosions/explo_distant",30))abort();
    if(mode==2 && Q_stricmpn(s,"sound/explosions/explo_rock",27))abort();
    ++registered;
    if(forceSecond && !--forceSecond)return 0;
    if(regAction){int f=regAction;regAction=0;
        if(f==1)CG_Cod1EfxScriptClear();
        else if(f==2)CG_Cod1EfxShutdown();
        else if(f==3)strcpy(cgs.mapname,"maps/burnville.bsp");
        else if(f==4)return 0;
    }
    return id;
}
void trap_Cod1StartAliasSound(vec3_t o,int n,int c,sfxHandle_t s,float g,float p,float a,float b){
    int f=mixAction,i;const unsigned char*bytes;
    if(!VectorCompare(o,origin)||n!=ENTITYNUM_WORLD||s<=0||s>(int)count)abort();
    if((!mode || mode==4) && (c!=CHAN_AUTO||g!=.8f||p!=1||a!=100||b!=900))abort();
    if(mode==3 && (c!=CHAN_AUTO||g<.79999f||g>.96001f||p<.9f||p>1.05f||a!=120||b!=600))abort();
    if(mode==1 && (c!=CHAN_AUTO||g<.63999f||g>.85601f||p<.9f||p>1.1f||a!=500000||b!=500000))abort();
    if(mode==2 && (c!=CHAN_VOICE||g!=1.2f||p<.8f||p>1.1f||a!=750||b!=6000))abort();
    ++sounded;heard[s-1]=1;
    soundHash=(soundHash^(unsigned)s)*16777619u;
    bytes=(const unsigned char*)&g;
    for(i=0;i<4;i++)soundHash=(soundHash^bytes[i])*16777619u;
    bytes=(const unsigned char*)&p;
    for(i=0;i<4;i++)soundHash=(soundHash^bytes[i])*16777619u;
    mixAction=0;
    if(f==1){
        mixCheck=CG_Cod1EfxScriptPlay(mixId,origin,0,dir,allow,NULL);
        CG_Cod1EfxScriptClear();
    }
    if(f==2)CG_Cod1EfxShutdown();
}
static void reset(const char *map){
    CG_Cod1EfxShutdown();CG_Cod1EfxClear();
    cg.time=0;strcpy(cgs.mapname,map);
    soundHash=2166136261u;
    memset(heard,0,sizeof(heard));
}
static int framesFor(int id,int kind,unsigned seed){
    int before=sounded,i,commands=0,firstTrace=traces;
    vec3_t axis[3];
    cg.time=0;CG_Cod1EfxClear();ceState.random=seed;
    ceCheckClock();AxisClear(axis);
    if(!kind)ceSpawn(id,origin,axis,0,0);
    if(kind==1){CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));}
    if(kind==2){CHECK(CG_Cod1EfxScriptPlayBasis(id,origin,axis,allow,NULL));}
    for(i=0;i<STEPS;i++){
        polygons=marks=refs=lights=0;sampleHash=2166136261u;
        step=i;stageMode=kind?6:2;offset=0;
        cg.time=i*50;CG_Cod1EfxAdd();
        if(mode>=3 && !i)CHECK(refs==(mode==3?18:3));
        if(mode>=3 && i==1)CHECK(traces==firstTrace+(mode==3?6:2));
        if(!kind){sizes[i]=offset;savedRandom[i]=ceState.random;}
        if(kind){CHECK(sizes[i]==offset&&ceState.random==savedRandom[i]);++frames;}
        stageMode=0;
        commands+=polygons+refs+lights;
    }
    CHECK(commands>0 && sounded==before+(kind!=0 && !deviceState));
    if(kind && deviceState)mutedFrames+=STEPS;
    return 0;
}
/* Compare an actual silent range replay with the prior live model pass
 * at the same seed. Reject an unpinned scene and a nested cue. */
static int burstSample(int id){
    static snapshot_t snap;
    unsigned char height[CE_CACHE]={0};
    unsigned sounds=ceScriptSoundRandom,rng=ceState.random;
    int physical=0,before=sounded,firstTrace=traces;
    ceCached *c=ceState.cache+id-1;
    qhandle_t saved=c->models[0][0];
    CHECK(!ceRangeGraph(id,1,height,&physical));
    CHECK(!cg.snap && CG_Cod1EfxRangeSample(id,origin,0,dir,allow,NULL,50)==-1);
    cg.snap=&snap;solidCount=1;
    CHECK(CG_Cod1EfxRangeSample(id,origin,0,dir,allow,NULL,50)==-1);
    solidCount=0;c->models[0][0]=0;
    CHECK(saved && CG_Cod1EfxRangeSample(id,origin,0,dir,allow,NULL,50)==-1);
    c->models[0][0]=saved;
    for(int i=0;i<2;++i){
        cg.time=i*50;stageMode=6;step=i;offset=refs=0;
        CHECK(CG_Cod1EfxRangeSample(id,origin,0,dir,allow,NULL,cg.time)==(mode==3?18:3));
        CHECK(offset==sizes[i] && refs==(mode==3?18:3));
        CHECK(before==sounded && rng==ceState.random && sounds==ceScriptSoundRandom);
        stageMode=0;++burstSamples;
    }
    CHECK(traces==firstTrace+(mode==3?6:2));
    cg.snap=NULL;solidCount=-1;negative+=4;
    return 0;
}
static int root(int index){
    int id,i,n,loops,r,before=sounded,variants;
    const char *path=files[index].path;
    mode=index==0?0:strstr(path,"explosions/")?2:
         strstr(path,"impacts/")?3:strstr(path,"test/burst")?4:1;
    variants=mode==1?5:mode==2?2:mode==3?6:1;
    unsigned lastSeed=mode>=3?0xa61579b3U:372u;
    if(mode>=3){
        reset("maps/redsquare.bsp");failModel=2;r=registered;
        CHECK(!CG_Cod1EfxScriptRegister(path,allow,NULL) && !failModel && registered==r && sounded==before);
        int failed=modelCalls;
        CHECK(!CG_Cod1EfxScriptRegister(path,allow,NULL) && modelCalls==failed);
        reset("maps/redsquare.bsp");clearModel=2;
        CHECK(!CG_Cod1EfxScriptRegister(path,allow,NULL) && !clearModel && registered==r && sounded==before);
        CHECK(CG_Cod1EfxScriptRegister(path,allow,NULL) && registered==r+variants && sounded==before);
        negative+=3;
    }
    ++roots;
    for(loops=0;loops<2;loops++){
        ceCached *ref,*src;
        reset(mode>=3?"maps/redsquare.bsp":"maps/pathfinder.bsp");r=registered;
        int previousModels=modelCalls;
        id=CG_Cod1EfxScriptRegister(path,allow,NULL);
        if(!id){printf("refused %s %s\n",path,lastLog);++legacy;return 0;}
        CHECK(CG_Cod1EfxScriptRegister(path,allow,NULL)==id&&registered==r+variants);
        CHECK(ceState.cacheCount<CE_CACHE);
        if(mode>=3)CHECK(modelCalls-previousModels==(mode==3?12:3));
        /* Independent control: feed only the parsed visual nodes through
         * mode 4, using its live particle, light and model evaluator. */
        src=ceState.cache+id-1;
        ref=ceState.cache+ceState.cacheCount++;
        memset(ref,0,sizeof(*ref));ref->mode=4;ref->state=2;
        ref->def=malloc(sizeof(*ref->def));CHECK(ref->def);
        *ref->def=*src->def;memcpy(ref->shaders,src->shaders,sizeof(ref->shaders));
        memcpy(ref->models,src->models,sizeof(ref->models));
        CHECK(ref->def->count>=2&&ref->def->prim[ref->def->count-1].type==CE_SOUND);
        --ref->def->count;
        CHECK(!framesFor(ceState.cacheCount,0,loops?lastSeed:371u));
        CHECK(!framesFor(id,1,loops?lastSeed:371u));
        CHECK(!framesFor(id,2,loops?lastSeed:371u));
        for(i=0;i<64;i++){
            CG_Cod1EfxClear();
            CHECK(CG_Cod1EfxScriptPlay(id,origin,1,dir,allow,NULL));
        }
        n=0;for(i=0;i<(int)count;i++)n+=heard[i];
        CHECK(n==variants);
        if(loops){CHECK(soundHash==referenceHash);}else referenceHash=soundHash;
    }
    CHECK(sounded==before+132);
    strcpy(cgs.mapname,"maps/render_test.bsp");
    CHECK(!CG_Cod1EfxScriptRegister(path,allow,NULL));
    CHECK(!CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    reset("maps/render_test.bsp");
    id=CG_Cod1EfxScriptRegister(path,allow,NULL);
    if(mode==1){CHECK(!id);}
    else {
        unsigned rng=ceState.random;
        CHECK(id);
        if(mode>=3){CHECK(!burstSample(id));}
        else {CHECK(CG_Cod1EfxRangeSample(id,origin,0,dir,allow,NULL,0)>=0);}
        CHECK(ceState.random==rng);
    }
    reset("maps/burnville.bsp");
    id=CG_Cod1EfxScriptRegister(path,allow,NULL);
    CHECK(!!id==(mode!=2));
    CHECK(sounded==before+132);
    /* Replay both play paths with a valid alias and no mixer. The last
     * independent control above recorded the visual stream at lastSeed. */
    reset("maps/pathfinder.bsp");deviceState=1;regAction=4;
    r=registered;n=checkedDevice;
    id=CG_Cod1EfxScriptRegister(path,allow,NULL);
    CHECK(id && registered==r+1 && checkedDevice==n+1 && !regAction);
    CHECK(CG_Cod1EfxScriptRegister(path,allow,NULL)==id && registered==r+1);
    CHECK(!framesFor(id,1,lastSeed) && !framesFor(id,2,lastSeed));
    CHECK(sounded==before+132);
    if(variants>1){
        reset("maps/pathfinder.bsp");forceSecond=2;r=registered;
        CHECK(!CG_Cod1EfxScriptRegister(path,allow,NULL) && !forceSecond && registered==r+2);
        ++negative;
        if(mode!=3){ /* The glass alias has no map restriction. */
            reset(mode==1?"maps/render_test.bsp":"maps/burnville.bsp");
            r=registered;
            CHECK(!CG_Cod1EfxScriptRegister(path,allow,NULL) && registered==r);
            ++negative;
        }
    }
    deviceState=0;
    return 0;
}
static int boundaries(void) {
    int i,id,before=sounded,reg;
    const char *path=files[0].path;
    mode=0;
    reset("maps/pathfinder.bsp");reg=registered;
    CHECK(!CG_Cod1EfxScriptRegister(files[1].path,allow,NULL)&&reg==registered);
    CHECK(CG_Cod1EfxScriptRegister(path,allow,NULL));
    reset("maps/pathfinder.bsp");
    CHECK(CG_Cod1EfxScriptRegister(path,allow,NULL));
    CHECK(!CG_Cod1EfxScriptRegister(files[1].path,allow,NULL));negative+=2;
    for(i=1;i<=8;i++){
        reset("maps/pathfinder.bsp");
        if(i<=4)listedAction=i;else regAction=i-4;
        CHECK(!CG_Cod1EfxScriptRegister(path,allow,NULL));
        CHECK(!regAction&&!listedAction&&!opened);
        strcpy(cgs.mapname,"maps/pathfinder.bsp");
        id=CG_Cod1EfxScriptRegister(path,allow,NULL);
        CHECK(!!id==(i!=4&&i!=8));++negative;
    }
    reset("maps/pathfinder.bsp");
    for(i=2;i<=5;i++){
        reset("maps/pathfinder.bsp");deviceState=i;regAction=4;
        reg=checkedDevice;
        CHECK(!CG_Cod1EfxScriptRegister(path,allow,NULL));
        CHECK(!regAction && checkedDevice==reg+1 && !opened);
        ++negative;
    }
    deviceState=0;reset("maps/pathfinder.bsp");
    id=CG_Cod1EfxScriptRegister(path,allow,NULL);CHECK(id);
    admitted=0;
    CHECK(!CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    admitted=1;enabled=0;
    CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    enabled=1;negative+=2;
    CHECK(sounded==before);
    mixAction=1;mixId=id;mixCheck=-1;
    CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    CHECK(sounded==before+1 && !mixCheck && !mixAction);++negative;
    mixAction=2;
    CHECK(CG_Cod1EfxScriptPlay(id,origin,0,dir,allow,NULL));
    CHECK(sounded==before+2 && !ceState.cacheCount);
    CHECK(CG_Cod1EfxScriptRegister(path,allow,NULL));
    return 0;
}
int main(void){
    unsigned i,limit;
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(fread(&count,4,1,stdin)==1&&count>0&&count<=512);
    CHECK(fread(&limit,4,1,stdin)==1&&limit>=4&&limit<=count);
    for(i=0;i<count;i++){
        unsigned len;
        CHECK(fread(&len,4,1,stdin)==1 && len>0 && len<CEFX_PATH);
        CHECK(fread(&files[i].n,4,1,stdin)==1 && files[i].n>0 && files[i].n<=(4u<<20));
        CHECK(fread(files[i].path,len,1,stdin)==1);
        files[i].raw=malloc(files[i].n);
        CHECK(files[i].raw && fread(files[i].raw,files[i].n,1,stdin)==1);
    }
    cgs.localServer=1;cgs.gametype=GT_SINGLE_PLAYER;cgs.cod1MapEntities=1;
    strcpy(cgs.mapname,"maps/pathfinder.bsp");AxisClear(cg.refdef.viewaxis);
    for(i=4;i<limit;i++){
        if(CG_Cod1EfxScriptRegister(files[i].path,allow,NULL)){
            printf("unexpectedly admitted %s\n",files[i].path);return 1;
        }
        ++negative;
    }
    CHECK(registered==0&&sounded==0);
    for(i=0;i<count;i++)if(i==0||(i>=limit&&!strncmp(files[i].path,"fx/",3))){
        if(root(i)){printf("at %s: %s\n",files[i].path,lastLog);return 1;}
    }
    if(!legacy){CHECK(!boundaries());}
    CG_Cod1EfxShutdown();
    CHECK(!opened&&closes>=reads);
    for(i=0;i<count;i++)free(files[i].raw);
    printf("burstSamples=%d modelCalls=%d ",burstSamples,modelCalls);
    printf("mutedFrames=%d deviceChecks=%d ",mutedFrames,checkedDevice);
    printf("roots=%d rejected=%d negatives=%d files=%u frames=%d bytes=%d lists=%d registrations=%d sounds=%d\n",
           roots,legacy,negative,count,frames,compared,listed,registered,sounded);
    return 0;
}
"""


def source():
    head = impact.source().split(impact.MAIN)[0]
    head = "\n".join(line for line in head.splitlines() if not line.startswith((
        "qhandle_t trap_R_RegisterModel(", "int CG_Cod1RenderTestSolidCount(",
        "int trap_Cod1FS_GetFileList(", "sfxHandle_t trap_S_RegisterSound(",
        "void trap_Cod1StartAliasSound(", "void trap_Cvar_VariableStringBuffer("))) + "\n"
    head = head.replace("static File files[16];", "static File files[512];")
    head = head.replace("[STEPS][8192]", "[STEPS][131072]").replace("offset>8192-bytes", "offset>131072-bytes")
    head = head.replace("lights++;capture(", "lights++;capture(&r,4);capture(&g,4);capture(&b,4);capture(")
    head = head.replace("if(!opened || file!=opened || files[file-1].n",
                        "if(!opened || file!=opened || files[file-1].n==1 || files[file-1].n")
    head = head.replace("refs++;capture(", "refs++;capture(&re->hModel,sizeof(re->hModel));capture(")
    head = head.replace("t->fraction=0.25f;", "t->entityNum=ENTITYNUM_WORLD;t->fraction=0.25f;")
    return head + MAIN


def probe(payload, asan, overrides=None, compile_units=False):
    with tempfile.TemporaryDirectory(prefix="render_fx_sound_") as tmp:
        work = stage(Path(tmp))
        for filename, text in (overrides or {}).items():
            (work / Path(filename).name).write_text(text, encoding="utf-8")
        (work / "probe.c").write_text(source(), encoding="utf-8")
        cmd = ["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DNDEBUG", "/DWIN32", "/D_WINDOWS",
               "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/I.", "/I../game",
               "/I../renderer", "/I../qcommon"]
        cmd += ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        if compile_units:
            subprocess.run(cmd + ["/c", "cg_effects.c", "cg_ents.c"], cwd=work, check=True)
        subprocess.run(cmd + ["probe.c", "../game/q_math.c", "../game/q_shared.c",
                              "/link", "/OPT:REF", "/incremental:no"], cwd=work, check=True)
        return subprocess.run([work / "probe.exe"], cwd=work, input=payload, stdout=subprocess.PIPE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group()
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--compile-units", action="store_true")
    args = parser.parse_args()
    result = probe(inputs(archive_paths(args)), args.asan, compile_units=args.compile_units)
    print(result.stdout.decode("ascii", "replace"), end="")
    if result.returncode or b"rejected=0 " not in result.stdout:
        raise SystemExit(result.returncode or 1)
