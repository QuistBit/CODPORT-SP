/* Persistent loaded loops. No file IO, allocation, VM call, registration or
 * foreign callback occurs between admission and the final lane publication.
 * PCM is pinned through the real cache evictor, not copied into a stream. */
typedef struct {
    int active, start, last_clock, rate;
    SLDLoop request;
    sfx_t *sfx;
    sndBuffer *data;
    int length;
    channel_t channel;
} SLDLane;
static SLDLane sldLanes[MAX_CHANNELS];
static SLDScene sldScene;
static uint64_t sldResources[MAX_SFX], sldSerial, sldEndedFrame, sldSequence[MAX_GENTITIES];
static int sldResourceRates[MAX_SFX];
static struct {SLDKey key;int stopped;} sldHistory[MAX_GENTITIES];

static int SLD_SceneCurrent(void) {
    return sldScene.incarnation && sldScene.epoch && crit && snd.s_soundStarted &&
        cls.state == CA_ACTIVE &&
        sldScene.server == CL_Cod1AmbientServerId() &&
        sldScene.epoch == SCV_EffectsEpoch() && CL_Cod1AmbientAuthorityReady();
}
static int SLD_Current(void) {return SLD_SceneCurrent() && !snd.s_soundMute && !ALab_Active();}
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
void S_Cod1LoadedClear(int all) {
    memset(sldLanes,0,sizeof(sldLanes));
    if(all){memset(&sldScene,0,sizeof(sldScene));sldEndedFrame=0;memset(sldSequence,0,sizeof(sldSequence));memset(sldHistory,0,sizeof(sldHistory));}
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
    SLDScene scene;
    if(!input)return 0;scene=*input;
    if(!scene.incarnation || scene.incarnation==UINT64_MAX || !scene.epoch ||
       !scene.server || !crit || !snd.s_soundStarted || cls.state!=CA_ACTIVE ||
       scene.server!=CL_Cod1AmbientServerId() || scene.epoch!=SCV_EffectsEpoch() ||
       !CL_Cod1AmbientAuthorityReady())return 0;
    if(sldScene.incarnation && scene.server==sldScene.server && scene.incarnation<=sldScene.incarnation)return 0;
    S_Cod1LoadedClear(1);sldScene=scene;return 1;
}
int S_Cod1LoadedUsesSfx(const sfx_t *sfx) {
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
int S_Cod1LoadedLoop(const SLDLoop *input) {
    SLDLoop r;SLDLane next,*old=NULL;int i,slot=-1;unsigned g,p;
    C1LParameters parameters;
    if(!input)return 0;r=*input;
    if(!SLD_Current() || r.scene.incarnation!=sldScene.incarnation || r.scene.epoch!=sldScene.epoch ||
       r.scene.server!=sldScene.server || s_paintedtime<0 || dma.speed<=0 ||
       !r.frame || r.frame==UINT64_MAX || r.frame<=sldEndedFrame ||
       !r.sequence || r.sequence==UINT64_MAX || !r.key.entity_epoch || !r.key.alias_generation || !r.key.generation ||
       r.key.entity>=MAX_GENTITIES || r.key.channel<0 || r.key.channel>CHAN_ANNOUNCER ||
       !r.key.alias[0] || !memchr(r.key.alias,0,sizeof(r.key.alias)) ||
       r.key.handle<=0 || r.key.handle>=snd.s_numSfx || r.key.handle>=MAX_SFX ||
       !r.key.resource || r.key.resource!=sldResources[r.key.handle] ||
       !C1L_RangeValid(&r.range) || r.spatial>1 || r.mix_mode>2 ||
       !CQ_Finite(r.dist_min) || r.dist_min<0 || !CQ_Finite(r.dist_max) || r.dist_max<r.dist_min ||
       !CQ_Finite(r.slave_cap) || r.slave_cap<0 || (r.mix_mode!=2 && CQ_FloatBits(r.slave_cap)))return 0;
    for(i=0;i<3;i++)if(!CQ_Finite(r.origin[i]))return 0;
    if(r.sequence<sldSequence[r.key.entity])return 0;
    for(i=0;i<MAX_CHANNELS;i++){
        if(sldLanes[i].active && sldLanes[i].request.key.entity==r.key.entity){old=sldLanes+i;slot=i;break;}
        if(!sldLanes[i].active && slot<0)slot=i;
    }
    memset(&next,0,sizeof(next));next.request=r;next.sfx=&s_knownSfx[r.key.handle];
    next.data=next.sfx->soundData;next.length=next.sfx->soundLength;next.rate=dma.speed;
    if(!SLD_ResourceCurrent(&next))return 0;
    if(old && (r.frame<old->request.frame || s_paintedtime<old->last_clock))return 0;
    if(old && SLD_KeyEqual(&old->request.key,&r.key)){
        if(!SLD_ResourceCurrent(old) || r.frame<old->request.frame || s_paintedtime<old->last_clock)return 0;
        /* Refresh never re-registers, restarts or redraws pitch. */
        old->request=r;old->channel.master_vol=(int)(127*(float)((double)r.range.volume_min*(double).8f)+.5f);
        old->last_clock=s_paintedtime;sldSequence[r.key.entity]=r.sequence;
        sldHistory[r.key.entity].key=r.key;sldHistory[r.key.entity].stopped=0;return 1;
    }
    if(slot<0)return 0;
    if(r.sequence==sldSequence[r.key.entity] && (old || sldHistory[r.key.entity].stopped ||
       !SLD_SameLifetime(&sldHistory[r.key.entity].key,&r.key)))return 0;
    if(r.spatial && !C1L_WithinDistance(listener_origin,r.origin,r.dist_max))return 2;
    /* No callback or allocation from here through publication. Preserve the
     * existing engine CRT draw stream; draws occur only on a fresh lane. */
    g=(unsigned)rand();p=(unsigned)rand();
    if(!C1L_ResolveDraws(&r.range,&r.range,0,g,p,&parameters))return 0;
    next.active=1;next.start=next.last_clock=s_paintedtime;
    next.channel.cod1Alias=qtrue;next.channel.cod1Pitch=parameters.pitch;
    next.channel.master_vol=(int)(127*parameters.gain+.5f);next.channel.thesfx=next.sfx;
    sldLanes[slot]=next;sldSequence[r.key.entity]=r.sequence;
    sldHistory[r.key.entity].key=r.key;sldHistory[r.key.entity].stopped=0;return 1;
}
int S_Cod1LoadedStop(const SLDScene *scene,const SLDKey *key,uint64_t sequence) {
    int i;if(!scene || !key || !SLD_SceneCurrent() || scene->incarnation!=sldScene.incarnation ||
       scene->epoch!=sldScene.epoch || scene->server!=sldScene.server)return 0;
    if(!memchr(key->alias,0,sizeof(key->alias)))return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && sldLanes[i].request.sequence==sequence &&
       SLD_KeyEqual(&sldLanes[i].request.key,key)){sldHistory[key->entity].stopped=1;memset(sldLanes+i,0,sizeof(sldLanes[i]));return 1;}
    return 0;
}
int S_Cod1LoadedEndFrame(const SLDScene *scene,uint64_t frame) {
    int i;if(!scene || !SLD_SceneCurrent() || scene->incarnation!=sldScene.incarnation || scene->epoch!=sldScene.epoch ||
       scene->server!=sldScene.server || !frame || frame==UINT64_MAX || frame<=sldEndedFrame)return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && sldLanes[i].request.frame>frame)return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && sldLanes[i].request.frame!=frame)memset(sldLanes+i,0,sizeof(sldLanes[i]));
    sldEndedFrame=frame;return 1;
}
int S_Cod1LoadedMasterActive(void) {
    int i;if(!SLD_Current())return 0;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && sldLanes[i].start<=s_paintedtime && sldLanes[i].request.mix_mode==1 && SLD_ResourceCurrent(sldLanes+i))return 1;
    return 0;
}
static int S_Cod1AliasMasterActive(void) {return SCV_MasterActive() || S_Cod1LoadedMasterActive();}
void S_Cod1LoadedMix(int clock,int count) {
    int i;if(count<=0 || !sldScene.incarnation)return;
    if(clock<0 || clock>INT_MAX-count || !SLD_Current()){S_Cod1LoadedClear(1);return;}
    for(i=0;i<MAX_CHANNELS;i++){
        SLDLane *lane=sldLanes+i;channel_t *ch=&lane->channel;SLDLoop *r=&lane->request;
        if(!lane->active)continue;
        if(clock<lane->last_clock || clock<lane->start || !SLD_ResourceCurrent(lane)){
            memset(lane,0,sizeof(*lane));continue;
        }
        if(r->spatial)S_Cod1SpatializeSlave(r->origin,ch->master_vol,&ch->leftvol,&ch->rightvol,
            r->dist_min,r->dist_max,r->mix_mode==2?r->slave_cap:-1);
        else{
            int volume=ch->master_vol;
            if(r->mix_mode==2 && S_Cod1AliasMasterActive() && r->slave_cap<(float)volume/127)volume=(int)(127*r->slave_cap);
            ch->leftvol=ch->rightvol=volume;
        }
        S_Cod1LoadedPaint(ch,lane->sfx,count,clock-lane->start);lane->last_clock=clock+count;
    }
}
