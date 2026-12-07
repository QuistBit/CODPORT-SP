/* Entire actual OpenAL/EAL adapter, including both independent namespaces.
 * PCM is authored; the local loopback DLL actually uploads, plays and renders.
 * No GAME/CG owner or per-frame liveness is inferred from this physical test. */
#define main RetainedLoadedMain
#include "cod1_al_loaded_test.cpp"
#undef main
#include "native_position_fixture.inc"

static int nativeGroups,nativeQueryAction;
static decltype(qalGenSources) nativeRealGen;
static void AL_APIENTRY nativeRetireGen(ALsizei count,ALuint *sources) noexcept {nativeRealGen(count,sources);ALab_Shutdown();}
static decltype(qalGetSourcei) nativeRealQuery;
static bool nativeShot(int slot,unsigned long long cookie,int frames=4096,float pitch=1,double offset=0) {
    return PhysicalPrepareOneShot(slot,cookie,cookie+100,pcm,frames,22050,position,slot>=45,0,.4f,pitch,offset)!=0;
}
static void AL_APIENTRY nativeQuery(ALuint source,ALenum param,ALint *value) noexcept {
    nativeRealQuery(source,param,value);
    int action=nativeQueryAction;nativeQueryAction=0;
    if(action==1)ALab_NativeClear();
    else if(action==2)ALab_Shutdown();
    else if(action==3){
        assert(ALab_NativeRelease(0,100));
        assert(nativeShot(0,100)&&ALab_NativeCommit(0,100));
    }
}
static EaxFn nativeRealEax;
static int nativeAcousticAction;
static ALenum AL_APIENTRY nativeEax(const GUID*guid,ALuint property,ALuint source,ALvoid*value,ALuint bytes) {
    int action=nativeAcousticAction;nativeAcousticAction=0;
    if(action==1)ALab_NativeClear();
    else if(action==2)ALab_Shutdown();
    else return nativeRealEax(guid,property,source,value,bytes);
    return AL_NO_ERROR;
}
int main() {
    assert(!RetainedLoadedMain()); // changed Clear/Shutdown crosses both owners
    assert(ALab_Init(22050,0,nullptr)&&ALab_NativeReady(22050)&&!ALab_NativeReady(44100));
    assert(!nativePending.cookie&&nativeVoices.size()==77);++nativeGroups;
    for(int i=32;i<45;i++)assert(!nativeShot(i,1)&&ALab_NativeStatus(i,1,101)==ALAB_NATIVE_ERROR);
    assert(!nativeShot(-1,1)&&!nativeShot(77,1));
    assert(!PhysicalPrepareOneShot(0,1,101,pcm,64,22050,position,1,0,.4f,1,0));
    assert(!PhysicalPrepareOneShot(45,1,101,pcm,64,22050,position,0,0,.4f,1,0));++nativeGroups;
    // Same physical numbers and cookies coexist in all three owners.
    assert(ALab_LoadedPrepare(0,100,200,pcm,4096,22050,position,1,0,0,1,0)&&ALab_LoadedCommit(0,100));
    ALab_Voice(0,pcm,100,pcm,4096,22050,1,position,1,0,0,1,0);
    auto legacy=voices[0].source,loaded=loadedVoices[0].voice.source;
    assert(nativeShot(0,100));auto pending=nativePending.voice.source;
    assert(pending&&pending!=legacy&&pending!=loaded&&legacy!=loaded);
    ALint state=0,loop=1;qalGetSourcei(pending,AL_SOURCE_STATE,&state);qalGetSourcei(pending,AL_LOOPING,&loop);
    assert(state==AL_INITIAL&&!loop&&ALab_NativeStatus(0,100,200)==ALAB_NATIVE_ABSENT);
    // The real 16-bit loopback dithers digital silence by one output LSB.
    int block[512]{};ALab_Render(block,32);for(int i=0;i<64;i++)assert(std::abs(block[i])<=256);++nativeGroups;
    assert(!ALab_NativeCommit(0,999)&&nativePending.cookie==100);
    assert(ALab_NativeCommit(0,100)&&ALab_NativePlaying(0,100,200));
    ALab_Render(block,64);bool audible=false;for(int i=0;i<128;i++)audible|=std::abs(block[i])>512;assert(audible);++nativeGroups;
    auto source=nativeVoices[0].voice.source,buffer=nativeVoices[0].voice.buffer;
    auto getDouble=reinterpret_cast<LPALGETSOURCEDSOFT>(qalGetProcAddress("alGetSourcedSOFT"));
    auto isSource=reinterpret_cast<decltype(&alIsSource)>(GetProcAddress(dll,"alIsSource"));assert(getDouble&&isSource);
    double before=0,after=0;getDouble(source,AL_SAMPLE_OFFSET,&before);
    assert(PhysicalUpdate(0,100,200,position,0,0,.2f,2));getDouble(source,AL_SAMPLE_OFFSET,&after);
    assert(before==after&&nativeVoices[0].voice.buffer==buffer);
    assert(!PhysicalUpdate(0,100,200,position,1,0,.2f,2));
    ALab_Render(block,32);getDouble(source,AL_SAMPLE_OFFSET,&after);assert(std::abs(after-before-64)<.001);++nativeGroups;
    assert(nativeShot(0,101));pending=nativePending.voice.source;ALab_NativeAbort(999);assert(nativePending.cookie==101);
    ALab_NativeAbort(101);assert(!isSource(pending)&&ALab_NativePlaying(0,100,200)&&ALab_LoadedPlaying(0,100,200)&&voices[0].source==legacy);++nativeGroups;
    assert(nativeShot(0,101));auto play=qalSourcePlay;qalSourcePlay=noPlay;
    assert(!ALab_NativeCommit(0,101));qalSourcePlay=play;ALab_NativeAbort(101);
    assert(nativeVoices[0].voice.source==source&&ALab_NativePlaying(0,100,200));++nativeGroups;
    assert(!ALab_NativeRelease(0,999)&&ALab_NativeStatus(0,100,999)==ALAB_NATIVE_ABSENT);
    ALab_NativeClear();assert(!isSource(source)&&!nativePending.cookie);
    assert(ALab_LoadedPlaying(0,100,200)&&voices[0].source==legacy&&loadedVoices[0].voice.source==loaded);++nativeGroups;
    // Boundary slots all allocate; stream hole remains physically empty.
    for(int slot: {0,31,45,76})assert(nativeShot(slot,500+slot)&&ALab_NativeCommit(slot,500+slot));
    for(int i=32;i<45;i++)assert(!nativeVoices[i].cookie&&!nativeVoices[i].voice.source);
    ALab_NativeClear();++nativeGroups;
    // Actual finite EOF at fractional start and varied rates; status retains
    // exact source/buffer, never restarts, emits notifications or fabricates time.
    for(float pitch: {.5f,1.f,2.f,8.f}) {
        assert(nativeShot(45,100,64,pitch,.5)&&ALab_NativeCommit(45,100));
        source=nativeVoices[45].voice.source;buffer=nativeVoices[45].voice.buffer;auto serial=nativeVoices[45].serial;
        ALab_Render(block,256);assert(ALab_NativeStatus(45,100,200)==ALAB_NATIVE_COMPLETE);
        assert(ALab_NativeStatus(45,100,200)==ALAB_NATIVE_COMPLETE&&!ALab_NativePlaying(45,100,200));
        assert(!PhysicalUpdate(45,100,200,position,1,0,.4f,pitch));
        assert(nativeVoices[45].voice.source==source&&nativeVoices[45].voice.buffer==buffer&&nativeVoices[45].serial==serial);
        assert(ALab_NativeRelease(45,100)&&!isSource(source));
    }++nativeGroups;
    assert(!nativeShot(0,100,64,1,64)&&!nativePending.cookie);
    assert(!nativeShot(0,100,64,0)&&!nativePending.cookie);++nativeGroups;
    assert(nativeShot(0,100)&&ALab_NativeCommit(0,100));
    auto buffers=qalGenBuffers;realGenSources=qalGenSources;qalGenSources=captureSources;qalGenBuffers=noBuffers;
    assert(!nativeShot(0,101)&&generated&&!isSource(generated)&&ALab_NativePlaying(0,100,200));
    qalGenBuffers=buffers;qalGenSources=realGenSources;++nativeGroups;
    auto serial=nativeSerial;nativeSerial=ULLONG_MAX;
    assert(!nativeShot(1,101)&&ALab_NativePlaying(0,100,200)&&ALab_LoadedPlaying(0,100,200));nativeSerial=serial;++nativeGroups;
    // Query-side ABA cannot bless an old cookie/resource even if reused exactly.
    nativeRealQuery=qalGetSourcei;qalGetSourcei=nativeQuery;nativeQueryAction=3;
    assert(ALab_NativeStatus(0,100,200)==ALAB_NATIVE_ERROR);qalGetSourcei=nativeRealQuery;
    assert(ALab_NativePlaying(0,100,200));++nativeGroups;
    qalGetSourcei=nativeQuery;nativeQueryAction=1;
    assert(ALab_NativeStatus(0,100,200)==ALAB_NATIVE_ERROR);qalGetSourcei=nativeRealQuery;
    assert(ALab_NativeStatus(0,100,200)==ALAB_NATIVE_ABSENT&&ALab_LoadedPlaying(0,100,200));++nativeGroups;
    assert(nativeShot(0,100)&&ALab_NativeCommit(0,100));
    qalGetSourcei=nativeQuery;nativeQueryAction=3;assert(!PhysicalUpdate(0,100,200,position,0,0,.4f,1));qalGetSourcei=nativeRealQuery;
    assert(ALab_NativePlaying(0,100,200));++nativeGroups;
    nativeRealEax=eaxSet;eaxSet=nativeEax;nativeAcousticAction=1;
    realGenSources=qalGenSources;qalGenSources=captureSources;
    assert(!nativeShot(0,101)&&!nativePending.cookie&&!nativePreparing&&!isSource(generated));
    eaxSet=nativeRealEax;qalGenSources=realGenSources;assert(ALab_LoadedPlaying(0,100,200));++nativeGroups;
    eaxSet=nativeEax;nativeAcousticAction=2;
    assert(!nativeShot(0,101)&&!ALab_Active()&&!nativePending.cookie&&!nativePreparing);
    assert(ALab_Init(22050,0,nullptr)&&ALab_NativeReady(22050));++nativeGroups;
    assert(nativeShot(0,100));nativeRealQuery=qalGetSourcei;qalGetSourcei=nativeQuery;nativeQueryAction=2;
    assert(!ALab_NativeCommit(0,100)&&!ALab_Active());
    assert(ALab_Init(22050,0,nullptr)&&nativeShot(0,100)&&ALab_NativeCommit(0,100));++nativeGroups;
    // Real simultaneous capacity, not a software mock of allocation success.
    ALab_NativeClear();for(int i=0;i<77;i++)if(i<32||i>=45)assert(nativeShot(i,1000+i)&&ALab_NativeCommit(i,1000+i));
    assert(std::count_if(nativeVoices.begin(),nativeVoices.end(),[](auto&v){return v.cookie!=0;})==64);
    ALab_Clear(1,1);assert(!nativePending.cookie);for(auto&v:nativeVoices)assert(!v.cookie&&!v.voice.source);++nativeGroups;
    assert(nativeShot(0,100));faulted=true;assert(ALab_NativeStatus(0,100,200)==ALAB_NATIVE_ERROR);faulted=false;
    ALab_Shutdown();assert(!ALab_NativeReady(22050));++nativeGroups;
    assert(ALab_Init(22050,0,nullptr));nativeRealGen=qalGenSources;qalGenSources=nativeRetireGen;
    assert(!nativeShot(0,100)&&!ALab_Active()&&!nativePreparing&&!nativePending.cookie);++nativeGroups;
    assert(ALab_Init(22050,0,nullptr)&&nativeShot(0,100)&&ALab_NativeCommit(0,100));ALab_Shutdown();
    assert(nativeGroups==22);
    std::printf("NATIVE_BACKEND groups=%d passed; real OpenAL PCM/output/EOF,64slots; CNO frame authority NOT attached\n",nativeGroups);
}
