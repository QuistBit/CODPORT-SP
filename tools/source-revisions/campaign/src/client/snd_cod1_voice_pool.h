#ifndef SND_COD1_VOICE_POOL_H
#define SND_COD1_VOICE_POOL_H
/* Keep the original music, ambient, loop and legacy stream indices.
 * The campaign admits 32 live Actors plus 128 independent automatic
 * events. This is a mixer resource bound, not a limit on entity IDs. */
enum { SCV_LEGACY=12, SCV_AUTO=128, SCV_CAPACITY=32+SCV_AUTO };
#ifndef __cplusplus
#include <stdint.h>
typedef struct { int64_t left,right; } SCVSum;
static inline int SCV_Narrow(int64_t v){
    return v>INT32_MAX?INT32_MAX:v<INT32_MIN?INT32_MIN:(int)v;
}
static inline void SCV_Mix(SCVSum *s,portable_samplepair_t pcm,portable_samplepair_t volume){
    s->left+=((int64_t)pcm.left*volume.left)>>8;
    s->right+=((int64_t)pcm.right*volume.right)>>8;
}
typedef struct {
    streamingSound_t stream;
    portable_samplepair_t volume;
    int end;
    portable_samplepair_t raw[MAX_RAW_SAMPLES];
} SCVOutput;
int S_Cod1VoiceMixerUpper(void);
const SCVOutput *S_Cod1VoiceMixerAt(int index);
#endif
#endif
