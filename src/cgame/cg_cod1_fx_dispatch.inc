/* c1t and c1l are each shared by two private protocols. Test exact arity
 * before choosing a consumer. It must still validate its own copied command
 * and lease. A malformed message is never retried as another event. */
static int CG_Cod1FxDispatch(const char *cmd,cod1DebugTextClientLease_t *text,
    cod1DebugLineClientLease_t *line) {
    int count;
    if(!strcmp(cmd,COD1_TAG_FX_COMMAND)) {
        count=trap_Argc();
        if(count==COD1_TAG_FX_ARGC || count==COD1_TAG_POSE_ARGC)
            CG_Cod1TagFxCommand();
        else if(count==COD1_DEBUG_TEXT_ARGC && CCT_Current(text))
            CG_Cod1DebugTextCommand();
        return 1;
    }
    if(!strcmp(cmd,COD1_LOOP_FX_COMMAND)) {
        count=trap_Argc();
        if(count==COD1_LOOP_FX_ARGC)CG_Cod1LoopFxCommand();
        else if(count==COD1_DEBUG_LINE_ARGC && CCDL_Current(line))
            CG_Cod1DebugLineCommand();
        return 1;
    }
    return 0;
}
