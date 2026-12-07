#include "../iteration-0169/native_wet_backend.cpp"
extern "C" void NativePositionCallback(int);
static decltype(qalSource3f) positionSet;
static int positionFault;
static ALabNativePosition*positionBorrowed;
static void AL_APIENTRY positionSetter(ALuint source,ALenum param,ALfloat x,ALfloat y,ALfloat z) noexcept {
 auto call=positionSet;call(source,param,x,y,z);qalSource3f=call;int mode=positionFault;positionFault=0;
 if(mode==4){assert(positionBorrowed);for(int i=0;i<3;i++)positionBorrowed->world[i]=positionBorrowed->provider[i]=NAN;}
 else NativePositionCallback(mode);
}
extern "C" void NativePositionInject(int mode){positionSet=qalSource3f;positionFault=mode;qalSource3f=positionSetter;}
extern "C" void NativePositionAssert(int slot,float x,float y,float z){
 auto get=reinterpret_cast<LPALGETSOURCE3F>(GetProcAddress(dll,"alGetSource3f"));assert(get&&nativeVoices[slot].voice.source);ALint relative=0;float point[3]{};auto source=nativeVoices[slot].voice.source;
 qalGetSourcei(source,AL_SOURCE_RELATIVE,&relative);get(source,AL_POSITION,point,point+1,point+2);assert(qalGetError()==AL_NO_ERROR&&relative==AL_TRUE&&point[0]==x&&point[1]==y&&point[2]==z);
}
extern "C" void NativePositionCopied(int slot){
 ALabNativePosition p{{200,0,100},{11,12,13}};positionBorrowed=&p;NativePositionInject(4);auto &v=nativeVoices[slot];assert(ALab_NativeUpdate(slot,v.cookie,v.resource,&p,0,1,.4f,1));positionBorrowed=nullptr;
 NativePositionAssert(slot,11,12,-13);NativeWetAssert(slot,-2300,0,0);assert(std::isnan(p.world[0])&&std::isnan(p.provider[0]));
}
