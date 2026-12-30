/* Private to g_main.c. G_RunFrameOwner must remain file-local. */
static void G_RunFrameOwner(int,gentity_t *);
typedef struct {
    M47Identity id;
    uint64_t stamp;
    int aiHandle,aiMod,phase;
} M47Turn;
static M47Turn m47;
static int M47InFrame(int cursor){
    return g_linkSliceRunning && g_linkReadPhysical && !g_scriptSliceEntered &&
           g_frameSliceStage==G_FRAME_ENTITIES && g_frameSliceCursor==cursor &&
           g_frameSliceTime==level.time && !level.spawning && !level.restarted &&
           g_gametype.integer==GT_SINGLE_PLAYER && g_cod1AI.handle>=0 &&
           g_cod1AI.integer==1;
}
/* Replacement for just G_Cod1EntityFrameSlot(i,G_RunFrameOwner) in the loop. */
static int M47Slot(int cursor){
    int ok;
    if(m47.phase && m47.stamp==g_linkReadPhysical){
        m47.phase=0; /* cancel a nested read, preserve the normal scheduler */
    }else{
        memset(&m47,0,sizeof(m47));
        if(g_frameSliceEntity<0 && M47InFrame(cursor) &&
           M47Identify(cursor,-1,&m47.id)){
            m47.stamp=g_linkReadPhysical;
            m47.aiHandle=g_cod1AI.handle;m47.aiMod=g_cod1AI.modificationCount;
            m47.phase=1;
        }
    }
    ok=G_Cod1EntityFrameSlot(cursor,G_RunFrameOwner);
    memset(&m47,0,sizeof(m47));
    return ok;
}
static int M47Check(const gentity_t *e){
    M47Identity fresh;
    int slot=g_frameSliceEntity,cursor=g_frameSliceCursor;
    return (unsigned)slot<MAX_GENTITIES && e==g_entities+slot &&
           (unsigned)cursor==m47.id.outer.slot && (unsigned)slot==m47.id.subject.slot &&
           M47InFrame(cursor) && m47.stamp==g_linkReadPhysical &&
           g_cod1AI.handle==m47.aiHandle && g_cod1AI.modificationCount==m47.aiMod &&
           G_Cod1LinkReadStamp(&m47.id.subject)==m47.stamp &&
           M47Identify(cursor,slot,&fresh) && !memcmp(&fresh,&m47.id,sizeof(fresh));
}
/* Immediately after g_frameSliceEntity=slot and before G_RunFrameEntity. */
static void M47Enter(const gentity_t *e){
    if(m47.phase==1 && M47Check(e))m47.phase=2;
    else m47.phase=0;
}
/* Only at the normal terminal call, after script and before the legacy timer.
 * 0 refused, 1 direct, 2 direct parent. No grant to modify the entity. */
static int M47Take(const gentity_t *e){
    if(m47.phase!=2)return 0;
    m47.phase=0;
    if(!M47Check(e))return 0;
    return m47.id.outer.slot==m47.id.subject.slot?1:2;
}
