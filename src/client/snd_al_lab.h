#ifndef COD1_AL_LAB_H
#define COD1_AL_LAB_H
#ifdef __cplusplus
extern "C" {
#endif
int ALab_Init(int rate,int hrtf,void (*log)(const char *));
void ALab_Shutdown(void);
int ALab_Active(void);
/* ENGINE-private loaded namespace, disjoint from legacy voices/loops.
 * Prepare uploads without playing; Commit starts and replaces only on success.
 * Caller retains its PCM/scene lease across these operations and aborts on
 * revoked ownership. Refresh never uploads, seeks or restarts a source. */
int ALab_LoadedReady(int rate);
int ALab_LoadedPrepare(int slot,unsigned long long cookie,unsigned long long resource,
    const short *pcm,int frames,int rate,const float *position,int relative,int wet,
    float gain,float pitch,double offset);
/* Finite samples retain an exact owner until Release. Status is observation,
 * never a restart, retirement, GAME notification or allocation policy. */
int ALab_LoadedPrepareOneShot(int slot,unsigned long long cookie,unsigned long long resource,
    const short *pcm,int frames,int rate,const float *position,int relative,int wet,
    float gain,float pitch,double offset);
enum { ALAB_LOADED_ERROR=-1, ALAB_LOADED_ABSENT=0,
       ALAB_LOADED_PLAYING=1, ALAB_LOADED_COMPLETE=2 };
int ALab_LoadedStatus(int slot,unsigned long long cookie,unsigned long long resource);
int ALab_LoadedCommit(int slot,unsigned long long cookie);
int ALab_LoadedUpdate(int slot,unsigned long long cookie,unsigned long long resource,
    const float *position,int relative,int wet,float gain,float pitch);
int ALab_LoadedPlaying(int slot,unsigned long long cookie,unsigned long long resource);
void ALab_LoadedAbort(unsigned long long cookie);
int ALab_LoadedRelease(int slot,unsigned long long cookie);
/* Clock ownership lasts through runtime fallback until sound shutdown. */
int ALab_MonotonicClock(void);
int ALab_LoadEal(const void *data,int bytes,const char *name);
void ALab_Listener(const float *position,const float *forward,const float *up,int effects);
int ALab_NeedsVoice(int slot,const void *key,int token);
void ALab_Voice(int slot,const void *key,int token,const short *pcm,int frames,int rate,int loop,const float *position,int relative,int wet,float gain,float pitch,int offset);
void ALab_StopVoice(int slot);
void ALab_Clear(int streams,int music);
void ALab_ResetStream(int index);
void ALab_BeginLoops(void);
int ALab_LoopSlot(int entity,const void *key);
void ALab_EndLoops(void);
void ALab_Stream(int index,int start,int end,const int *raw,int mask,int channels,const float *position,int relative,int wet,float gain);
void ALab_Render(int *stereoPairs,int frames);
void ALab_Skip(int frames);
const char *ALab_Info(void);
#ifdef __cplusplus
}
#endif
#endif
