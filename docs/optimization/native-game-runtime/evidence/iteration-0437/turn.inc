/* One serial for the duration of a GAME slice. ENGINE independently checks
 * the actual VM and work generation at the DObj boundary. This serial
 * never authorizes VM dispatch, clock advancement or resource acquisition. */
static uint64_t g_linkReadCounter,g_linkReadPhysical;
static GscEntityRef g_linkTailOwner;
static int g_linkTailClient=-1,g_linkSliceRunning;
uint64_t G_Cod1LinkReadStamp(const GscEntityRef *child) {
    if (!child || !g_linkReadPhysical || !g_linkSliceRunning || g_scriptSliceEntered ||
        level.time!=g_frameSliceTime || level.restarted || level.spawning ||
        g_gametype.integer!=GT_SINGLE_PLAYER || !G_Cod1EntitySameAllocation(child))
        return 0;
    if (g_frameSliceStage==G_FRAME_ENTITIES && child->slot>=MAX_CLIENTS &&
        g_frameSliceEntity==(int)child->slot && g_linkTailClient<0)
        return g_linkReadPhysical;
    if (g_frameSliceStage==G_FRAME_TAIL && g_frameSliceEntity<0 &&
        child->slot<MAX_CLIENTS && (int)child->slot<level.maxclients &&
        g_linkTailClient==(int)child->slot && level.clients &&
        child->epoch==g_linkTailOwner.epoch && child->generation==g_linkTailOwner.generation &&
        child->slot==g_linkTailOwner.slot &&
        g_entities[child->slot].client==level.clients+child->slot)
        return g_linkReadPhysical;
    return 0;
}
