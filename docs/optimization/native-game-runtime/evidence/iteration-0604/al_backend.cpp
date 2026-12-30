/* Observe the actual OpenAL Soft source after rendering, via the loaded
 * backend's own context. No system output device or volume change. */
#include "snd_al_lab.cpp"
#include <cassert>
extern "C" unsigned Sample_Source(void){return loadedVoices[0].voice.source;}
extern "C" double Sample_Cursor(void){
 double p=0;
 auto get=reinterpret_cast<LPALGETSOURCEDSOFT>(qalGetProcAddress("alGetSourcedSOFT"));
 assert(get&&Sample_Source());get(Sample_Source(),AL_SAMPLE_OFFSET,&p);
 assert(qalGetError()==AL_NO_ERROR);return p;
}
