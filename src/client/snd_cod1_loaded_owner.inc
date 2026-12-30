/* Persistent loaded loops. A pending candidate stays pinned across optional
 * OpenAL upload/callbacks; publication requires its copied operation lease. */
typedef struct {
    int active, start, last_clock, rate, finite;
    SLDLoop request;
    sfx_t *sfx;
    sndBuffer *data;
    int length;
    float gain; /* Raw selected or refreshed voice volume, before spatialization. */
    channel_t channel;
    uint64_t playback;
} SLDLane;
static SLDLane sldLanes[MAX_CHANNELS];
static SLDScene sldScene;
static uint64_t sldResources[MAX_SFX], sldSerial, sldEndedFrame, sldSequence[MAX_GENTITIES];
static uint64_t sldShotSequence[MAX_GENTITIES];
static int sldResourceRates[MAX_SFX];
static struct {SLDKey key;int stopped;} sldHistory[MAX_GENTITIES];
static uint64_t sldRevision=1,sldPlaybackSerial;
static int sldBusy,sldPendingSlot=-1;
static SLDLane sldPendingPin;

static int SLD_SceneCurrent(void) {
    return sldScene.incarnation && sldScene.epoch && crit && snd.s_soundStarted &&
        cls.state == CA_ACTIVE &&
        sldScene.server == CL_Cod1AmbientServerId() &&
        sldScene.epoch == SCV_EffectsEpoch() && CL_Cod1AmbientAuthorityReady();
}
static int SLD_Current(void) {return SLD_SceneCurrent() && !snd.s_soundMute && (!ALab_Active() || ALab_LoadedReady(dma.speed));}
static int SLD_KeyEqual(const SLDKey *a, const SLDKey *b) {
    return a->entity_epoch == b->entity_epoch && a->alias_generation == b->alias_generation && a->resource == b->resource &&
        a->entity == b->entity && a->generation == b->generation &&
        a->channel == b->channel && a->handle == b->handle && !strcmp(a->alias,b->alias);
}
static int SLD_SameLifetime(const SLDKey *a,const SLDKey *b) {
    return a->entity_epoch==b->entity_epoch && a->alias_generation==b->alias_generation &&
        a->entity==b->entity && a->generation==b->generation && a->channel==b->channel && !strcmp(a->alias,b->alias);
}
static int SLD_ResourceCurrent(const SLDLane *lane) {
    int h=lane->request.key.handle;
    return h>0 && h<snd.s_numSfx && h<MAX_SFX && lane->request.key.resource &&
        sldResources[h]==lane->request.key.resource && lane->sfx==&s_knownSfx[h] &&
        lane->sfx->inMemory && !lane->sfx->defaultSound && !lane->sfx->soundCompressionMethod &&
        lane->data && lane->sfx->soundData==lane->data && lane->sfx->soundLength==lane->length &&
        lane->length>0 && lane->rate==dma.speed && sldResourceRates[h]==dma.speed;
}
static int SLD_Alive(const SLDLane*l,int clock){return !l->finite || (clock>=l->start && (double)(clock-l->start)*l->channel.cod1Pitch<l->length);}
/* Original loaded pools:3D at0,2D at45,32maximum each;32..44 are streams.
 * OpenAL's full virtual pool uses the native maximum, not hardware Miles
 * provider availability. No stream/legacy voice slot is borrowed. */
static int SLD_Pool(const SLDLoop*r){return r->spatial?0:45;}
static int SLD_Choose(const SLDLoop*r,int clock){int i,best=-1,begin=SLD_Pool(r);
    for(i=begin;i<begin+32;i++)if(!sldLanes[i].active || !SLD_Alive(sldLanes+i,clock))return i;
    for(i=begin;i<begin+32;i++){
        const SLDLoop*a=&sldLanes[i].request,*b;uint32_t delta;
        if(a->native_channel>r->native_channel)continue;
        if(best<0){best=i;continue;}b=&sldLanes[best].request;
        if(a->key.entity!=b->key.entity){if(a->key.entity==r->key.entity){best=i;continue;}if(b->key.entity==r->key.entity)continue;}
        if(a->native_channel!=b->native_channel){if(a->native_channel<b->native_channel)best=i;continue;}
        /* Native SUB/TEST uses the wrapped difference's sign, including the
         * clock wrap boundary; avoid undefined signed C overflow. */
        delta=(uint32_t)a->end_stamp-(uint32_t)b->end_stamp;if(delta&0x80000000u)best=i;
    }return best;
}
static int SLD_Request(const SLDLoop*r){int i;
    if(!SLD_Current() || r->scene.incarnation!=sldScene.incarnation || r->scene.epoch!=sldScene.epoch ||
       r->scene.server!=sldScene.server || s_paintedtime<0 || dma.speed<=0 || !r->frame || r->frame==UINT64_MAX ||
       !r->sequence || r->sequence==UINT64_MAX || !r->key.entity_epoch || !r->key.alias_generation || !r->key.generation ||
       r->key.entity>=MAX_GENTITIES || r->key.channel<0 || r->key.channel>CHAN_ANNOUNCER ||
       !r->key.alias[0] || !memchr(r->key.alias,0,sizeof(r->key.alias)) ||
       r->key.handle<=0 || r->key.handle>=snd.s_numSfx || r->key.handle>=MAX_SFX ||
       !r->key.resource || r->key.resource!=sldResources[r->key.handle] ||
       !C1L_RangeValid(&r->range) || r->spatial>1 || r->mix_mode>2 || !C1SC_Valid(r->native_channel) ||
       r->spatial!=(unsigned)C1SC_Spatial(r->native_channel) ||
       !CQ_Finite(r->dist_min) || r->dist_min<0 || !CQ_Finite(r->dist_max) || r->dist_max<r->dist_min ||
       !CQ_Finite(r->slave_cap) || r->slave_cap<0 || (r->mix_mode!=2 && CQ_FloatBits(r->slave_cap)))return 0;
    for(i=0;i<3;i++)if(!CQ_Finite(r->origin[i]))return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && s_paintedtime<sldLanes[i].last_clock)return 0;return 1;
}
#include "snd_cod1_loaded_al.inc"
void S_Cod1LoadedClear(int all) {
    uint64_t cookies[MAX_CHANNELS];int i,previous=sldBusy;
    sldBusy=1;SLD_Bump();for(i=0;i<MAX_CHANNELS;i++)cookies[i]=sldLanes[i].playback;
    memset(sldLanes,0,sizeof(sldLanes));
    if(all){memset(&sldScene,0,sizeof(sldScene));sldEndedFrame=0;memset(sldSequence,0,sizeof(sldSequence));memset(sldShotSequence,0,sizeof(sldShotSequence));memset(sldHistory,0,sizeof(sldHistory));}
    for(i=0;i<MAX_CHANNELS;i++)if(cookies[i])ALab_LoadedRelease(i,cookies[i]);
    if(sldPendingPin.active){ALab_LoadedAbort(sldPendingPin.playback);ALab_LoadedRelease(sldPendingSlot,sldPendingPin.playback);}
    sldBusy=previous; /* in-flight pin belongs to its returning stack */
}
void S_Cod1LoadedCacheReset(void) {
    S_Cod1LoadedClear(1);memset(sldResources,0,sizeof(sldResources));memset(sldResourceRates,0,sizeof(sldResourceRates));
}
void S_Cod1LoadedLoaded(const sfx_t *sfx) {
    int i;
    if(!sfx || !sfx->inMemory || sfx->defaultSound || sfx->soundCompressionMethod ||
       !sfx->soundData || sfx->soundLength<=0 || dma.speed<=0 || sldSerial==UINT64_MAX)return;
    for(i=1;i<snd.s_numSfx && i<MAX_SFX;i++)if(sfx==&s_knownSfx[i]){
        sldResources[i]=++sldSerial;sldResourceRates[i]=dma.speed;break;
    }
}
int S_Cod1LoadedReset(const SLDScene *input) {
    SLDScene scene;uint64_t operation;void*lock=crit;
    if(!input || sldBusy || sldRevision==UINT64_MAX)return 0;scene=*input;
    if(!scene.incarnation || scene.incarnation==UINT64_MAX || !scene.epoch ||
       !scene.server || !crit || !snd.s_soundStarted || cls.state!=CA_ACTIVE ||
       scene.server!=CL_Cod1AmbientServerId() || scene.epoch!=SCV_EffectsEpoch() ||
       !CL_Cod1AmbientAuthorityReady())return 0;
    if(sldScene.incarnation && scene.server==sldScene.server && scene.incarnation<=sldScene.incarnation)return 0;
    operation=sldRevision+1;S_Cod1LoadedClear(1);
    if(sldRevision!=operation || crit!=lock || !crit || !snd.s_soundStarted || cls.state!=CA_ACTIVE || scene.server!=CL_Cod1AmbientServerId() || scene.epoch!=SCV_EffectsEpoch() || !CL_Cod1AmbientAuthorityReady())return 0;
    sldScene=scene;return 1;
}
int S_Cod1LoadedUsesSfx(const sfx_t *sfx) {
    if(sldPendingPin.active && (!sfx || sldPendingPin.sfx==sfx))return 1;
    int i;for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && (!sfx || sldLanes[i].sfx==sfx))return 1;return 0;
}
int S_Cod1LoadedInvalidate(const sfx_t *sfx) {
    int i;
    if(S_Cod1LoadedUsesSfx(sfx))return 0;
    for(i=1;i<snd.s_numSfx && i<MAX_SFX;i++)if(sfx==&s_knownSfx[i]){sldResources[i]=0;sldResourceRates[i]=0;break;}
    return 1;
}
uint64_t S_Cod1LoadedResource(int handle) {
    sfx_t *sfx;
    if(handle<=0 || handle>=snd.s_numSfx || handle>=MAX_SFX)return 0;
    sfx=&s_knownSfx[handle];
    if(!sfx->inMemory || sfx->defaultSound || sfx->soundCompressionMethod || !sfx->soundData || sfx->soundLength<=0)return 0;
    return sldResourceRates[handle]==dma.speed?sldResources[handle]:0;
}
/* The second range is another alias on the exact same PCM. No second
 * sample is registered, no pointer is retained by the playback lane. */
static int SLD_PlayLoop(const SLDLoop *input,const C1LRange *end,float fraction) {
    C1LRange second;
    SLDLoop r;SLDLane next,*old=NULL;int i,slot=-1,ok=0;unsigned g,p;uint64_t operation;
    C1LParameters parameters;
    if(!input || sldBusy || sldRevision==UINT64_MAX)return 0;r=*input;
    if(!SLD_Request(&r) || r.frame<=sldEndedFrame)return 0;
    second=end?*end:r.range;
    if(end){
        if(r.key.channel!=CHAN_WEAPON||r.native_channel!=C1SC_WEAPON||r.mix_mode!=1||
           r.range.volume_min!=r.range.volume_max||second.volume_min!=second.volume_max||
           r.range.pitch_min!=r.range.pitch_max||second.pitch_min!=r.range.pitch_min||
           second.pitch_max!=r.range.pitch_min||!C1L_RangeValid(&second)||
           !CQ_Finite(fraction)||fraction<0||fraction>1)return 0;
    }else if(fraction!=0)return 0;
    if(r.sequence<sldSequence[r.key.entity])return 0;
    for(i=0;i<MAX_CHANNELS;i++){
        if(sldLanes[i].active && !sldLanes[i].finite && sldLanes[i].request.key.entity==r.key.entity){old=sldLanes+i;if(SLD_Pool(&old->request)==SLD_Pool(&r))slot=i;break;}
    }
    if(old && (slot<0 || (SLD_KeyEqual(&old->request.key,&r.key) && old->request.native_channel!=r.native_channel)))return 0;
    memset(&next,0,sizeof(next));next.request=r;next.sfx=&s_knownSfx[r.key.handle];
    next.data=next.sfx->soundData;next.length=next.sfx->soundLength;next.rate=dma.speed;
    if(!SLD_ResourceCurrent(&next))return 0;
    if(old && (r.frame<old->request.frame || s_paintedtime<old->last_clock))return 0;
    if(old && SLD_KeyEqual(&old->request.key,&r.key)){
        if(!SLD_ResourceCurrent(old) || r.frame<old->request.frame || s_paintedtime<old->last_clock)return 0;
        /* Refresh never re-registers, restarts or redraws pitch. */
        if(!C1L_ResolveDraws(&r.range,&second,fraction,0,0,&parameters))return 0;
        next=*old;next.request=r;next.request.end_stamp=old->request.end_stamp;
        next.gain=parameters.refresh_gain;
        next.channel.master_vol=(int)(127*parameters.refresh_gain+.5f);
        next.last_clock=s_paintedtime;goto publish;
    }
    if(r.sequence==sldSequence[r.key.entity] && (old || sldHistory[r.key.entity].stopped ||
       !SLD_SameLifetime(&sldHistory[r.key.entity].key,&r.key)))return 0;
    if(r.spatial && !C1L_WithinDistance(listener_origin,r.origin,r.dist_max))return 2;
    if(sldPlaybackSerial==UINT64_MAX)return 0;
    /* Native fresh prefix stays consumed even if a later backend fails. */
    g=(unsigned)rand();p=(unsigned)rand();
    if(!C1L_ResolveDraws(&r.range,&second,fraction,g,p,&parameters))return 0;
    if(slot<0)slot=SLD_Choose(&r,s_paintedtime);if(slot<0)return 0;
    next.active=1;next.start=next.last_clock=s_paintedtime;
    next.channel.cod1Alias=qtrue;next.channel.cod1Pitch=parameters.pitch;
    next.gain=parameters.gain;
    next.channel.master_vol=(int)(127*parameters.gain+.5f);next.channel.thesfx=next.sfx;
    next.playback=++sldPlaybackSerial;
publish:
    sldBusy=1;operation=sldRevision;sldPendingPin=next;sldPendingPin.active=1;sldPendingSlot=slot;
    if(SLD_ApplyAL(slot,&next,s_paintedtime,operation) && sldRevision==operation && SLD_Current() && SLD_ResourceCurrent(&next)){
        sldLanes[slot]=next;sldSequence[r.key.entity]=r.sequence;sldHistory[r.key.entity].key=r.key;sldHistory[r.key.entity].stopped=0;ok=1;
    }
    memset(&sldPendingPin,0,sizeof(sldPendingPin));sldPendingSlot=-1;
    if(!ok && sldRevision==operation){
        if(!SLD_Current())S_Cod1LoadedClear(1);
        else if(sldLanes[slot].active && !SLD_ResourceCurrent(sldLanes+slot))SLD_Drop(slot);
    }
    sldBusy=0;return ok;
}
int S_Cod1LoadedLoop(const SLDLoop *input) {return SLD_PlayLoop(input,NULL,0);}
int S_Cod1LoadedOneShot(const SLDLoop*input){SLDLoop r;SLDLane next;C1LParameters parameters;uint64_t operation;int slot,ok=0;unsigned g,p;
    if(!input || sldBusy || sldRevision==UINT64_MAX)return 0;r=*input;
    if(!SLD_Request(&r) || r.frame<sldEndedFrame || r.sequence<=sldShotSequence[r.key.entity])return 0;
    memset(&next,0,sizeof(next));next.request=r;next.sfx=&s_knownSfx[r.key.handle];next.data=next.sfx->soundData;next.length=next.sfx->soundLength;next.rate=dma.speed;
    if(!SLD_ResourceCurrent(&next))return 0;
    if(r.spatial && !C1L_WithinDistance(listener_origin,r.origin,r.dist_max)){sldShotSequence[r.key.entity]=r.sequence;return 2;}
    if(sldPlaybackSerial==UINT64_MAX)return 0;
    g=(unsigned)rand();p=(unsigned)rand();if(!C1L_ResolveDraws(&r.range,&r.range,0,g,p,&parameters))return 0;
    slot=SLD_Choose(&r,s_paintedtime);if(slot<0)return 0;
    next.active=next.finite=1;next.start=next.last_clock=s_paintedtime;next.playback=++sldPlaybackSerial;
    next.gain=parameters.gain;
    next.channel.cod1Alias=qtrue;next.channel.cod1Pitch=parameters.pitch;next.channel.master_vol=(int)(127*parameters.gain+.5f);next.channel.thesfx=next.sfx;
    sldBusy=1;operation=sldRevision;sldPendingPin=next;sldPendingSlot=slot;
    if(SLD_ApplyAL(slot,&next,s_paintedtime,operation) && operation==sldRevision && SLD_Current() && SLD_ResourceCurrent(&next)){
        sldLanes[slot]=next;sldShotSequence[r.key.entity]=r.sequence;ok=1;
    }
    memset(&sldPendingPin,0,sizeof(sldPendingPin));sldPendingSlot=-1;
    if(!ok && operation==sldRevision && !SLD_Current())S_Cod1LoadedClear(1);
    sldBusy=0;return ok;
}
int S_Cod1LoadedOneShotStatus(const SLDScene*scene,const SLDKey*key,uint64_t sequence){int i;
    if(sldBusy || !scene || !key || !memchr(key->alias,0,sizeof(key->alias)) || !SLD_SceneCurrent() ||
       scene->incarnation!=sldScene.incarnation || scene->epoch!=sldScene.epoch || scene->server!=sldScene.server)return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && sldLanes[i].finite && sldLanes[i].request.sequence==sequence &&
       SLD_KeyEqual(&sldLanes[i].request.key,key) && SLD_ResourceCurrent(sldLanes+i)){
        if(s_paintedtime<sldLanes[i].start || s_paintedtime<sldLanes[i].last_clock)return 0;
        return SLD_Alive(sldLanes+i,s_paintedtime)?1:2;
    }
    return 0;
}
int S_Cod1LoadedStop(const SLDScene *scene,const SLDKey *key,uint64_t sequence) {
    int i;if(sldBusy || !scene || !key || !SLD_SceneCurrent() || scene->incarnation!=sldScene.incarnation ||
       scene->epoch!=sldScene.epoch || scene->server!=sldScene.server)return 0;
    if(!memchr(key->alias,0,sizeof(key->alias)))return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && sldLanes[i].request.sequence==sequence &&
       SLD_KeyEqual(&sldLanes[i].request.key,key)){int ok;sldBusy=1;if(!sldLanes[i].finite)sldHistory[key->entity].stopped=1;ok=SLD_Drop(i) && SLD_SceneCurrent();sldBusy=0;return ok;}
    return 0;
}
int S_Cod1LoadedEndFrame(const SLDScene *scene,uint64_t frame) {
    int i;if(sldBusy || !scene || !SLD_SceneCurrent() || scene->incarnation!=sldScene.incarnation || scene->epoch!=sldScene.epoch ||
       scene->server!=sldScene.server || !frame || frame==UINT64_MAX || frame<=sldEndedFrame)return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && !sldLanes[i].finite && sldLanes[i].request.frame>frame)return 0;
    sldBusy=1;for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && !sldLanes[i].finite && sldLanes[i].request.frame!=frame){if(!SLD_Drop(i)){sldBusy=0;return 0;}}
    if(!SLD_SceneCurrent()){sldBusy=0;return 0;}
    sldEndedFrame=frame;sldBusy=0;return 1;
}
int S_Cod1LoadedMasterActive(void) {
    int i;if(!SLD_Current())return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && sldLanes[i].start<=s_paintedtime && SLD_Alive(sldLanes+i,s_paintedtime) && sldLanes[i].request.mix_mode==1 && SLD_ResourceCurrent(sldLanes+i))return 1;
    return 0;
}
static int S_Cod1AliasMasterActive(void) {
#ifdef C1S_LOOP_MASTER_READER
    if(SCL_MasterActive())return 1;
#endif
    return SCV_MasterActive() || S_Cod1LoadedMasterActive();
}
void S_Cod1LoadedMix(int clock,int count) {
    int i;if(sldBusy || count<=0 || !sldScene.incarnation)return;
    if(clock<0 || clock>INT_MAX-count || !SLD_Current()){S_Cod1LoadedClear(1);return;}
    sldBusy=1;for(i=0;i<MAX_CHANNELS;i++){
        SLDLane *lane=sldLanes+i;channel_t *ch=&lane->channel;
        if(!lane->active)continue;
        if(clock<lane->last_clock || clock<lane->start || !SLD_Alive(lane,clock) || !SLD_ResourceCurrent(lane)){
            if(!SLD_Drop(i))break;continue;
        }
        SLD_Channel(lane,ch);
        if(lane->finite)S_Cod1LoadedPaintFinite(ch,lane->sfx,count,clock-lane->start);
        else S_Cod1LoadedPaint(ch,lane->sfx,count,clock-lane->start);lane->last_clock=clock+count;
    }
    sldBusy=0;
}
