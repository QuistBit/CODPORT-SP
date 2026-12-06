/* Real OpenAL loaded samples. No legacy slot is borrowed, no raw stream is
 * synthesized. A pending source is silent until Commit; the prior voice stays
 * live until the replacement has actually reached AL_PLAYING. */
namespace {
constexpr int NLOADED=96;
struct LoadedVoice {Voice voice;unsigned long long cookie=0,resource=0,revision=0,contextId=0,serial=0;bool loop=true;};
std::array<LoadedVoice,NLOADED> loadedVoices;
LoadedVoice loadedPending;
int loadedPendingSlot=-1,loadedClearing=0;
bool loadedPreparing=false;
unsigned long long loadedSerial=0;
bool loadedContextCurrent(unsigned long long id) noexcept {return active&&context&&dll&&id==loadedContext;}
bool loadedCurrent(unsigned long long revision,unsigned long long id) noexcept {
 return loadedContextCurrent(id)&&!faulted&&!loadedClearing&&revision==loadedRevision;
}
void destroyLoaded(LoadedVoice &entry) noexcept {
 LoadedVoice old=entry;entry=LoadedVoice{};
 if(!old.voice.source&&!old.voice.buffer)return;
 auto id=loadedContext;
 if(!loadedContextCurrent(id))return;
 if(old.voice.source){qalSourceStop(old.voice.source);if(!loadedContextCurrent(id))return;qalDeleteSources(1,&old.voice.source);}
 if(!loadedContextCurrent(id))return;
 if(old.voice.buffer)qalDeleteBuffers(1,&old.voice.buffer);
 if(loadedContextCurrent(id)&&qalGetError()!=AL_NO_ERROR){faulted=true;++errors;}
}
void clearLoaded() noexcept {
 ++loadedClearing;if(loadedRevision!=ULLONG_MAX)++loadedRevision;
 destroyLoaded(loadedPending);loadedPendingSlot=-1;
 for(auto &v:loadedVoices)destroyLoaded(v);
 --loadedClearing;
}
bool loadedArguments(const float *p,int relative,int wet,float gain,float pitch) noexcept {
 if(!p||(relative!=0&&relative!=1)||(wet!=0&&wet!=1)||!std::isfinite(gain)||gain<0||gain>4||
    !std::isfinite(pitch)||pitch<=0||pitch>4)return false;
 for(int i=0;i<3;i++)if(!std::isfinite(p[i]))return false;
 return true;
}
bool loadedParameters(LoadedVoice &v,const float *p,int relative,int wet,float gain,float pitch) {
 auto revision=loadedRevision,id=loadedContext;
 LoadedVoice snapshot=v;
 qalSourcei(snapshot.voice.source,AL_SOURCE_RELATIVE,relative?AL_TRUE:AL_FALSE);
 qalSource3f(snapshot.voice.source,AL_POSITION,relative?0:p[0],relative?0:p[1],relative?0:p[2]);
 qalSourcef(snapshot.voice.source,AL_ROLLOFF_FACTOR,0);qalSourcef(snapshot.voice.source,AL_PITCH,pitch);qalSourcef(snapshot.voice.source,AL_GAIN,gain);
 /* Acoustic lookup/logging may retire/reuse the slot. Never pass references
  * into a live entry across that boundary or restore its old metadata. */
 acoustic(snapshot.voice.source,snapshot.voice.acoustic,snapshot.voice.props,relative?listener:p,wet!=0);
 if(!loadedCurrent(revision,id)||v.serial!=snapshot.serial||v.cookie!=snapshot.cookie||
    v.resource!=snapshot.resource||v.voice.source!=snapshot.voice.source||qalGetError()!=AL_NO_ERROR)return false;
 v.voice.acoustic=snapshot.voice.acoustic;v.voice.props=snapshot.voice.props;return true;
}
}
extern "C" int ALab_LoadedReady(int rate) {
 return active&&!faulted&&context&&dll&&loadedSourced&&rate==sampleRate&&rate>0&&
     loadedRevision!=ULLONG_MAX&&loadedContext!=ULLONG_MAX&&!loadedClearing;
}
static int loadedPrepare(int slot,unsigned long long cookie,unsigned long long resource,
 const short *pcm,int frames,int rate,const float *p,int relative,int wet,float gain,float pitch,double offset,bool loop) {
 if(!ALab_LoadedReady(rate)||loadedSerial==ULLONG_MAX||loadedPreparing||loadedPending.cookie||slot<0||slot>=NLOADED||!cookie||!resource||
    !pcm||frames<=0||frames>INT_MAX/2||!std::isfinite(offset)||offset<0||offset>=frames||
    !loadedArguments(p,relative,wet,gain,pitch))return 0;
 if(loadedVoices[slot].cookie==cookie)return 0; /* an existing owner must Refresh */
 auto revision=loadedRevision,id=loadedContext;LoadedVoice next;next.loop=loop;loadedPreparing=true;
 try {
  /* Do not hide a prior AL error or falsely acknowledge an unavailable source. */
  if(qalGetError()!=AL_NO_ERROR){loadedPreparing=false;return 0;}
  qalGenSources(1,&next.voice.source);qalGenBuffers(1,&next.voice.buffer);
  if(!loadedCurrent(revision,id)||qalGetError()!=AL_NO_ERROR||!next.voice.source||!next.voice.buffer){if(loadedContextCurrent(id))destroyLoaded(next);loadedPreparing=false;return 0;}
  qalBufferData(next.voice.buffer,AL_FORMAT_MONO16,pcm,frames*2,rate);
  qalSourcei(next.voice.source,AL_BUFFER,next.voice.buffer);qalSourcei(next.voice.source,AL_LOOPING,loop?AL_TRUE:AL_FALSE);
  loadedSourced(next.voice.source,AL_SAMPLE_OFFSET,offset);
  if(!loadedCurrent(revision,id)||qalGetError()!=AL_NO_ERROR||!loadedParameters(next,p,relative,wet,gain,pitch)||!loadedCurrent(revision,id)){
   if(loadedContextCurrent(id))destroyLoaded(next);loadedPreparing=false;return 0;
  }
  next.cookie=cookie;next.resource=resource;next.revision=revision;next.contextId=id;next.serial=++loadedSerial;
  loadedPending=next;loadedPendingSlot=slot;loadedPreparing=false;return 1;
 }catch(...){if(loadedContextCurrent(id))destroyLoaded(next);loadedPreparing=false;return 0;}
}
extern "C" int ALab_LoadedPrepare(int slot,unsigned long long cookie,unsigned long long resource,
 const short *pcm,int frames,int rate,const float *p,int relative,int wet,float gain,float pitch,double offset) {
 return loadedPrepare(slot,cookie,resource,pcm,frames,rate,p,relative,wet,gain,pitch,offset,true);
}
extern "C" int ALab_LoadedPrepareOneShot(int slot,unsigned long long cookie,unsigned long long resource,
 const short *pcm,int frames,int rate,const float *p,int relative,int wet,float gain,float pitch,double offset) {
 return loadedPrepare(slot,cookie,resource,pcm,frames,rate,p,relative,wet,gain,pitch,offset,false);
}
extern "C" void ALab_LoadedAbort(unsigned long long cookie) {
 if(cookie&&loadedPending.cookie==cookie){destroyLoaded(loadedPending);loadedPendingSlot=-1;}
}
extern "C" int ALab_LoadedCommit(int slot,unsigned long long cookie) {
 if(slot<0||slot>=NLOADED||!cookie||loadedPendingSlot!=slot||loadedPending.cookie!=cookie||
    !loadedCurrent(loadedPending.revision,loadedPending.contextId))return 0;
 auto revision=loadedRevision,id=loadedContext,serial=loadedPending.serial;
 qalSourcePlay(loadedPending.voice.source);
 if(!loadedCurrent(revision,id)||loadedPendingSlot!=slot||loadedPending.cookie!=cookie||loadedPending.serial!=serial)return 0;
 ALint state=0;qalGetSourcei(loadedPending.voice.source,AL_SOURCE_STATE,&state);
 if(!loadedCurrent(revision,id)||loadedPendingSlot!=slot||loadedPending.cookie!=cookie||loadedPending.serial!=serial)return 0;
 if(qalGetError()!=AL_NO_ERROR||state!=AL_PLAYING)return 0;
 LoadedVoice old=loadedVoices[slot];loadedVoices[slot]=loadedPending;loadedPending=LoadedVoice{};loadedPendingSlot=-1;
 ++started;
 destroyLoaded(old);
 return loadedCurrent(revision,id)&&loadedVoices[slot].cookie==cookie&&loadedVoices[slot].serial==serial&&qalGetError()==AL_NO_ERROR;
}
extern "C" int ALab_LoadedUpdate(int slot,unsigned long long cookie,unsigned long long resource,
 const float *p,int relative,int wet,float gain,float pitch)try {
 if(slot<0||slot>=NLOADED||!cookie||!resource||!loadedArguments(p,relative,wet,gain,pitch))return 0;
 auto &v=loadedVoices[slot];auto revision=loadedRevision,id=loadedContext;
 if(v.cookie!=cookie||v.resource!=resource||!loadedCurrent(revision,id)||!v.voice.source)return 0;
 if(!loadedParameters(v,p,relative,wet,gain,pitch)||!loadedCurrent(revision,id)||v.cookie!=cookie||v.resource!=resource)return 0;
 return ALab_LoadedStatus(slot,cookie,resource)==ALAB_LOADED_PLAYING;
}catch(...){return 0;}
extern "C" int ALab_LoadedStatus(int slot,unsigned long long cookie,unsigned long long resource) {
 if(slot<0||slot>=NLOADED||!cookie||!resource||!ALab_LoadedReady(sampleRate))return ALAB_LOADED_ERROR;
 auto &v=loadedVoices[slot];
 if(v.cookie!=cookie||v.resource!=resource||!v.voice.source)return ALAB_LOADED_ABSENT;
 auto revision=loadedRevision,id=loadedContext,serial=v.serial;auto source=v.voice.source;bool loop=v.loop;
 ALint state=0;qalGetSourcei(source,AL_SOURCE_STATE,&state);
 /* A query may cross an imported backend boundary. Never call into a retired
  * DLL or let a reused slot's result authenticate the previous playback. */
 if(!loadedCurrent(revision,id)||v.cookie!=cookie||v.resource!=resource||v.serial!=serial||v.voice.source!=source)return ALAB_LOADED_ERROR;
 auto error=qalGetError();
 if(error!=AL_NO_ERROR||!loadedCurrent(revision,id)||v.cookie!=cookie||v.resource!=resource||v.serial!=serial||v.voice.source!=source)return ALAB_LOADED_ERROR;
 if(state==AL_PLAYING)return ALAB_LOADED_PLAYING;
 return !loop&&state==AL_STOPPED?ALAB_LOADED_COMPLETE:ALAB_LOADED_ERROR;
}
extern "C" int ALab_LoadedPlaying(int slot,unsigned long long cookie,unsigned long long resource) {
 return ALab_LoadedStatus(slot,cookie,resource)==ALAB_LOADED_PLAYING;
}
extern "C" int ALab_LoadedRelease(int slot,unsigned long long cookie) {
 if(slot<0||slot>=NLOADED||!cookie)return 0;
 int released=0;
 if(loadedPendingSlot==slot&&loadedPending.cookie==cookie){ALab_LoadedAbort(cookie);released=1;}
 if(loadedVoices[slot].cookie==cookie){destroyLoaded(loadedVoices[slot]);released=1;}
 return released;
}
