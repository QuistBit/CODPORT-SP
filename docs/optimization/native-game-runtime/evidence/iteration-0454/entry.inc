#if defined(GAMEDLL) && defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(cod1BoundRunning){cod1BoundNested=1;return C1LC_INTERRUPTED;}
    if(pmove && pmove->ps && BG_Cod1LinkBound(pmove->ps->cod1LinkMode)){
        int result;
        cod1BoundRunning=1;cod1BoundNested=0;
        result=G_Cod1LinkCommand(pmove);
        cod1BoundRunning=0;
        return cod1BoundNested?C1LC_INTERRUPTED:result;
    }
#endif
