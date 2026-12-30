#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
static void G_RunFrameOwner(int slot,gentity_t *ent) {
    g_frameSliceEntity=slot;
    G_RunFrameEntity(slot,ent);
    g_frameSliceEntity=-1;
}
#endif
