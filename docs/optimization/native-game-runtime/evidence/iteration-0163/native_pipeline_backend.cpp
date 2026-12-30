#include "snd_al_lab.cpp"
#include <cassert>
extern "C" void NativeBridgeReentry(int);
static int nativeBridgeMode;
static EaxFn nativeBridgeEax;
static LPALCRENDERSAMPLESSOFT nativeBridgeRender;
static ALenum AL_APIENTRY nativeBridgeAcoustic(const GUID*g,ALuint p,ALuint s,ALvoid*v,ALuint n){
 int mode=nativeBridgeMode;nativeBridgeMode=0;eaxSet=nativeBridgeEax;if(mode){NativeBridgeReentry(mode);return AL_NO_ERROR;}return nativeBridgeEax(g,p,s,v,n);
}
static void ALC_APIENTRY nativeBridgeSamples(ALCdevice*d,ALCvoid*p,ALCsizei n) noexcept {
 int mode=nativeBridgeMode;nativeBridgeRender(d,p,n);renderSamples=nativeBridgeRender;nativeBridgeMode=0;NativeBridgeReentry(mode==6?3:4);
}
extern "C" void NativeBridgeFault(int mode){nativeBridgeMode=mode;if(mode==4||mode==6){nativeBridgeRender=renderSamples;renderSamples=nativeBridgeSamples;}else{nativeBridgeEax=eaxSet;eaxSet=nativeBridgeAcoustic;nativeVoices[0].voice.props=false;}}
extern "C" double NativeBridgeCursor(int slot){assert(nativeSlot(slot)&&nativeVoices[slot].voice.source);auto get=reinterpret_cast<LPALGETSOURCEDSOFT>(qalGetProcAddress("alGetSourcedSOFT"));assert(get);double cursor=0;get(nativeVoices[slot].voice.source,AL_SAMPLE_OFFSET,&cursor);return cursor;}
extern "C" void NativeBridgeLegacy(void){static short samples[4096];float position[3]{};for(int i=0;i<4096;i++)samples[i]=static_cast<short>(std::sin(i*.1)*12000);ALab_Voice(0,samples,7,samples,4096,22050,0,position,1,0,.5f,1,0);}
