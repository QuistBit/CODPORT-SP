#include "snd_al_lab.cpp"
#include <cassert>
extern "C" int Bridge_Run(void);
extern "C" void Bridge_Reentry(int);
static EaxFn bridgeRealEax;
static decltype(qalSourcePlay) bridgeRealPlay;
static decltype(qalGenBuffers) bridgeRealBuffers;
static decltype(qalSourceStop) bridgeRealStop;
static int bridgeFault;
static ALenum AL_APIENTRY bridgeEax(const GUID*g,ALuint p,ALuint s,ALvoid*v,ALuint n){
 if(bridgeFault==1||bridgeFault==3){int f=bridgeFault;bridgeFault=0;Bridge_Reentry(f);return AL_NO_ERROR;}
 if(bridgeFault==5){bridgeFault=0;faulted=true;return AL_NO_ERROR;}
 return bridgeRealEax(g,p,s,v,n);
}
static void AL_APIENTRY bridgePlay(ALuint s) noexcept {bridgeRealPlay(s);if(bridgeFault==2){bridgeFault=0;Bridge_Reentry(2);}}
static void AL_APIENTRY bridgeBuffers(ALsizei n,ALuint*p) noexcept {if(bridgeFault==4){bridgeFault=0;for(int i=0;i<n;i++)p[i]=0;return;}bridgeRealBuffers(n,p);}
static void AL_APIENTRY bridgeStop(ALuint s) noexcept {bridgeRealStop(s);if(bridgeFault==6){bridgeFault=0;Bridge_Reentry(6);}}
extern "C" void Bridge_Fault(int mode){
 if(eaxSet!=bridgeEax)bridgeRealEax=eaxSet;if(qalSourcePlay!=bridgePlay)bridgeRealPlay=qalSourcePlay;if(qalGenBuffers!=bridgeBuffers)bridgeRealBuffers=qalGenBuffers;
 if(qalSourceStop!=bridgeStop)bridgeRealStop=qalSourceStop;qalSourceStop=bridgeStop;
 eaxSet=bridgeEax;qalSourcePlay=bridgePlay;qalGenBuffers=bridgeBuffers;bridgeFault=mode;
 if(mode==3)loadedVoices[0].voice.props=false;
}
extern "C" unsigned Bridge_Source(int slot){return loadedVoices[slot].voice.source;}
extern "C" double Bridge_Cursor(int slot){
 double p=0;auto get=reinterpret_cast<LPALGETSOURCEDSOFT>(qalGetProcAddress("alGetSourcedSOFT"));get(loadedVoices[slot].voice.source,AL_SAMPLE_OFFSET,&p);return p;
}
int main(){return Bridge_Run();}
