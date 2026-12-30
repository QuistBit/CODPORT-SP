    rowChecks=entries=starts=stops=signals=wakes=postSteps=0;
    memset(&gameRecord,0,sizeof(gameRecord));
    if(scenario>=4)CHECK(gsc_session_select_r237_frame_buckets(session,error,sizeof(error)));
    strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){"
        "t=spawn(\"script_model\",(1,2,3));t setmodel(\"xmodel/c47\");"
        "t.animtree=#animtree;t.player_anim=%player_landing_roll;b=%parachute_idleA;"
        "t useAnimTree(t.animtree);"
        "t animscripted(\"scriptedanimdone\",(4,5,6),(0,90,0),t.player_anim);");
    if(scenario%4==1)strcat(source,"t waittillmatch(\"scriptedanimdone\",\"end\");");
    else strcat(source,"t waittillmatch(\"scriptedanimdone\",\"detach player\");");
    if(scenario%4==0)strcat(source,"t delete();u=spawn(\"script_model\",(2,3,4));"
        "u setmodel(\"xmodel/crate_misc1\");wait 0.05;u delete();}");
    else if(scenario%4==2)strcat(source,"t stopanimscripted();wait 0.05;t delete();}");
    else if(scenario%4==3)strcat(source,"t setmodel(\"xmodel/crate_misc1\");"
        "t waittillmatch(\"scriptedanimdone\",\"end\");wait 0.05;t delete();}");
    else strcat(source,"wait 0.05;t delete();}");
