/* Read the actual appended ring entries once per owner generation and format. */
static void QA_RecordPublishedGeometry(const cod1TurretActorSubmission_t *shot) {
    typedef struct {unsigned lo,hi,generation;int model,version,form;} seen_t;
    static seen_t seen[2][MAX_GENTITIES];
    static FILE *file;
    static int initialized;
    seen_t key,*last;unsigned index,match=0,compact=0,expanded=0,entity=0;
    int owner=shot->state.ownerNum,portal=!!tr.viewParms.isPortal;
    if(!initialized) {
        const char *name=getenv("CODPORT_COMPACT_ORDINARY");initialized=1;
        if(name&&*name)file=fopen(name,"wb");
        if(file)fputs("owner,epochLo,epochHi,generation,model,version,serverTick,refdefTime,portal,surfaces,queueIdentity,queueEntity,compact,expanded\n",file);
    }
    if(!file||owner<0||owner>=MAX_GENTITIES)return;
    key.lo=shot->state.epochLo;key.hi=shot->state.epochHi;key.generation=shot->state.generation;
    key.model=shot->state.hModel;key.version=shot->state.version;key.form=!!shot->compact;
    last=&seen[portal][owner];if(!memcmp(last,&key,sizeof(key)))return;*last=key;
    for(index=0;index<shot->surfaces;index++) {
        const drawSurf_t *queued=tr.refdef.drawSurfs+((tr.refdef.numDrawSurfs-shot->surfaces+index)&DRAWSURF_MASK);
        const surfaceType_t *expected=shot->compact?&shot->compact[index].surfaceType:&shot->geometry[index].surfaceType;
        match+=queued->surface==expected;
        entity+=((queued->sort>>QSORT_ENTITYNUM_SHIFT)&(MAX_GENTITIES-1))==(unsigned)tr.currentEntityNum;
        compact+=*queued->surface==SF_COD1_ACTOR_GEOMETRY;expanded+=*queued->surface==SF_TRIANGLES;
    }
    fprintf(file,"%d,%u,%u,%u,%d,%d,%d,%d,%d,%u,%u,%u,%u,%u\n",owner,key.lo,key.hi,key.generation,
            key.model,key.version,shot->state.sampleTick,tr.refdef.time,portal,shot->surfaces,match,entity,compact,expanded);
    fflush(file);
}
