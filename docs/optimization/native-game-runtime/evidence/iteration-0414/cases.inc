    {
        const char *action[]={
            "wait 0.05;t useAnimTree(t.animtree);",
            "wait 0.05;t setmodel(\"xmodel/crate_misc1\");",
            "wait 0.05;t setmodel(\"\");",
            "wait 0.05;t delete();t=spawn(\"script_model\",(5,6,7));t setmodel(\"xmodel/crate_misc1\");",
            "", "", "", "wait 0.05;t setmodel(\"xmodel/crate_misc1\");", "",
            "wait 0.05;t stopUseAnimTree();","wait 0.05;t setmodel(\"xmodel/crate_misc1\");"
        };
        snprintf(source,sizeof(source),"#using_animtree(\"animation_rig_parachute\");\nmain(){"
            "t=spawn(\"script_model\",(1,2,3));%st setmodel(\"%s\");"
            "t.animtree=#animtree;t.player_anim=%%player_landing_roll;b=%%parachute_idleA;"
            "%s%s}",(scenario==7||scenario==9)?"t useAnimTree(#animtree);":"",
            scenario==5?"xmodel/../c47":"xmodel/c47",action[scenario],
            scenario==6?"":"wait 0.05;t delete();");
    }
