/* Existing sound critical section owns all calls. No resource lease is inferred
 * from a backend success: scene/resource/operation are checked again afterward. */
static void SLD_Bump(void){if(sldRevision!=UINT64_MAX)++sldRevision;}
static int SLD_Drop(int slot){uint64_t cookie=sldLanes[slot].playback,operation;
    memset(sldLanes+slot,0,sizeof(sldLanes[slot]));SLD_Bump();operation=sldRevision;
    if(cookie)ALab_LoadedRelease(slot,cookie);return operation==sldRevision && SLD_SceneCurrent();
}
static void SLD_Channel(const SLDLane *lane,channel_t *ch){const SLDLoop*r=&lane->request;
    if(r->spatial)S_Cod1SpatializeSlave(r->origin,ch->master_vol,&ch->leftvol,&ch->rightvol,r->dist_min,r->dist_max,r->mix_mode==2?r->slave_cap:-1);
    else{int v=ch->master_vol;if(r->mix_mode==2 && S_Cod1AliasMasterActive() && r->slave_cap<(float)v/127)v=(int)(127*r->slave_cap);ch->leftvol=ch->rightvol=v;}
}
typedef struct {uint64_t operation;int clock,rate,mute,master;float volume,fade;void*lock;vec3_t listener;} SLDALLease;
static int SLD_ALCurrent(const SLDALLease*l,const SLDLane*lane){
    return l->operation==sldRevision && sldRevision!=UINT64_MAX && sldBusy && SLD_Current() &&
        lane->request.scene.incarnation==sldScene.incarnation && lane->request.scene.epoch==sldScene.epoch && lane->request.scene.server==sldScene.server &&
        SLD_ResourceCurrent(lane) && l->clock==s_paintedtime && l->rate==dma.speed && l->lock==crit &&
        l->volume==s_volume->value && l->fade==snd.volCurrent && l->mute==s_mute->integer && l->master==SCV_MasterActive() &&
        !memcmp(l->listener,listener_origin,sizeof(l->listener)) && ALab_Active() && ALab_LoadedReady(l->rate);
}
static int SLD_ApplyAL(int slot,const SLDLane*lane,int clock,uint64_t operation){
    SLDALLease lease;channel_t ch=lane->channel;short*pcm=NULL;const sndBuffer*part;int copied=0,prepared=0,ok=0,relative=!lane->request.spatial,wet;
    float gain;double offset;
    if(!ALab_Active())return operation==sldRevision && SLD_Current() && SLD_ResourceCurrent(lane);
    if(!ALab_LoadedReady(dma.speed) || clock<lane->start || lane->length>INT_MAX/2)return 0;
    lease.operation=operation;lease.clock=s_paintedtime;lease.rate=dma.speed;lease.lock=crit;lease.volume=s_volume->value;lease.fade=snd.volCurrent;lease.mute=s_mute->integer;lease.master=SCV_MasterActive();memcpy(lease.listener,listener_origin,sizeof(lease.listener));
    SLD_Channel(lane,&ch);gain=relative?(float)ch.leftvol/256*1.41421356f:(float)(ch.leftvol+ch.rightvol)/256*.70710678f;
    gain*=lease.mute?0:lease.volume*lease.fade;if(!CQ_Finite(gain))return 0;if(gain<0)gain=0;if(gain>4)gain=4;
    wet=lane->request.key.channel!=CHAN_LOCAL && lane->request.key.channel!=CHAN_LOCAL_SOUND && lane->request.key.channel!=CHAN_ANNOUNCER;
    if(lane->finite && ALab_LoadedStatus(slot,lane->playback,lane->request.key.resource)==ALAB_LOADED_COMPLETE)return 0;
    if(ALab_LoadedPlaying(slot,lane->playback,lane->request.key.resource)){
        if(!SLD_ALCurrent(&lease,lane))return 0;
        ok=ALab_LoadedUpdate(slot,lane->playback,lane->request.key.resource,lane->request.origin,relative,wet,gain,ch.cod1Pitch);
        return ok && SLD_ALCurrent(&lease,lane);
    }
    if(!SLD_ALCurrent(&lease,lane))return 0;
    ALab_LoadedRelease(slot,lane->playback); /* only an absent/stopped SAME physical owner */
    if(!SLD_ALCurrent(&lease,lane))return 0;
    pcm=(short*)malloc((size_t)lane->length*sizeof(short));if(!pcm)return 0;
    for(part=lane->data;part && copied<lane->length;part=part->next){int n=lane->length-copied;if(n>SND_CHUNK_SIZE)n=SND_CHUNK_SIZE;memcpy(pcm+copied,part->sndChunk,(size_t)n*sizeof(short));copied+=n;}
    if(copied!=lane->length)goto done;
    offset=(double)(clock-lane->start)*ch.cod1Pitch;if(!lane->finite)offset=fmod(offset,(double)lane->length);
    prepared=lane->finite?ALab_LoadedPrepareOneShot(slot,lane->playback,lane->request.key.resource,pcm,lane->length,lane->rate,lane->request.origin,relative,wet,gain,ch.cod1Pitch,offset):
        ALab_LoadedPrepare(slot,lane->playback,lane->request.key.resource,pcm,lane->length,lane->rate,lane->request.origin,relative,wet,gain,ch.cod1Pitch,offset);
    if(!prepared || !SLD_ALCurrent(&lease,lane))goto done;
    ok=ALab_LoadedCommit(slot,lane->playback);
    if(!SLD_ALCurrent(&lease,lane))ok=0;
done:
    free(pcm);
    if(!ok){ALab_LoadedAbort(lane->playback);if(prepared)ALab_LoadedRelease(slot,lane->playback);}
    return ok;
}
int S_Cod1LoadedALRender(int clock){int i,ok=1;
    if(!sldScene.incarnation)return 1;if(sldBusy)return 0;
    if(!SLD_Current()){S_Cod1LoadedClear(1);return 1;}
    sldBusy=1;
    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active){
        SLDLane lane=sldLanes[i];uint64_t operation=sldRevision;
        if(clock<lane.start || !SLD_Alive(&lane,clock) || !SLD_ResourceCurrent(&lane)){if(!SLD_Drop(i)){ok=0;break;}continue;}
        sldPendingPin=lane;sldPendingSlot=i;
        ok=SLD_ApplyAL(i,&lane,clock,operation);
        memset(&sldPendingPin,0,sizeof(sldPendingPin));sldPendingSlot=-1;
        if(!ok || operation!=sldRevision){ok=0;break;}
    }
    sldBusy=0;return ok;
}
