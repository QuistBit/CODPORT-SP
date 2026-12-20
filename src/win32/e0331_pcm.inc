/* Opt-in private diagnostic port sink. It clocks only committed mixer PCM. */
enum { E0331_RING_FRAMES = SECONDARY_BUFFER_SIZE / 4 };
static uint16_t e0331Pcm[E0331_RING_FRAMES * 2];
static uint64_t e0331Cursor, e0331Committed, e0331Hash, e0331Nonzero;
static uint64_t e0331Phase, e0331Pulse;
static uint64_t e0331Qpc, e0331Frequency;
static int e0331Sink, e0331Painting;

static qboolean E0331PcmInit(void) {
	LARGE_INTEGER frequency, now;
	if (!QueryPerformanceFrequency(&frequency) || !QueryPerformanceCounter(&now) ||
		frequency.QuadPart <= 0 || frequency.QuadPart > 1000000000 || now.QuadPart < 0)
		return qfalse;
	memset(e0331Pcm, 0, sizeof(e0331Pcm));
	e0331Cursor = e0331Committed = e0331Phase = e0331Pulse = e0331Nonzero = 0;
	e0331Hash = UINT64_C(14695981039346656037);
	e0331Qpc = (uint64_t)now.QuadPart;
	e0331Frequency = (uint64_t)frequency.QuadPart;
	e0331Painting = 0;
	dma.channels = 2;
	dma.samplebits = 16;
	dma.speed = s_khz->integer == 44 ? 44100 : s_khz->integer == 22 ? 22050 : 11025;
	dma.samples = E0331_RING_FRAMES * 2;
	dma.submission_chunk = 1;
	dma.buffer = NULL;
	e0331Sink = 1;
	Com_Printf("[E0331 PCM] software output active rate=%d channels=2 bits=16 frames=%d\n",
		dma.speed, E0331_RING_FRAMES);
	return qtrue;
}

static int E0331PcmCursor(void) {
	LARGE_INTEGER now;
	uint64_t delta, phase, frames, available, end, frame;
	if (!QueryPerformanceCounter(&now) || (uint64_t)now.QuadPart < e0331Qpc)
		return (int)(2 * (e0331Cursor & (E0331_RING_FRAMES - 1)));
	delta = (uint64_t)now.QuadPart - e0331Qpc;
	e0331Qpc = (uint64_t)now.QuadPart;
	if (delta > e0331Frequency) delta = e0331Frequency;
	phase = e0331Phase + delta * (uint64_t)dma.speed;
	frames = phase / e0331Frequency;
	e0331Phase = phase % e0331Frequency;
	available = e0331Committed - e0331Cursor;
	if (frames > available) frames = available;
	if (frames >= E0331_RING_FRAMES) frames = E0331_RING_FRAMES - 1;
	end = e0331Cursor + frames;
	for (frame = e0331Cursor; frame < end; ++frame) {
		const uint16_t *value = e0331Pcm + 2 * (frame & (E0331_RING_FRAMES - 1));
		uint32_t stereo = (uint32_t)value[0] | ((uint32_t)value[1] << 16);
		e0331Hash = (e0331Hash ^ stereo) * UINT64_C(1099511628211);
		e0331Nonzero += stereo != 0;
	}
	e0331Cursor = end;
	if (end - e0331Pulse >= (uint64_t)(dma.speed * 5)) {
		e0331Pulse = end;
		Com_Printf("[E0331 PCM] played=%llu committed=%llu nonzero=%llu digest=%llx\n",
			(unsigned long long)end, (unsigned long long)e0331Committed,
			(unsigned long long)e0331Nonzero, (unsigned long long)e0331Hash);
	}
	return (int)(2 * (end & (E0331_RING_FRAMES - 1)));
}

static void E0331PcmBegin(void) {
	const uint64_t painted = s_paintedtime < 0 ? 0 : (uint64_t)s_paintedtime;
	uint64_t frame;
	dma.buffer = NULL;
	e0331Painting = 0;
	if (painted > e0331Cursor + E0331_RING_FRAMES) return;
	for (frame = e0331Committed; frame < painted; ++frame) {
		uint16_t *value = e0331Pcm + 2 * (frame & (E0331_RING_FRAMES - 1));
		value[0] = 0;
		value[1] = 0;
	}
	dma.buffer = (unsigned char *)e0331Pcm;
	e0331Painting = 1;
}

static void E0331PcmSubmit(void) {
	const uint64_t painted = s_paintedtime < 0 ? 0 : (uint64_t)s_paintedtime;
	if (e0331Painting && painted > e0331Committed && painted <= e0331Cursor + E0331_RING_FRAMES)
		e0331Committed = painted;
	dma.buffer = NULL;
	e0331Painting = 0;
}

static void E0331PcmShutdown(void) {
	e0331Painting = e0331Sink = 0;
	memset(&dma, 0, sizeof(dma));
}
