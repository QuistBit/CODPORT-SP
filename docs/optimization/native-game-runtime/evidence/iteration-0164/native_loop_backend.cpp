#include "../iteration-0163/native_pipeline_backend.cpp"
extern "C" unsigned NativeLoopSource(int slot){return nativeVoices[slot].voice.source;}
extern "C" unsigned NativeLoopBuffer(int slot){return nativeVoices[slot].voice.buffer;}
extern "C" int NativeLoopFlag(int slot){return nativeVoices[slot].loop;}
extern "C" void NativeLoopStop(int slot){qalSourceStop(nativeVoices[slot].voice.source);}
extern "C" int NativePhysicalLoops(void){static short samples[64];float position[3]{};int count=0;for(int i=0;i<64;i++)samples[i]=static_cast<short>(std::sin(i*.1)*12000);ALab_Clear(1,1);
 for(int i=0;i<77;i++)if(i<32||i>=45){assert(ALab_NativePrepareLoop(i,1000+i,2000+i,samples,64,22050,position,i>=45,0,.4f,1,0)&&ALab_NativeCommit(i,1000+i));++count;}
 int output[512]{};ALab_Render(output,256);for(int i=0;i<77;i++)if(i<32||i>=45)assert(ALab_NativePlaying(i,1000+i,2000+i));ALab_NativeClear();return count;
}
