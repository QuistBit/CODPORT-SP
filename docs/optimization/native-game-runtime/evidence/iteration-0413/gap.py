from pathlib import Path
w=Path('build/native-game-runtime/iteration-0413')
s=(w/'field.c').read_text()
def replace(start,stop,t):
    global s
    i=s.index(start)
    s=s[:i]+t+s[s.index(stop,i+len(start)):]
replace('    strcpy(source,','    CHECK(gsc_session_prepare_program',r'''    strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){"
        "t=spawn(\"script_model\",(1,2,3));t setmodel(\"xmodel/c47\");"
        "t.animtree=#animtree;t.player_anim=%player_landing_roll;b=%parachute_idleA;"
        "wait 0.05;t useAnimTree(t.animtree);wait 0.05;t delete();}");
''')
replace('        CHECK(calls==1&&scriptModelThreads','    return 1;\n}\n/* Execute', '''        CHECK(!calls&&!scriptModelThreads[ref.slot].tree.key.lease);
        return 0;
    }
    if(visits==2)return 1;
    CHECK(gsc_session_advance(session,id,now,error,sizeof(error)));
    if(visits==3){
        CHECK(calls==1&&scriptModelThreads[ref.slot].tree.topology);
        return 1;
    }
    CHECK(visits==4&&!e->inuse&&!G_Cod1EntitySameAllocation(&ref));
''')
replace('    if(!scenario)CHECK(entries','    G_Cod1EntityMapEnd();','    CHECK(!entries&&calls==1);\n')
(w/'gap.c').write_bytes(s.encode())
s=(w/'engine.c').read_text()
replace('    original=s->owner;', 'void closed(int mode)',r'''    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
    assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
    assert(!s->owner&&!s->script&&!s->server.model&&!s->client.model&&!cod1DObjInstances[slot]);
    assert(SV_GentityNum(slot)->s.modelindex==1&&links==1);
    printf("17000 index=1 instance=0 tree=0 links=%u\n",links);
    assert(execute(GAME_RUN_FRAME,17050,0)==COD1_FRAME_DONE);
    assert(s->owner&&s->server.model&&s->client.tree==s->owner&&s->owner->nodes==3&&s->script);
    assert(cod1DObjInstances[slot]==s->server.model&&s->client.model==s->server.model);
    printf("17050 index=1 instance=1 tree=%u links=%u\n",s->owner->nodes,links);
    assert(execute(GAME_RUN_FRAME,17100,0)==COD1_FRAME_DONE);
    assert(drops==1&&unlinks==1&&!s->owner&&!s->script&&!cdRetired&&made==gone);
}
''')
(w/'gap_engine.c').write_bytes(s.encode())
cmd=(w/'field.cmd').read_text()
cmd=cmd.replace('B=field-', 'B=gap-').replace('field.c /link %K%\\engine.obj','gap.c gap_engine.c /link').replace('field.exe','gap.exe').replace('%B%\\field.json','%B%\\')
(w/'gap.cmd').write_bytes(cmd.encode())
