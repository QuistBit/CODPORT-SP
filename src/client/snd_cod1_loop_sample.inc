/* Loaded spatial auto/voice loops and weapon master pairs. Callers own
 * the sound critical section and the outer SCL operation. File registration
 * and backend calls can retire the current scene. Keep a copied wire/key
 * pair per live entity. Sequence is the transport revision, not the sound
 * generation: an updated origin must retain the current playback cursor. */
typedef struct {
    C1LPacket accepted;
    SLDKey key;
    uint64_t frame;
} SCLSample;
static SCLSample sclSamples[MAX_GENTITIES];
static SLDScene sclSampleScene;

static void SCL_SampleClear(void) {
    memset(sclSamples, 0, sizeof(sclSamples));
    memset(&sclSampleScene, 0, sizeof(sclSampleScene));
    S_Cod1LoadedClear(1);
}
static int SCL_SampleEnd(SCLLease *l, uint64_t frame) {
    int i;
    if (!sclSampleScene.incarnation) return 1;
    if (!S_Cod1LoadedEndFrame(&sclSampleScene, frame) || !SCL_Current(l)) return 0;
    for (i = 0; i < MAX_GENTITIES; ++i) {
        SCLSample *b = sclSamples + i;
        if (b->frame && b->frame != frame) memset(b, 0, sizeof(*b));
    }
    return 1;
}
static int SCL_SampleStop(SCLLease *l, const C1LPacket *p) {
    unsigned i = p->sound.entity;
    SCLSample *b = sclSamples + i;
    if (p->sound.sequence != sclLastSequence[i]) return 0;
    if (sclDeferredFrame[i] && !memcmp(p, sclDeferred+i, sizeof(*p))) {
        sclDeferredFrame[i] = 0;
        return 1;
    }
    if (!b->frame || memcmp(p, &b->accepted, sizeof(*p)) ||
        !S_Cod1LoadedStop(&sclSampleScene, &b->key, p->sound.sequence) ||
        !SCL_Current(l)) return 0;
    memset(b, 0, sizeof(*b));
    return 1;
}
static int SLD_PlayLoop(const SLDLoop*,const C1LRange*,float);
static int SCL_SampleUpdate(SCLLease *l, const cod1LoopStreamRequest *r) {
    const C1LPacket *p = &r->packet;
    unsigned i = p->sound.entity;
    SCLSample *b = sclSamples + i;
    uint64_t seq = p->sound.sequence;
    SLDLoop a;
    C1LRange second;
    int h,paired=p->native_parameters==C1L_BLEND;
    if (!C1L_IsSample(p) || (paired ? p->sound.channel!=2u : (p->sound.channel && p->sound.channel!=3u)) ||
        seq == UINT64_MAX || seq < sclLastSequence[i] ||
        !memchr(p->sound.path, 0, MAX_QPATH) ||
        (b->frame && r->frame < b->frame)) return 0;
    if (seq == sclLastSequence[i] &&
        !(b->frame && !memcmp(p, &b->accepted, sizeof(*p))) &&
        !(sclDeferredFrame[i] && !memcmp(p, sclDeferred+i, sizeof(*p)))) return 0;
    /* Dispatch tests distance before a lookup, a new draw or a load.
     * With no refresh the old resident voice retires at EndFrame. */
    if (!C1L_WithinDistance(l->listener, p->sound.origin, p->sound.dist_max)) {
        sclDeferred[i] = *p;
        sclDeferredFrame[i] = r->frame;
        sclLastSequence[i] = seq;
        return C1L_OUT_OF_RANGE;
    }
    if (!sclSampleScene.incarnation) {
        SLDScene scene = {r->incarnation, p->sound.epoch, l->server};
        if (!S_Cod1LoadedReset(&scene) || !SCL_Current(l)) return 0;
        sclSampleScene = scene;
    }
    if (sclSampleScene.incarnation != r->incarnation ||
        sclSampleScene.epoch != p->sound.epoch ||
        sclSampleScene.server != l->server || s_paintedtime < 0) return 0;
    memset(&a, 0, sizeof(a));
    a.scene = sclSampleScene;
    a.sequence = seq;
    a.frame = r->frame;
    a.key.entity_epoch = p->entity_epoch;
    a.key.entity = i;
    a.key.generation = p->generation;
    a.key.channel = paired ? CHAN_WEAPON : (p->sound.channel==3 ? CHAN_VOICE : CHAN_AUTO);
    /* The alias table lives for the authenticated map effects epoch. */
    a.key.alias_generation = p->sound.epoch;
    strcpy(a.key.alias, p->alias);
    if (b->frame && SCL_SameOwner(&b->accepted, p) && b->accepted.sound.channel==p->sound.channel &&
        !strcmp(b->accepted.alias, p->alias) &&
        !strcmp(b->accepted.sound.path, p->sound.path)) {
        h = b->key.handle;
        if (!b->key.resource || S_Cod1LoadedResource(h) != b->key.resource) return 0;
    } else {
        h = S_RegisterSound(p->sound.path, qfalse);
        if (!SCL_Current(l) || h <= 0 || h >= snd.s_numSfx || h >= MAX_SFX) return 0;
    }
    a.key.handle = h;
    a.key.resource = S_Cod1LoadedResource(h);
    if (!a.key.resource || Q_stricmp(s_knownSfx[h].soundName, p->sound.path)) return 0;
    a.native_channel = paired ? C1SC_WEAPON : (p->sound.channel==3 ? C1SC_VOICE : C1SC_AUTO);
    a.spatial = 1;
    if(paired){
        a.mix_mode=1;
        C1L_BlendRanges(&p->blend,&a.range,&second);
    }else{
        a.range = p->range;
        if(p->native_parameters==C1L_SAMPLE_MASTER)a.mix_mode=1;
        if(p->native_parameters==C1L_SAMPLE_SLAVE)a.mix_mode=2;
    }
    a.dist_min = p->sound.dist_min;
    a.dist_max = p->sound.dist_max;
    memcpy(a.origin, p->sound.origin, sizeof(a.origin));
    /* Scheduling clock for the port's resident pool. Refresh preserves the
     * original stamp. No end event or duration is forwarded to the script. */
    a.end_stamp = (int32_t)(uint32_t)(((uint64_t)s_paintedtime +
        (unsigned)s_knownSfx[h].soundLength) * 1000 / (unsigned)dma.speed);
    if ((paired ? SLD_PlayLoop(&a,&second,p->blend.fraction) : S_Cod1LoadedLoop(&a))!=1 ||
        !SCL_Current(l)) return 0;
    b->key = a.key;
    b->accepted = *p;
    b->frame = r->frame;
    sclLastSequence[i] = seq;
    sclDeferredFrame[i] = 0;
    return C1L_PLAYING;
}
