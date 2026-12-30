    if(input->kind==GSC_PLAYER_SHELLSHOCK||input->kind==GSC_PLAYER_STOP_SHELLSHOCK||
       input->kind==GSC_PLAYER_SET_NORMAL_HEALTH||input->kind==GSC_PLAYER_GET_NORMAL_HEALTH){
        int mapped,ok;
        PlayerEffectCall call={current,lease};
        if(PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
           PlayerNormalHealthBorrowed(error,size))return 0;
        mapped=GscMapPlayerSessionTake(input,output,current,lease,cod1EntityEpoch,level.time);
        if(mapped<0)return 0;
        if(input->kind==GSC_PLAYER_SET_NORMAL_HEALTH||input->kind==GSC_PLAYER_GET_NORMAL_HEALTH)
            return PlayerNormalHealthInvoke(input,output,error,size,current,lease,mapped);
        if(!PlayerNativePlayer(&input->player))return 0;
        cod1PlayerNativeBusy=1;cod1PlayerNativeCancelled=0;
        ok=G_Cod1PlayerShellshock(input,output,error,size,PlayerEffectCurrent,&call);
        cod1PlayerNativeBusy=0;
        return ok&&!cod1PlayerNativeCancelled;
    }
