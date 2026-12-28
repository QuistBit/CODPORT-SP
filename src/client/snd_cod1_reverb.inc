/* Map-scoped software path for the native reverb command. All mutations
 * run under the existing sound critical section. Neither streams nor
 * loaded voices own the room, its controller or its remaining tail. */
#include "../game/bg_cod1_script_reverb.h"

#if defined(_MSC_VER) && defined(_M_IX86)
#include "snd_cod1_software_rooms.h"

static struct {
    C1SWCore core;
    C1SWRoom rooms[26];
    uint64_t epoch;
    uint32_t server, now;
    float level[3];
    int paused;
    int mono[PAINTBUFFER_SIZE], stereo[2 * PAINTBUFFER_SIZE];
} sReverb;

static void S_Cod1ReverbDrop(void) {
    free(sReverb.core.data);
    memset(&sReverb, 0, sizeof(sReverb));
}

void S_Cod1ReverbReset(void) {
    void *lock = crit;
    if (lock) Sys_EnterCriticalSection(lock);
    if (lock == crit) S_Cod1ReverbDrop();
    if (lock) Sys_LeaveCriticalSection(lock);
}

static int S_Cod1ReverbScene(uint64_t epoch, uint32_t server) {
    return crit && snd.s_soundStarted && cls.state == CA_ACTIVE && dma.speed > 0 &&
           !ALab_Active() && epoch && server && CL_Cod1AmbientAuthorityReady() &&
           server == CL_Cod1AmbientServerId() && epoch == SCV_EffectsEpoch();
}

static int S_Cod1ReverbCurrent(void) {
    if (!sReverb.core.data) return 0;
    if (sReverb.core.rate == (unsigned)dma.speed &&
        S_Cod1ReverbScene(sReverb.epoch, sReverb.server)) return 1;
    S_Cod1ReverbDrop();
    return 0;
}

void S_Cod1SetReverb(const cod1ReverbRequest_t *input) {
    cod1ReverbRequest_t q;
    float level[3] = {0};
    uint32_t now, server;
    void *lock = crit;
    int room, current;
    if (!input || !lock) return;
    q = *input;
    if (!q.epoch || !memchr(q.room, 0, sizeof(q.room)) || !isfinite(q.wet) || q.milliseconds < 0)
        return;
    room = C1SW_RoomIndex(q.room);
    Sys_EnterCriticalSection(lock);
    server = CL_Cod1AmbientServerId();
    if (lock != crit || !S_Cod1ReverbScene(q.epoch, server)) goto done;
    current = S_Cod1ReverbCurrent();
    if (current) memcpy(level, sReverb.level, sizeof(level));
    if (!C1SW_Set(level, q.wet, q.milliseconds)) goto done;
    if (!current) {
        /* Lite launches with the user's installation in fs_cdpath.
         * A direct installation can instead use fs_basepath. */
        if (!C1SW_LoadRooms(Cvar_VariableString("fs_cdpath"), sReverb.rooms) &&
            !C1SW_LoadRooms(Cvar_VariableString("fs_basepath"), sReverb.rooms)) {
            Com_Printf("Sound: no matching installed software room data, keeping dry mix\n");
            goto done;
        }
    }
    now = (uint32_t)Sys_Milliseconds();
    if (lock != crit || !S_Cod1ReverbScene(q.epoch, server) || memcmp(&q, input, sizeof(q))) goto done;
    if (!current) {
        if (!C1SW_Init(&sReverb.core, dma.speed, 64)) goto done;
        sReverb.epoch = q.epoch;
        sReverb.server = server;
        sReverb.now = now;
        sReverb.core.wet = 1.f;
        C1SW_Room(&sReverb.core, sReverb.rooms, 0, now);
    }
    memcpy(sReverb.level, level, sizeof(level));
    C1SW_Room(&sReverb.core, sReverb.rooms + room, room, now);
done:
    Sys_LeaveCriticalSection(lock);
}

static void S_Cod1ReverbFrame(unsigned now) {
    uint32_t elapsed;
    int delta;
    if (!S_Cod1ReverbCurrent()) return;
    elapsed = now - sReverb.now;
    sReverb.now = now;
    sReverb.paused = cl_paused && cl_paused->integer;
    if (sReverb.paused) return;
    memcpy(&delta, &elapsed, 4);
    if (!C1SW_Step(sReverb.level, delta)) S_Cod1ReverbDrop();
}

/* Use the existing spatial distance and slave cap before panning or
 * integer quantization. No second alias selection, random draw or cursor. */
static float SR_Gain(float raw, const float *origin, float range, float cap, int master) {
    if (origin && range > 0.f) {
        vec3_t delta;
        float distance;
        VectorSubtract(origin, listener_origin, delta);
        distance = VectorLength(delta) - range * .064f;
        if (distance >= range) return 0.f;
        if (distance > 0.f) raw *= 1.f - distance / range;
    }
    if (master && cap >= 0.f && raw > cap) raw = cap;
    return raw;
}

static int SR_Level(float volume, float gain) {
    int send;
    if (!C1SW_Level(volume, sReverb.core.wet, sReverb.level[0], gain, &send)) return 0;
    return send;
}

static void SR_Add(int i, int sample, int send) {
    uint32_t value = (uint32_t)sReverb.mono[i] + (uint32_t)sample * (uint32_t)send;
    memcpy(sReverb.mono + i, &value, 4);
}

/* Mirror the loaded one-shot float phase and the loop double phase.
 * Wet reads the sample at that phase, before the dry interpolation. */
static int SR_Loaded(const sfx_t *sfx, float pitch, int offset, int count, int loop, int send) {
    const sndBuffer *chunk;
    int base = 0, i, length;
    float finitePhase;
    double loopPhase;
    if (!sfx || !send || !sfx->inMemory || sfx->soundCompressionMethod || offset < 0 ||
        !isfinite(pitch) || pitch <= 0 || !sfx->soundData || sfx->soundLength <= 0) return 0;
    chunk = sfx->soundData;
    length = sfx->soundLength;
    finitePhase = S_Cod1AliasSourcePosition(offset, pitch);
    loopPhase = loop ? fmod((double)offset * pitch, (double)length) : 0;
    for (i = 0; i < count; ++i) {
        int index;
        if (!loop && (double)finitePhase >= length) break;
        index = loop ? (int)loopPhase : (int)finitePhase;
        if (index < base) {
            chunk = sfx->soundData;
            base = 0;
        }
        while (index - base >= SND_CHUNK_SIZE) {
            chunk = chunk->next;
            if (!chunk) return i != 0;
            base += SND_CHUNK_SIZE;
        }
        SR_Add(i, chunk->sndChunk[index - base], send);
        if (loop) {
            loopPhase += pitch;
            if (loopPhase >= length) loopPhase = fmod(loopPhase, (double)length);
        } else finitePhase += pitch;
    }
    return i != 0;
}

static int SR_Channel(int channel) {
    return channel != CHAN_LOCAL && channel != CHAN_LOCAL_SOUND && channel != CHAN_ANNOUNCER;
}

static int SR_Aliases(int clock, int count, float volume) {
    int i, sent = 0;
#ifdef SND_COD1_LOADED_OWNER_H
    int master = S_Cod1AliasMasterActive();
#else
    int master = SCV_MasterActive();
#endif
    for (i = 0; i < MAX_CHANNELS; ++i) {
        const channel_t *ch = s_channels + i;
        const float *origin = NULL;
        float gain, range;
        if (!ch->cod1Alias || !ch->thesfx || !SR_Channel(ch->entchannel) ||
            ch->startSample == START_SAMPLE_IMMEDIATE || ch->startSample < 0 || ch->startSample > clock)
            continue;
        if (ch->entnum != listener_number) {
            if (ch->fixed_origin) origin = ch->origin;
            else if (ch->entnum >= 0 && ch->entnum < MAX_GENTITIES) origin = snd.entityPositions[ch->entnum];
            else continue;
        }
        range = S_Cod1AliasRtcwRange(ch->cod1DistMin, ch->cod1DistMax, SOUND_RANGE_DEFAULT);
        gain = SR_Gain(sReverbAliasGain[i], origin, range, ch->cod1SlaveCap, master);
        sent |= SR_Loaded(ch->thesfx, ch->cod1Pitch, clock - ch->startSample, count, 0,
                          SR_Level(volume, gain));
    }
    for (i = 0; i < snd.numLoopSounds; ++i) {
        const loopSound_t *loop = snd.loopSounds + i;
        float raw, gain;
        if (loop->cod1SlaveCap < 0 || !loop->sfx || loop->sfx->soundLength <= 0) continue;
        raw = snd.volCurrent > 0 ? (float)loop->vol / (255 * snd.volCurrent) : 0;
        gain = SR_Gain(raw, loop->origin, loop->range, loop->cod1SlaveCap, master);
        sent |= SR_Loaded(loop->sfx, 1, clock % loop->sfx->soundLength, count, 1, SR_Level(volume, gain));
    }
#ifdef SND_COD1_LOADED_OWNER_H
    if (sldBusy || !SLD_Current()) return sent;
    for (i = 0; i < MAX_CHANNELS; ++i) {
        const SLDLane *lane = sldLanes + i;
        const SLDLoop *r = &lane->request;
        float gain, range;
        if (!lane->active || lane->last_clock != clock + count || clock < lane->start ||
            !SR_Channel(r->key.channel) || !SLD_Alive(lane, clock) || !SLD_ResourceCurrent(lane))
            continue;
        range = S_Cod1AliasRtcwRange(r->dist_min, r->dist_max, SOUND_RANGE_DEFAULT);
        gain = SR_Gain(lane->gain, r->spatial ? r->origin : NULL, range,
                       r->mix_mode == 2 ? r->slave_cap : -1.f, master);
        sent |= SR_Loaded(lane->sfx, lane->channel.cod1Pitch, clock - lane->start, count,
                          !lane->finite, SR_Level(volume, gain));
    }
#endif
    return sent;
}

/* The raw queue has already performed source-rate conversion. Only owned
 * mono script voices and loop streams supply the unpanned sample here.
 * Music, loose streams, narration in the menu and stereo beds stay dry. */
static int SR_Streams(int clock, int count, float volume) {
    int slot, sent = 0, limit = MAX_STREAMING_SOUNDS;
#ifdef SND_COD1_VOICE_POOL_H
    static int64_t wet[PAINTBUFFER_SIZE];
    if (count < 1 || count > PAINTBUFFER_SIZE) return 0;
    for (slot = 0; slot < count; ++slot) wet[slot] = sReverb.mono[slot];
    limit += S_Cod1VoiceMixerUpper();
#endif
    for (slot = 1; slot < limit; ++slot) {
        int i = slot, voice, available;
        const streamingSound_t *ss;
        const portable_samplepair_t *samples;
#ifdef SND_COD1_VOICE_POOL_H
        voice = slot >= MAX_STREAMING_SOUNDS;
        if (voice) {
            const SCVOutput *out;
            i = slot - MAX_STREAMING_SOUNDS + 1;
            out = S_Cod1VoiceMixerAt(i);
            if (!out || !SCV_SourceActive(scvTracks + i)) continue;
            ss = &out->stream;
            samples = out->raw;
            available = out->end;
        } else
#else
        voice = SCV_Reserved(i);
#endif
        {
            ss = streamingSounds + i;
            samples = s_rawsamples[i];
            available = s_rawend[i];
        }
        const Cod1SoundPacket *p;
        const float *origin;
        int n, j, send, master = 0;
        float raw, range, cap = -1.f;
        if (available <= clock || ss->kill || ss->info.channels != 1) continue;
        if (voice) {
            const SCVTrack *t = scvTracks + i;
            p = &t->request.packet.sound;
            if (scvBusy || scvModule != sReverb.server || t->request.incarnation != scvIncarnation ||
                !t->primed || t->file != ss->file || t->outputRate != dma.speed) continue;
            origin = SCV_Origin(t);
            raw = p->gain;
            if (t->request.mix_mode == 2) {
                cap = t->request.slave_cap * C1S_ALIAS_GAIN;
                master = SCV_MasterActive();
            }
        } else if (SCL_Reserved(i)) {
            const SCLTrack *t = sclTracks + i;
            p = &t->request.packet.sound;
            if (sclBusy || sclServer != sReverb.server || t->request.incarnation != sclIncarnation ||
                !t->begun || t->file != ss->file || t->outputRate != dma.speed) continue;
            origin = p->origin;
            raw = t->gain;
        } else continue;
        if (p->epoch != sReverb.epoch) continue;
        range = S_Cod1AliasRtcwRange(p->dist_min, p->dist_max, SOUND_RANGE_DEFAULT);
        send = SR_Level(volume, SR_Gain(raw, origin, range, cap, master));
        if (!send) continue;
        n = available - clock;
        if (n > MAX_RAW_SAMPLES) continue;
        if (n > count) n = count;
        for (j = 0; j < n; ++j) {
            int sample = samples[(clock + j) & (MAX_RAW_SAMPLES - 1)].left >> 8;
#ifdef SND_COD1_VOICE_POOL_H
            wet[j] += (int64_t)sample * send;
#else
            SR_Add(j, sample, send);
#endif
        }
        sent = 1;
    }
#ifdef SND_COD1_VOICE_POOL_H
    if (sent) for (slot = 0; slot < count; ++slot) sReverb.mono[slot] = SCV_Narrow(wet[slot]);
#endif
    return sent;
}

void S_Cod1ReverbMix(portable_samplepair_t *out, int clock, int count) {
    C1SWCore *s = &sReverb.core;
    int i, offset, sent = 0;
    float volume;
    if (!S_Cod1ReverbCurrent() || sReverb.paused || snd.s_soundMute ||
        !out || clock < 0 || count < 1 || count > PAINTBUFFER_SIZE || clock > INT_MAX - count) return;
    volume = s_mute->value ? 0.f : s_volume->value * snd.volCurrent;
    memset(sReverb.mono, 0, count * sizeof(int));
    if (sReverb.level[0] > .0001f && volume > 0.f) {
        sent = SR_Aliases(clock, count, volume);
        sent |= SR_Streams(clock, count, volume);
    }
    if (!S_Cod1ReverbCurrent()) return;
    if (sent) C1SW_Arm(s, sReverb.now);
    if (!s->active) return;
    memset(sReverb.stereo, 0, 2 * count * sizeof(int));
    for (offset = 0; offset < count; offset += 64) {
        int n = count - offset;
        if (n > 64) n = 64;
        C1SW_Before(s, sReverb.now, n);
        if (!s->active) return;
        if (sent) C1SW_Send(s, sReverb.mono + offset, n, sReverb.now);
        C1SW_Process(s, sReverb.stereo + 2 * offset, n);
    }
    if (volume <= 0.f) return;
    /* The software bus produces Q11. The DMA transfer expects Q8. */
    for (i = 0; i < count; ++i) {
        out[i].left = (int32_t)((uint32_t)out[i].left + (uint32_t)(sReverb.stereo[2*i] >> 3));
        out[i].right = (int32_t)((uint32_t)out[i].right + (uint32_t)(sReverb.stereo[2*i+1] >> 3));
    }
}
#else
/* The restored software mixer requires x86 MSVC's current x87 environment. */
void S_Cod1ReverbReset(void) {}
void S_Cod1SetReverb(const cod1ReverbRequest_t *input) {
    (void)input;
    Com_Printf("Sound: software reverb requires x86 MSVC\n");
}
static void S_Cod1ReverbFrame(unsigned now) { (void)now; }
void S_Cod1ReverbMix(portable_samplepair_t *out, int clock, int count) {
    (void)out; (void)clock; (void)count;
}
#endif
