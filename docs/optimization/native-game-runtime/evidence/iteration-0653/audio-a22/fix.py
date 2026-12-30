"""Pure E0626 DMA repaint fix. Return changed files only, no source writes."""
import hashlib
PINS={
    "client/snd_dma.c": "99e5c016d9cbd1f6c18ed5cc0464c2588577fe33ee4252f28f561b29773b386c",
    "client/snd_mix.c": "cb101d7c9b99aae876d192a7ec35831fcd7f30089f6563dbb117ef8299a122a5",
    "client/snd_cod1_loaded_owner.inc": "cf272c4b692a407e8489e8cd6c5d69ee7946c8d11318dc1f21bc4cb9c391b3f2"
}

OUTPUTS={
    "client/snd_dma.c": "1081612d069040c296a5a1cf326e9132ee00a00e18c07316906379903665de67",
    "client/snd_cod1_loaded_owner.inc": "7f9539a894611d51c34c75ef09390ddb2396e4760816b9f762986802dc17dcb0",
    "client/snd_mix.c": "a7befe92762856ddf0abb9dec34340310a29e3200ce385998d78e5c3fa523d2f"
}

def transform(files):
    changes={}
    def change(name,before,after):
        name='client/'+name
        original=files[name]
        if hashlib.sha256(original).hexdigest()!=PINS[name]:
            raise ValueError('wrong E0626 input '+name)
        source=changes.get(name,original)
        newline='\r\n' if b'\r\n' in original else '\n'
        before,after=(s.replace('\n',newline).encode('ascii') for s in (before,after))
        if source.count(before)!=1:
            raise ValueError('unmatched anchor in '+name)
        changes[name]=source.replace(before,after)

    change('snd_dma.c','static int SCL_Reserved(int index);',
           '''static int SCL_Reserved(int index);
static void SLD_PaintChannels(int endtime, int previousDevice, int previousPaint);''')
    change('snd_dma.c','void S_Update_Mix( void ) {\n\tunsigned endtime;',
           'void S_Update_Mix( void ) {\n\tunsigned endtime;\n\tint previousDevice, previousPaint;')
    change('snd_dma.c','\tS_GetSoundtime();',
           '\tpreviousDevice = s_soundtime;\n\tpreviousPaint = s_paintedtime;\n\tS_GetSoundtime();')
    change('snd_dma.c','\tS_PaintChannels( endtime );',
           '\tSLD_PaintChannels( endtime, previousDevice, previousPaint );')
    change('snd_cod1_loaded_owner.inc','void S_Cod1LoadedMix(int clock,int count) {',
           '''/* The DMA writer repaints unplayed samples starting at device + preStep.
 * Only this synchronous, bounded pass can revisit the previous paint cursor.
 * Standalone calls, backward device time and the AL clock remain strict. */
static struct { int previous, next, end, device; uint64_t revision; } sldPaint;
static void SLD_PaintChannels(int endtime, int previousDevice, int previousPaint) {
    int capacity = dma.channels > 0 ? dma.samples / dma.channels : 0;
    int prior = previousPaint;
    if (sldEmpty.revision == sldRevision && sldEmpty.device == previousDevice &&
        sldEmpty.cursor == previousPaint && sldEmpty.prior > previousPaint)
        prior = sldEmpty.prior;
    sldEmpty.revision = 0;
    sldPaint.revision = 0;
    if (sldScene.incarnation && sldRevision != UINT64_MAX && !sldBusy &&
        !ALab_MonotonicClock() && !ALab_Active() &&
        previousDevice >= 0 && previousPaint >= previousDevice &&
        previousPaint - previousDevice <= capacity && s_soundtime >= previousDevice &&
        s_soundtime - previousDevice <= capacity && s_paintedtime >= s_soundtime &&
        endtime > s_paintedtime && endtime - s_soundtime <= capacity) {
        sldPaint.previous = previousPaint;
        sldPaint.next = s_paintedtime;
        sldPaint.end = endtime;
        sldPaint.device = s_soundtime;
        sldPaint.revision = sldRevision;
    }
    /* No block will run. Mirror a zero-length repaint only for the
     * exact live loops at the previous cursor, never for finite lanes. */
    if (endtime >= s_soundtime && endtime <= s_paintedtime &&
        s_paintedtime < prior && previousDevice >= 0 && previousPaint >= previousDevice &&
        s_soundtime >= previousDevice && s_paintedtime >= s_soundtime &&
        prior - previousDevice <= capacity &&
        !sldBusy && sldRevision != UINT64_MAX && sldScene.incarnation &&
        !ALab_MonotonicClock() && !ALab_Active() && SLD_Current()) {
        int i;
        sldEmpty.device = s_soundtime;
        sldEmpty.cursor = s_paintedtime;
        sldEmpty.prior = prior;
        sldEmpty.revision = sldRevision;
        for (i = 0; i < MAX_CHANNELS; ++i) {
            SLDLane *lane = sldLanes + i;
            if (lane->active && !lane->finite && lane->last_clock == previousPaint &&
                SLD_ResourceCurrent(lane))
                lane->last_clock = s_paintedtime;
        }
    }
    S_PaintChannels(endtime);
    sldPaint.revision = 0;
}
void S_Cod1LoadedMix(int clock,int count) {
    int previous = -1;''')
    change('snd_cod1_loaded_owner.inc',
           '''    sldBusy=1;for(i=0;i<MAX_CHANNELS;i++){
        SLDLane *lane=sldLanes+i;channel_t *ch=&lane->channel;
        if(!lane->active)continue;
        if(clock<lane->last_clock || clock<lane->start || !SLD_Alive(lane,clock) || !SLD_ResourceCurrent(lane)){''',
           '''    if (sldPaint.revision == sldRevision && sldPaint.device == s_soundtime &&
        clock == s_paintedtime && clock == sldPaint.next && clock + count <= sldPaint.end) {
        previous = sldPaint.previous;
        sldPaint.next = sldPaint.previous = clock + count;
    } else sldPaint.revision = 0;
    sldBusy=1;for(i=0;i<MAX_CHANNELS;i++){
        SLDLane *lane=sldLanes+i;channel_t *ch=&lane->channel;
        if(!lane->active)continue;
        if(((clock<lane->last_clock || clock<lane->start) &&
            (lane->finite || previous<0 || lane->last_clock!=previous)) ||
           !SLD_Alive(lane,clock) || !SLD_ResourceCurrent(lane)){''')
    change('snd_cod1_loaded_owner.inc',
           '''            if(!SLD_Drop(i))break;continue;
        }
        SLD_Channel(lane,ch);''',
           '''            if(!SLD_Drop(i))break;
            /* An exact local release advances the revision. Keep a valid
             * pass for other lanes across the following workspace split. */
            if (previous >= 0 && sldRevision == sldPaint.revision + 1)
                sldPaint.revision = sldRevision;
            continue;
        }
        SLD_Channel(lane,ch);''')
    change('snd_mix.c','    S_PaintChannelFrom16Cod1Loop(channel,sfx,count,cursor,0);',
           '''    /* A DMA repaint can straddle the original start of this loop.
     * Leave the preceding part of the shared paint buffer untouched. */
    if (cursor < 0) {
        if (count > 0 && cursor > -count)
            S_PaintChannelFrom16Cod1Loop(channel,sfx,count+cursor,0,-cursor);
        return;
    }
    S_PaintChannelFrom16Cod1Loop(channel,sfx,count,cursor,0);''')
    change('snd_cod1_loaded_owner.inc','static int SLD_Request(const SLDLoop*r){int i;',
           '''/* A zero-work DMA pass may rewind the logical cursor for loops
 * while a finite (or no longer current) neighbour remains at the old end.
 * The exception is for renewals only. No finite cursor or shared clock moves. */
static struct { int device, cursor, prior; uint64_t revision; } sldEmpty;
static int SLD_Request(const SLDLoop*r,int loop){
    int i, renewal=0;''')
    change('snd_cod1_loaded_owner.inc',
           '    for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active && s_paintedtime<sldLanes[i].last_clock)return 0;return 1;',
           '''    for(i=0;i<MAX_CHANNELS;i++){
        const SLDLane *other=sldLanes+i;
        if(!other->active || s_paintedtime>=other->last_clock)continue;
        if(!loop || sldEmpty.revision!=sldRevision || sldEmpty.cursor!=s_paintedtime ||
           sldEmpty.device!=s_soundtime || other->last_clock!=sldEmpty.prior ||
           (!other->finite && SLD_ResourceCurrent(other)) ||
           ALab_MonotonicClock() || ALab_Active())return 0;
        renewal=1;
    }
    if(!renewal)return 1;
    for(i=0;i<MAX_CHANNELS;i++){
        const SLDLane *lane=sldLanes+i;
        if(lane->active && !lane->finite && lane->last_clock<=s_paintedtime &&
           SLD_KeyEqual(&lane->request.key,&r->key) && SLD_ResourceCurrent(lane))return 1;
    }
    return 0;''')
    change('snd_cod1_loaded_owner.inc','!SLD_Request(&r) || r.frame<=sldEndedFrame',
           '!SLD_Request(&r,1) || r.frame<=sldEndedFrame')
    change('snd_cod1_loaded_owner.inc','!SLD_Request(&r) || r.frame<sldEndedFrame',
           '!SLD_Request(&r,0) || r.frame<sldEndedFrame')

    if {k:hashlib.sha256(v).hexdigest() for k,v in changes.items()}!=OUTPUTS:
        raise ValueError('unexpected changed files')
    return changes

if __name__=='__main__':
    from pathlib import Path
    import sys
    root=Path(sys.argv[1])
    transform({k:(root/k).read_bytes() for k in PINS})
    for k,h in OUTPUTS.items():
        print(h,k)
