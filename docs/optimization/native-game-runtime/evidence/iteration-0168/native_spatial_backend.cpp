#include "../iteration-0167/native_map_backend.cpp"
extern "C" float NativeSpatialGain(int slot){auto get=reinterpret_cast<LPALGETSOURCEF>(GetProcAddress(dll,"alGetSourcef"));assert(get&&nativeVoices[slot].voice.source);float gain=-1;get(nativeVoices[slot].voice.source,AL_GAIN,&gain);assert(qalGetError()==AL_NO_ERROR);return gain;}
