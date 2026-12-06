/* Actual mixer functions, actual snd_local.h layouts, synthetic signed PCM.
 * No game or original Miles mixer is substituted by this component. */
#include "snd_local.h"
#include "snd_cod1_alias.h"
#include <assert.h>
#include <float.h>
#include <limits.h>
#include <stdio.h>

portable_samplepair_t paintbuffer[PAINTBUFFER_SIZE];
static portable_samplepair_t expected[PAINTBUFFER_SIZE];
static int snd_vol = 173;
snd_t snd;
channel_t loop_channels[MAX_CHANNELS];
int numLoopChannels;
static int milliseconds = 10;
int Sys_Milliseconds(void) { return milliseconds++; }
static void S_SpatializeOrigin(vec3_t origin, int master, int *l, int *r, float range) {
    (void)origin; (void)range; *l = master; *r = master / 2;
}
static float S_Cod1SlaveScale(const vec3_t origin, float range, float gain, float cap) {
    (void)origin; (void)range; (void)gain; (void)cap; return 1;
}
#include "loaded_loop_production.inc"

static sndBuffer chunks[3];
static short samples[3 * SND_CHUNK_SIZE];
static int cases;
static void clear(void) {
    int i;
    for (i = 0; i < PAINTBUFFER_SIZE; ++i) {
        paintbuffer[i].left = expected[i].left = 17;
        paintbuffer[i].right = expected[i].right = -29;
    }
}
static void unit_control(channel_t *ch, sfx_t *s, int n, int cursor, int output) {
    int done = 0;
    cursor %= s->soundLength;
    while (done < n) {
        int k = s->soundLength - cursor;
        if (k > n - done) k = n - done;
        S_PaintChannelFrom16(ch, s, k, cursor, output + done);
        done += k; cursor = 0;
    }
}
static void check(channel_t *ch, sfx_t *s, int n, int cursor, int output) {
    int i;
    clear();
    if (ch->cod1Pitch == 1) {
        /* Control is the unchanged production integer painter with its
         * pre-change logical EOF segmentation, not an approximate oracle. */
        unit_control(ch, s, n, cursor, output);
        memcpy(expected, paintbuffer, sizeof(expected));
        for (i = 0; i < PAINTBUFFER_SIZE; ++i) { paintbuffer[i].left = 17; paintbuffer[i].right = -29; }
    } else {
        for (i = 0; i < n; ++i) {
            double p = fmod(((double)cursor + i) * ch->cod1Pitch, (double)s->soundLength);
            int a = (int)p, b = (a + 1) % s->soundLength;
            int value = (int)((1 - (float)(p-a)) * samples[a] + (float)(p-a) * samples[b]);
            expected[output+i].left += (value * ch->leftvol * snd_vol) >> 8;
            expected[output+i].right += (value * ch->rightvol * snd_vol) >> 8;
        }
    }
    S_PaintChannelFrom16Cod1Loop(ch, s, n, cursor, output);
    assert(!memcmp(expected, paintbuffer, sizeof(expected)));
    ++cases;
}
int main(void) {
    int i, j, k;
    int lengths[] = {1, 2, 5, SND_CHUNK_SIZE-1, SND_CHUNK_SIZE, SND_CHUNK_SIZE+1, 2*SND_CHUNK_SIZE+3};
    int offsets[] = {0, 1, 1023, 1024, 1025, 6001};
    float pitches[] = {.25f, .5f, 1, 1.5f, 2, 4, .7f};
    channel_t ch;
    sfx_t s;
    memset(&ch, 0, sizeof(ch)); memset(&s, 0, sizeof(s));
    ch.leftvol = 239; ch.rightvol = 37;
    for (i = 0; i < 3*SND_CHUNK_SIZE; ++i) {
        samples[i] = (short)((i * 331) % 65536 - 32768);
        chunks[i / SND_CHUNK_SIZE].sndChunk[i % SND_CHUNK_SIZE] = samples[i];
    }
    for (i = 0; i < 2; ++i) chunks[i].next = chunks+i+1;
    s.soundData = chunks;
    for (i = 0; i < sizeof(lengths)/sizeof(lengths[0]); ++i) {
        s.soundLength = lengths[i];
        for (j = 0; j < sizeof(pitches)/sizeof(pitches[0]); ++j) {
            ch.cod1Pitch = pitches[j];
            for (k = 0; k < sizeof(offsets)/sizeof(offsets[0]); ++k) check(&ch, &s, PAINTBUFFER_SIZE-9, offsets[k], 4);
            check(&ch, &s, 1, s.soundLength-1, PAINTBUFFER_SIZE-1);
            /* Independent block sizes keep the same caller-owned phase. */
            clear(); S_PaintChannelFrom16Cod1Loop(&ch, &s, 113, 51, 0);
            S_PaintChannelFrom16Cod1Loop(&ch, &s, 217, 164, 113);
            memcpy(expected, paintbuffer, sizeof(expected));
            for (k = 0; k < PAINTBUFFER_SIZE; ++k) { paintbuffer[k].left = 17; paintbuffer[k].right = -29; }
            S_PaintChannelFrom16Cod1Loop(&ch, &s, 330, 51, 0);
            assert(!memcmp(expected, paintbuffer, sizeof(expected))); ++cases;
        }
    }
    s.soundLength = 5; ch.cod1Pitch = .5f; check(&ch, &s, 40, INT_MAX-4, 3);
    /* A one-shot still holds its LAST sample at a fractional EOF; only the
     * new loop kernel interpolates toward the first sample. */
    clear(); S_PaintChannelFrom16Cod1(&ch, &s, 1, 9, 0);
    assert(paintbuffer[0].left == 17 + ((samples[4] * ch.leftvol * snd_vol) >> 8));
    memcpy(expected, paintbuffer, sizeof(expected));
    paintbuffer[0].left=17; paintbuffer[0].right=-29;
    S_PaintChannelFrom16Cod1Loop(&ch, &s, 1, 9, 0);
    assert(memcmp(expected,paintbuffer,sizeof(expected))); ++cases;
    /* Reject invalid pitch/empty input without writing even one sample. */
    { float bad[] = {0, -1, NAN, INFINITY};
      for (i = 0; i < 4; ++i) { clear(); ch.cod1Pitch = bad[i]; S_PaintChannelFrom16Cod1Loop(&ch, &s, 17, 0, 0); assert(!memcmp(expected,paintbuffer,sizeof(expected))); ++cases; }
    }
    ch.cod1Pitch = 1; clear(); S_PaintChannelFrom16Cod1Loop(&ch,&s,0,0,0); assert(!memcmp(expected,paintbuffer,sizeof(expected))); ++cases;
    s.soundLength = 0; S_PaintChannelFrom16Cod1Loop(&ch,&s,10,0,0); assert(!memcmp(expected,paintbuffer,sizeof(expected))); ++cases;
    s.soundLength = 5; S_PaintChannelFrom16Cod1Loop(&ch,&s,10,-1,0); assert(!memcmp(expected,paintbuffer,sizeof(expected))); ++cases;
    s.soundData = NULL; S_PaintChannelFrom16Cod1Loop(&ch,&s,10,0,0); assert(!memcmp(expected,paintbuffer,sizeof(expected))); ++cases;
    /* Actual producer must clear the marker when the loop slot is reused
     * by an ordinary sound. Spatialization is an authored external leaf. */
    s.soundData=chunks; snd.numLoopSounds=1; snd.volCurrent=1;
    snd.loopSounds[0].sfx=&s; snd.loopSounds[0].range=1250; snd.loopSounds[0].vol=255;
    snd.loopSounds[0].cod1SlaveCap=.75f; S_AddLoopSounds();
    assert(numLoopChannels==1 && loop_channels[0].cod1Alias && loop_channels[0].cod1Pitch==1); ++cases;
    snd.loopSounds[0].cod1SlaveCap=-1; loop_channels[0].cod1Pitch=4; S_AddLoopSounds();
    assert(numLoopChannels==1 && !loop_channels[0].cod1Alias && loop_channels[0].cod1Pitch==1); ++cases;
    printf("PASS %d loaded PCM loop cases; actual integer control and producer\n", cases);
    return 0;
}
