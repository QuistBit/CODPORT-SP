/* Loaded PCM loop kernel. The caller owns the playback cursor and alias
 * lifetime; this function neither registers a resource nor draws random values.
 * Fractional interpolation wraps to the FIRST real sample at EOF, including
 * across sndBuffer chunks. This is the port PCM model, not Miles parity.
 * Current legacy alias loops retain their existing unit pitch/global cursor.
 */
static void S_PaintChannelFrom16Cod1Loop(channel_t *ch, const sfx_t *sc,
                                       int count, int sampleOffset, int bufferOffset) {
    portable_samplepair_t *out = &paintbuffer[bufferOffset];
    sndBuffer *chunk = sc->soundData;
    int base = 0, i, left = ch->leftvol * snd_vol, right = ch->rightvol * snd_vol;
    double position;
    if (!chunk || sc->soundLength <= 0 || sampleOffset < 0 ||
        !isfinite(ch->cod1Pitch) || ch->cod1Pitch <= 0) return;
    /* Preserve the existing integer mixer for the live legacy adapter. No
     * interpolation or floating-point work per sample at unit pitch. */
    if (ch->cod1Pitch == 1.0f) {
        int cursor = sampleOffset % sc->soundLength, painted = 0;
        while (painted < count) {
            int n = sc->soundLength - cursor;
            if (n > count - painted) n = count - painted;
            S_PaintChannelFrom16(ch, sc, n, cursor, bufferOffset + painted);
            painted += n;
            cursor = 0;
        }
        return;
    }
    position = fmod((double)sampleOffset * ch->cod1Pitch, (double)sc->soundLength);
    for (i = 0; i < count; ++i) {
        int index = (int)position, offset, value;
        short a, b;
        if (index < base) { chunk = sc->soundData; base = 0; }
        while (index >= base + SND_CHUNK_SIZE) {
            chunk = chunk->next;
            base += SND_CHUNK_SIZE;
        }
        offset = index - base;
        a = chunk->sndChunk[offset];
        if (index + 1 == sc->soundLength) b = sc->soundData->sndChunk[0];
        else if (offset + 1 < SND_CHUNK_SIZE) b = chunk->sndChunk[offset + 1];
        else b = chunk->next->sndChunk[0];
        value = S_Cod1AliasLerp16(a, b, (float)(position - index));
        out[i].left += (value * left) >> 8;
        out[i].right += (value * right) >> 8;
        position += ch->cod1Pitch;
        if (position >= sc->soundLength) position = fmod(position, (double)sc->soundLength);
    }
}
