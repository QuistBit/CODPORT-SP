/* Entire actual OpenAL/EAL backend, real local OpenAL Soft loopback; no game,
 * commercial assets, window, audio device or simplified mixer. */
#include "snd_al_lab.cpp"
#include <cassert>
#include <cstdio>
#ifdef NDEBUG
#error Assertions must remain active in this component
#endif
static int groups;
static float position[3]{};
static short pcm[4096];
static decltype(qalGenSources) realGenSources;
static ALuint generated;
static void AL_APIENTRY captureSources(ALsizei n,ALuint *out) noexcept {realGenSources(n,out);if(n)generated=out[0];}
static void AL_APIENTRY noBuffers(ALsizei n,ALuint *out) noexcept {for(int i=0;i<n;i++)out[i]=0;}
static void AL_APIENTRY noPlay(ALuint) noexcept {}
static bool prepare(int slot,unsigned long long owner,double offset=0);
static decltype(qalGetSourcei) realGetSource;
static int queryReentry;
static void AL_APIENTRY reenterQuery(ALuint source,ALenum param,ALint *value) noexcept {
    realGetSource(source,param,value);
    int action=queryReentry;queryReentry=0;
    if(action==1)ALab_Clear(1,1);
    else if(action==2)ALab_Shutdown();
    else if(action==3){
        /* Same cookie/resource reused without a global clear: serial must
         * revoke the queried lease, even if the numeric source is recycled. */
        assert(ALab_LoadedRelease(3,300));
        assert(ALab_LoadedPrepareOneShot(3,300,400,pcm,64,22050,position,1,0,.4f,1,0));
        assert(ALab_LoadedCommit(3,300));
    }
}
static bool oneShot(int slot,unsigned long long owner,float pitch=1,double offset=0,int spatial=0) {
    return ALab_LoadedPrepareOneShot(slot,owner,owner+100,pcm,64,22050,position,!spatial,0,.4f,pitch,offset)!=0;
}
static void finiteGroups() {
    ALab_Clear(1,1);
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_ABSENT);
    assert(ALab_LoadedStatus(-1,300,400)==ALAB_LOADED_ERROR && ALab_LoadedStatus(3,0,400)==ALAB_LOADED_ERROR);
    assert(!oneShot(3,300,1,64)&&!loadedPending.cookie);++groups;
    assert(oneShot(3,300));auto source=loadedPending.voice.source;ALint loop=1,state=0;
    qalGetSourcei(source,AL_LOOPING,&loop);qalGetSourcei(source,AL_SOURCE_STATE,&state);
    assert(!loop&&state==AL_INITIAL&&ALab_LoadedStatus(3,300,400)==ALAB_LOADED_ABSENT);
    assert(ALab_LoadedCommit(3,300)&&ALab_LoadedStatus(3,300,400)==ALAB_LOADED_PLAYING);++groups;
    int out[256]{};ALab_Render(out,32);bool nonzero=false;for(int i=0;i<64;i++)nonzero|=out[i]!=0;assert(nonzero);
    auto serial=loadedVoices[3].serial;auto buffer=loadedVoices[3].voice.buffer;
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_PLAYING);
    ALab_Render(out,128);assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_COMPLETE);++groups;
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_COMPLETE && loadedVoices[3].serial==serial);
    assert(loadedVoices[3].voice.source==source&&loadedVoices[3].voice.buffer==buffer);
    assert(!ALab_LoadedPlaying(3,300,400)&&!ALab_LoadedUpdate(3,300,400,position,1,0,.4f,1));
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_COMPLETE);
    assert(ALab_LoadedRelease(3,300)&&ALab_LoadedStatus(3,300,400)==ALAB_LOADED_ABSENT);++groups;
    /* Two simultaneous finite playbacks of the same PCM are independent;
     * no entity singleton or loop refresh identity is inferred by backend. */
    assert(oneShot(3,300,.5f)&&ALab_LoadedCommit(3,300));
    assert(oneShot(4,301,2,0,1)&&ALab_LoadedCommit(4,301));
    assert(prepare(0,302)&&ALab_LoadedCommit(0,302));
    ALab_Render(out,32);
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_PLAYING);
    assert(ALab_LoadedStatus(4,301,401)==ALAB_LOADED_COMPLETE);
    assert(ALab_LoadedStatus(0,302,402)==ALAB_LOADED_PLAYING);++groups;
    ALab_Render(out,128);assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_COMPLETE);
    assert(ALab_LoadedStatus(0,302,402)==ALAB_LOADED_PLAYING);
    assert(ALab_LoadedRelease(3,300)&&ALab_LoadedRelease(4,301));
    assert(oneShot(3,300,1,63.5)&&ALab_LoadedCommit(3,300));ALab_Render(out,2);
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_COMPLETE);++groups;
    /* Backend fault, stale cookie/resource and stopped loop cannot fabricate
     * finite completion. Errors leave retained ownership for exact cleanup. */
    assert(ALab_LoadedStatus(3,999,400)==ALAB_LOADED_ABSENT && ALab_LoadedStatus(3,300,999)==ALAB_LOADED_ABSENT);
    faulted=true;assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_ERROR);faulted=false;
    qalSourceStop(loadedVoices[0].voice.source);assert(ALab_LoadedStatus(0,302,402)==ALAB_LOADED_ERROR);++groups;
    /* A refused finite replacement cannot destroy the previous loop. */
    assert(prepare(0,303)&&ALab_LoadedCommit(0,303));
    assert(oneShot(0,304));auto savePlay=qalSourcePlay;qalSourcePlay=noPlay;
    assert(!ALab_LoadedCommit(0,304));qalSourcePlay=savePlay;ALab_LoadedAbort(304);
    assert(ALab_LoadedStatus(0,303,403)==ALAB_LOADED_PLAYING);++groups;
    assert(ALab_LoadedRelease(3,300)&&oneShot(3,300)&&ALab_LoadedCommit(3,300));
    realGetSource=qalGetSourcei;qalGetSourcei=reenterQuery;queryReentry=3;
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_ERROR);qalGetSourcei=realGetSource;
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_PLAYING);++groups;
    qalGetSourcei=reenterQuery;queryReentry=1;
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_ERROR);qalGetSourcei=realGetSource;
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_ABSENT);++groups;
    assert(oneShot(3,300)&&ALab_LoadedCommit(3,300));qalGetSourcei=reenterQuery;queryReentry=2;
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_ERROR&&!ALab_Active());
    assert(ALab_Init(22050,0,nullptr)&&ALab_LoadedReady(22050));++groups;
    assert(oneShot(3,300)&&ALab_LoadedCommit(3,300));realGetSource=qalGetSourcei;qalGetSourcei=reenterQuery;queryReentry=3;
    assert(!ALab_LoadedUpdate(3,300,400,position,1,0,.4f,1));qalGetSourcei=realGetSource;
    assert(ALab_LoadedStatus(3,300,400)==ALAB_LOADED_PLAYING);++groups;
    qalGetSourcei=reenterQuery;queryReentry=2;
    assert(!ALab_LoadedUpdate(3,300,400,position,1,0,.4f,1)&&!ALab_Active());
    assert(ALab_Init(22050,0,nullptr)&&ALab_LoadedReady(22050));++groups;
    /* Commit has the same imported-query boundary as status. */
    assert(oneShot(3,300));realGetSource=qalGetSourcei;qalGetSourcei=reenterQuery;queryReentry=2;
    assert(!ALab_LoadedCommit(3,300)&&!ALab_Active());
    assert(ALab_Init(22050,0,nullptr)&&ALab_LoadedReady(22050));++groups;
}
static EaxFn realEax;
static int reentry;
static ALenum AL_APIENTRY reenterEax(const GUID*guid,ALuint property,ALuint source,ALvoid*value,ALuint bytes) {
    if(reentry==1)ALab_Clear(1,1);
    else if(reentry==2)ALab_Shutdown();
    else if(reentry==3||reentry==4){
        int mode=reentry;reentry=0;
        auto cookie=mode==3?90:loadedVoices[0].cookie;
        auto resource=mode==3?190:loadedVoices[0].resource;
        if(mode==3)ALab_Clear(1,1);else assert(ALab_LoadedRelease(0,cookie));
        assert(ALab_LoadedPrepare(0,cookie,resource,pcm,4096,22050,position,1,0,.6f,.75f,17.5));
        assert(ALab_LoadedCommit(0,cookie));
    }else return realEax(guid,property,source,value,bytes);
    return AL_NO_ERROR;
}
static bool prepare(int slot,unsigned long long owner,double offset) {
    return ALab_LoadedPrepare(slot,owner,owner+100,pcm,4096,22050,position,1,0,.4f,1,offset)!=0;
}
int main() {
    for(int i=0;i<4096;i++)pcm[i]=static_cast<short>(std::sin(i*.1)*12000);
    assert(ALab_Init(22050,0,nullptr));assert(ALab_LoadedReady(22050)&&!ALab_LoadedReady(44100));++groups;
    auto getDouble=reinterpret_cast<LPALGETSOURCEDSOFT>(qalGetProcAddress("alGetSourcedSOFT"));
    auto getFloat=reinterpret_cast<decltype(&alGetSourcef)>(GetProcAddress(dll,"alGetSourcef"));
    auto isSource=reinterpret_cast<decltype(&alIsSource)>(GetProcAddress(dll,"alIsSource"));assert(getDouble&&getFloat&&isSource);
    assert(prepare(0,1,.5));auto pending=loadedPending.voice.source;ALint state=0;qalGetSourcei(pending,AL_SOURCE_STATE,&state);
    assert(state==AL_INITIAL&&!ALab_LoadedPlaying(0,1,101));assert(ALab_LoadedCommit(0,1)&&ALab_LoadedPlaying(0,1,101));++groups;
    auto first=loadedVoices[0].voice.source,buffer=loadedVoices[0].voice.buffer;double cursor=0;
    getDouble(first,AL_SAMPLE_OFFSET,&cursor);assert(std::abs(cursor-.5)<.001);++groups;
    int block[128]{};ALab_Render(block,64);getDouble(first,AL_SAMPLE_OFFSET,&cursor);assert(std::abs(cursor-64.5)<.001);
    bool nonzero=false;for(int v:block)nonzero|=v!=0;assert(nonzero);++groups;
    assert(ALab_LoadedUpdate(0,1,101,position,1,0,.2f,1.5f));double after=0;getDouble(first,AL_SAMPLE_OFFSET,&after);
    assert(after==cursor && loadedVoices[0].voice.source==first && loadedVoices[0].voice.buffer==buffer);
    float pitch=0,gain=0;getFloat(first,AL_PITCH,&pitch);getFloat(first,AL_GAIN,&gain);assert(pitch==1.5f&&gain==.2f);++groups;
    ALab_Render(block,32);getDouble(first,AL_SAMPLE_OFFSET,&after);assert(std::abs(after-cursor-48)<.001);++groups;
    /* Legacy one-shot/loop slots remain independent from new owned slot0. */
    ALab_Voice(0,pcm,17,pcm,4096,22050,0,position,1,0,0,1,0);auto legacy=voices[0].source;assert(legacy&&legacy!=first);
    ALab_BeginLoops();int slot=ALab_LoopSlot(12,pcm);assert(slot>=96);ALab_Voice(slot,pcm,0,pcm,4096,22050,1,position,1,0,0,1,0);ALab_EndLoops();
    ALab_BeginLoops();ALab_EndLoops();assert(ALab_LoadedPlaying(0,1,101)&&voices[0].source==legacy);++groups;
    assert(!prepare(0,1));assert(prepare(0,2));pending=loadedPending.voice.source;qalGetSourcei(pending,AL_SOURCE_STATE,&state);
    assert(state==AL_INITIAL && ALab_LoadedPlaying(0,1,101));ALab_LoadedAbort(999);assert(loadedPending.cookie==2);
    ALab_LoadedAbort(2);assert(!isSource(pending)&&ALab_LoadedPlaying(0,1,101));++groups;
    assert(prepare(0,2)&&ALab_LoadedCommit(0,2));assert(!isSource(first)&&ALab_LoadedPlaying(0,2,102));
    assert(!ALab_LoadedRelease(0,1)&&ALab_LoadedPlaying(0,2,102)&&voices[0].source==legacy);++groups;
    assert(!ALab_LoadedUpdate(0,1,101,position,1,0,1,1)&&!ALab_LoadedUpdate(0,2,999,position,1,0,1,1));++groups;
    assert(prepare(0,3));auto savePlay=qalSourcePlay;qalSourcePlay=noPlay;
    assert(!ALab_LoadedCommit(0,3)&&ALab_LoadedPlaying(0,2,102));qalSourcePlay=savePlay;ALab_LoadedAbort(3);++groups;
    assert(!ALab_LoadedPrepare(1,3,103,pcm,4096,22050,position,1,0,1,0,0));
    assert(!ALab_LoadedPrepare(1,3,103,pcm,4096,22050,position,1,0,1,1,-1));assert(!loadedPending.cookie);++groups;
    auto saveBuffers=qalGenBuffers;realGenSources=qalGenSources;qalGenSources=captureSources;qalGenBuffers=noBuffers;
    assert(!prepare(0,3)&&generated&&!isSource(generated)&&ALab_LoadedPlaying(0,2,102));qalGenBuffers=saveBuffers;qalGenSources=realGenSources;++groups;
    /* Foreign acoustic callback clears the namespace while a LOCAL pending
     * voice exists. The operation must not republish or leak that source. */
    realEax=eaxSet;eaxSet=reenterEax;reentry=1;realGenSources=qalGenSources;qalGenSources=captureSources;
    assert(!prepare(0,3)&&!loadedPending.cookie&&!loadedVoices[0].cookie&&!isSource(generated));
    eaxSet=realEax;qalGenSources=realGenSources;assert(ALab_Active());++groups;
    assert(prepare(0,4)&&ALab_LoadedCommit(0,4));eaxSet=reenterEax;reentry=1;
    assert(!ALab_LoadedUpdate(0,4,104,position,1,1,.5f,1));assert(!loadedVoices[0].cookie&&!loadedVoices[0].voice.props);
    eaxSet=realEax;++groups;
    assert(prepare(0,40)&&ALab_LoadedCommit(0,40));eaxSet=reenterEax;reentry=3;
    assert(!ALab_LoadedUpdate(0,40,140,position,1,1,.5f,1));
    assert(ALab_LoadedPlaying(0,90,190)&&loadedVoices[0].voice.acoustic.lRoom==-10000);++groups;
    auto oldSerial=loadedVoices[0].serial,oldRevision=loadedRevision;reentry=4;
    assert(!ALab_LoadedUpdate(0,90,190,position,1,1,.5f,1));
    assert(loadedRevision==oldRevision&&loadedVoices[0].serial>oldSerial&&ALab_LoadedPlaying(0,90,190));
    getFloat(loadedVoices[0].voice.source,AL_GAIN,&gain);getFloat(loadedVoices[0].voice.source,AL_PITCH,&pitch);
    assert(gain==.6f&&pitch==.75f&&loadedVoices[0].voice.acoustic.lRoom==-10000);eaxSet=realEax;++groups;
    /* Serial exhaustion cannot wrap into a reused identity or stop a live one. */
    assert(prepare(0,5)&&ALab_LoadedCommit(0,5));auto serial=loadedSerial;loadedSerial=ULLONG_MAX;
    assert(!prepare(1,6)&&ALab_LoadedPlaying(0,5,105));loadedSerial=serial;++groups;
    auto doubleAPI=loadedSourced;loadedSourced=nullptr;assert(!ALab_LoadedReady(22050)&&!prepare(1,6)&&ALab_Active());loadedSourced=doubleAPI;++groups;
    assert(prepare(1,6));ALab_Clear(1,1);assert(!loadedPending.cookie&&!loadedVoices[0].cookie&&!ALab_LoadedPlaying(0,5,105));++groups;
    /* Context retirement inside acoustic processing must not call an unloaded
     * DLL or restore old bookkeeping after Shutdown. */
    eaxSet=reenterEax;reentry=2;assert(!prepare(0,7));assert(!ALab_Active()&&!loadedPending.cookie&&!loadedPreparing);
    assert(ALab_Init(22050,0,nullptr)&&prepare(0,8)&&ALab_LoadedCommit(0,8));++groups;
    getDouble=reinterpret_cast<LPALGETSOURCEDSOFT>(qalGetProcAddress("alGetSourcedSOFT"));assert(getDouble);
    ALab_Skip(8);getDouble(loadedVoices[0].voice.source,AL_SAMPLE_OFFSET,&cursor);assert(cursor==8);
    assert(ALab_LoadedRelease(0,8)&&!ALab_LoadedPlaying(0,8,108));++groups;
    finiteGroups();ALab_Shutdown();assert(!ALab_LoadedReady(22050));
    std::printf("PASS %d actual OpenAL loaded groups; real loopback PCM/cursor/resources/finite status\n",groups);
    return 0;
}
