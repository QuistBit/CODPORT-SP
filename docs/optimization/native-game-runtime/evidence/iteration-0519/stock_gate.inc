    if(input->kind==GSC_PLAYER_GIVE_MAX_AMMO){
        int route;
        if(PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
           PlayerNormalHealthBorrowed(error,size))return 0;
        route=GscMapPlayerSessionTake(input,output,current,lease,cod1EntityEpoch,level.time);
        if(route<0)return 0;
        if(route)return PlayerMapStockInvoke(input,output,error,size,current,lease);
        return PlayerMaxAmmoInvoke(input,output,error,size,current,lease);
    }
