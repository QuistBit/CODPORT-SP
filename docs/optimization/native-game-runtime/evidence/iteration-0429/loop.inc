#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
            if (!G_Cod1EntityFrameSlot(i,G_RunFrameOwner) ||
                g_frameSliceStage!=G_FRAME_ENTITIES || g_frameSliceTime!=levelTime ||
                g_frameSliceCursor!=i) {
                G_Error("GAME entity dispatch lost its frame or allocation");
                return COD1_FRAME_MORE;
            }
#else
            G_RunFrameEntity(i,ent);
#endif
