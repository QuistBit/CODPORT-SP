/* Compile the exact diagnostic sink against a deterministic QPC and mixer DMA
 * boundary so that underrun, wrap, and ring ownership can be checked directly. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef int qboolean;
enum { qfalse, qtrue, SECONDARY_BUFFER_SIZE = 0x10000 };
typedef struct { int64_t QuadPart; } LARGE_INTEGER;
static int64_t clock_us, frequency = 1000000;
static int QueryPerformanceFrequency(LARGE_INTEGER *out) { out->QuadPart=frequency; return 1; }
static int QueryPerformanceCounter(LARGE_INTEGER *out) { out->QuadPart=clock_us; return 1; }
#define Com_Printf(...) ((void)0)

static struct {
    int channels, samplebits, speed, samples, submission_chunk;
    unsigned char *buffer;
} dma;
static struct { int integer; } setting = {22}, *s_khz = &setting;
static int s_paintedtime;
#include "e0331_pcm.inc"

int main(void) {
    uint64_t expected;
    frequency=0;
    assert(!E0331PcmInit() && !e0331Sink);
    frequency=1000000;
    assert(E0331PcmInit() && dma.samples==32768 && dma.speed==22050);
    clock_us=1000000;
    assert(E0331PcmCursor()==0 && e0331Hash==UINT64_C(14695981039346656037));
    E0331PcmBegin();
    assert(dma.buffer);
    e0331Pcm[0]=0x1234;
    e0331Pcm[1]=0xABCD;
    s_paintedtime=1;
    assert(E0331PcmCursor()==0); /* Producer did not submit the staged frame. */
    E0331PcmSubmit();
    assert(!dma.buffer && e0331Committed==1);
    clock_us+=100;
    expected=(UINT64_C(14695981039346656037)^0xABCD1234u)*UINT64_C(1099511628211);
    assert(E0331PcmCursor()==2 && e0331Hash==expected && e0331Nonzero==1);
    clock_us+=2000000;
    assert(E0331PcmCursor()==2); /* No additional real frame was submitted. */
    s_paintedtime=E0331_RING_FRAMES;
    E0331PcmBegin();
    assert(dma.buffer);
    e0331Pcm[E0331_RING_FRAMES*2-2]=2;
    e0331Pcm[0]=3; /* First frame after wrap; already-consumed slot. */
    s_paintedtime=E0331_RING_FRAMES+1;
    E0331PcmSubmit();
    clock_us+=1000000;
    assert(E0331PcmCursor()==0 && e0331Cursor==E0331_RING_FRAMES && e0331Nonzero==2);
    clock_us-=1;
    assert(E0331PcmCursor()==0); /* Backward QPC cannot consume. */
    clock_us+=100;
    assert(E0331PcmCursor()==2 && e0331Nonzero==3);
    s_paintedtime=E0331_RING_FRAMES*3;
    E0331PcmBegin();
    assert(!dma.buffer);
    E0331PcmSubmit();
    assert(e0331Committed==E0331_RING_FRAMES+1);
    E0331PcmShutdown();
    assert(!e0331Sink && !dma.buffer && dma.samples==0);
    puts("PASS staged/committed PCM, empty clock, digest, one-ring wrap, retirement");
    return 0;
}
