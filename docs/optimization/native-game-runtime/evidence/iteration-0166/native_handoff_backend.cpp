#include "../iteration-0165/native_base_backend.cpp"
extern "C" void HandoffReentry(int);
static LPALGETSOURCEDSOFT handoffRead;
static decltype(qalSourceStop) handoffStop;
static int handoffMode;
static void handoffAction(int mode){
 if(mode==4)ALab_Shutdown();
 else if(mode==6||mode==9){ALab_Shutdown();assert(ALab_Init(22050,0,nullptr));}
 else if(mode==5){static short samples[64]{};float position[3]{};assert(ALab_NativeRelease(0,nativeVoices[0].cookie));assert(ALab_NativePrepareLoop(0,999,888,samples,64,22050,position,0,0,.4f,1,0)&&ALab_NativeCommit(0,999));}
 else HandoffReentry(mode);
}
static void AL_APIENTRY handoffGet(ALuint source,ALenum param,ALdouble*out) noexcept {
 handoffRead(source,param,out);int mode=handoffMode;handoffMode=0;if(mode)handoffAction(mode);
}
static void AL_APIENTRY handoffSourceStop(ALuint source) noexcept {
 qalSourceStop=handoffStop;handoffStop(source);int mode=handoffMode;handoffMode=0;if(mode)handoffAction(mode);
}
extern "C" void HandoffReadFault(int mode){handoffMode=mode;handoffRead=nativeGetSourced;assert(handoffRead);nativeGetSourced=handoffGet;}
extern "C" void HandoffReleaseFault(int mode){handoffMode=mode;handoffStop=qalSourceStop;qalSourceStop=handoffSourceStop;}
extern "C" void HandoffMissingCursor(int missing){static LPALGETSOURCEDSOFT saved;if(missing){saved=nativeGetSourced;nativeGetSourced=nullptr;}else nativeGetSourced=saved;}
extern "C" void HandoffSeek(int slot,double cursor){loadedSourced(nativeVoices[slot].voice.source,AL_SAMPLE_OFFSET,cursor);assert(qalGetError()==AL_NO_ERROR);}
extern "C" int HandoffPhysicalCount(void){int n=0;for(const auto&v:nativeVoices)n+=v.voice.source!=0;return n;}
extern "C" long long HandoffRendered(void){return rendered;}
extern "C" int HandoffDisabled(void){return !ALab_Active()&&ALab_MonotonicClock()&&!ALab_NativeReady(sampleRate)&&!ALab_LoadedReady(sampleRate);}
