#include "../iteration-0178/shock_source_backend.cpp"
extern "C" void ShockWetReentry(int);
static EaxFn shockWetOriginal;
static int shockWetMode,shockWetRoomCalls,shockWetFullListener,shockWetEight,shockWetSeven;
static ALenum AL_APIENTRY shockWetTrace(const GUID*g,ALuint property,ALuint source,ALvoid*value,ALuint bytes){
 bool room=!std::memcmp(g,&listenerGuid,sizeof(*g))&&property==2;
 bool eight=!std::memcmp(g,&sourceGuid,sizeof(*g))&&property==8;
 bool seven=!std::memcmp(g,&sourceGuid,sizeof(*g))&&property==7;
 shockWetRoomCalls+=room;shockWetEight+=eight;shockWetSeven+=seven;
 shockWetFullListener+=!std::memcmp(g,&listenerGuid,sizeof(*g))&&property==1;
 auto result=shockWetOriginal(g,property,source,value,bytes);int mode=shockWetMode;
 if(mode&&((mode<=2&&room)||(mode>=3&&eight))){shockWetMode=0;ShockWetReentry(mode);}
 return result;
}
extern "C" void ShockWetTraceStart(int mode){if(eaxSet!=shockWetTrace){shockWetOriginal=eaxSet;eaxSet=shockWetTrace;}shockWetMode=mode;shockWetRoomCalls=shockWetFullListener=shockWetEight=shockWetSeven=0;}
extern "C" int ShockWetTraceCount(int which){return which==0?shockWetRoomCalls:which==1?shockWetFullListener:which==2?shockWetEight:shockWetSeven;}
extern "C" void ShockWetActual(int slot,int level){auto&v=nativeVoices[slot];int room=99,hf=99;assert(v.voice.source&&v.wetRoom==level&&v.wetHF==level);assert(!eaxGet(&sourceGuid,7,v.voice.source,&room,4)&&!eaxGet(&sourceGuid,8,v.voice.source,&hf,4));assert(room==level&&hf==level&&v.voice.acoustic.lRoom==level&&v.voice.acoustic.lRoomHF==level);}

extern "C" void MixedRenderReentry(int);
static LPALCRENDERSAMPLESSOFT mixedOriginalRender;static int mixedRenderMode;
static void ALC_APIENTRY mixedRender(ALCdevice*d,ALCvoid*p,ALCsizei n)noexcept{auto real=mixedOriginalRender;int mode=mixedRenderMode;mixedRenderMode=0;renderSamples=real;real(d,p,n);MixedRenderReentry(mode);}
extern "C" void MixedRenderFault(int mode){mixedRenderMode=mode;mixedOriginalRender=renderSamples;renderSamples=mixedRender;}

extern "C" void MixedReleaseAbortReentry(void);
static decltype(qalSourceStop) mixedStop;
static void AL_APIENTRY mixedReleaseAbort(ALuint source)noexcept{auto real=mixedStop;qalSourceStop=real;real(source);MixedReleaseAbortReentry();}
extern "C" void MixedReleaseAbortFault(void){mixedStop=qalSourceStop;qalSourceStop=mixedReleaseAbort;}
