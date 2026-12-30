#ifndef SND_COD1_LOADED_OWNER_H
#define SND_COD1_LOADED_OWNER_H
/* ENGINE-private service, NOT a GAME/CGAME syscall or shared wire ABI.
 * Calls must own the existing sound critical section. Intake accepts only
 * already registered PCM and an authenticated current scene. Backend calls
 * retain a pending resource pin and copied operation lease. No shared wire. */
#include "../game/bg_cod1_loop_parameters.h"
#include "../game/bg_cod1_sound_channel.h"
typedef struct { uint64_t incarnation, epoch; uint32_t server; } SLDScene;
typedef struct {
    uint64_t entity_epoch, alias_generation, resource;
    uint32_t entity, generation;
    int channel, handle;
    char alias[128];
} SLDKey;
typedef struct {
    SLDScene scene;
    SLDKey key;
    uint64_t frame, sequence;
    vec3_t origin;
    C1LRange range;
    float dist_min, dist_max, slave_cap;
    unsigned spatial, mix_mode;
    /* Original alias channel ordinal and native record+0x0c scheduling stamp.
     * The latter is now - offset + duration, not a playback start timestamp.
     * These are private validated-caller metadata, not GAME wire authority. */
    unsigned native_channel;
    int32_t end_stamp;
} SLDLoop;
int S_Cod1LoadedReset(const SLDScene *scene);
uint64_t S_Cod1LoadedResource(int handle);
void S_Cod1LoadedCacheReset(void);
void S_Cod1LoadedLoaded(const sfx_t *sfx);
int S_Cod1LoadedLoop(const SLDLoop *request);
int S_Cod1LoadedOneShot(const SLDLoop *request);
/* Observation of a retained exact finite owner:0absent,1live,2elapsed.
 * No resource release, restart or script notification. */
int S_Cod1LoadedOneShotStatus(const SLDScene *scene,const SLDKey *key,uint64_t sequence);
int S_Cod1LoadedEndFrame(const SLDScene *scene, uint64_t frame);
int S_Cod1LoadedStop(const SLDScene *scene, const SLDKey *key, uint64_t sequence);
void S_Cod1LoadedClear(int all);
int S_Cod1LoadedUsesSfx(const sfx_t *sfx); /* NULL asks whether any PCM is pinned. */
int S_Cod1LoadedInvalidate(const sfx_t *sfx);
int S_Cod1LoadedMasterActive(void);
void S_Cod1LoadedMix(int clock, int count);
int S_Cod1LoadedALRender(int clock);
void S_Cod1LoadedPaint(channel_t *channel, const sfx_t *sfx, int count, int cursor);
void S_Cod1LoadedPaintFinite(channel_t *channel,const sfx_t *sfx,int count,int cursor);
#endif
