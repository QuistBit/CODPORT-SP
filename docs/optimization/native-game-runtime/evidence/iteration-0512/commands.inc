    const char*first=fault==1?"":(fault==2||fault==7)?
        "level.a SetAnimKnobRestart(a);level.a SetAnimKnobRestart(a,1);":
        "level.a SetAnim(a,1,0.2,1);level.a SetAnimKnobRestart(a,1);";
    if(fault<9)snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){a=%%%s;%slevel.a SetAnimKnobRestart(%%%s,1,0.2);level.a SetAnimKnobRestart(%%%s,1,0.2,1);level.a SetAnimKnobRestart(a);level.end=1;wait 0.05;}",row.name,first,left.name,right.name);
    else snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){a=%%%s;level.a setanim(a);level.a SetAnimKnobRestart(a,%s);level.end=1;wait 0.05;}",row.name,fault==9?"-1,-1,-1":fault==10?"-1,-1,1":"-1,1,1");
