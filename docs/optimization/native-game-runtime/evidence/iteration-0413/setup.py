from pathlib import Path
import sys,zipfile
w=Path('build/native-game-runtime/iteration-0413')
base=w.parent/'iteration-0411'
e=Path(__file__).resolve().parent
def read(p):return p.read_text(encoding="utf-8-sig")
def save(name,data):
    if isinstance(data,str):data=data.encode()
    (w/name).parent.mkdir(exist_ok=True,parents=True)
    (w/name).write_bytes(data)
for p in ['basic.inc','frame.inc','session_fixture.inc','extracted.inc','life.inc','dispatch.inc','model_fixture.inc','spatial.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(p,(base/p).read_bytes())
with zipfile.ZipFile(Path(sys.argv[1])/'main/pak0.pk3') as z:
    for name in ['player_landing_roll','parachute_idleA']:save(name,z.read('xanim/'+name))
save('normal.h',read(Path('docs/optimization/native-game-runtime/evidence/iteration-0412/normal.h')))
a=read(base/'host.c')
def replace(start,stop,data):
    global a
    left=a.index(start);right=a.index(stop,left+len(start))
    a=a[:left]+data+a[right:]
a=a.replace('void treeDispatched(void)',read(e/'host.inc')+'\nvoid treeDispatched(void)')
a=a.replace('names.names[0]', 'names.names[backend]').replace('names.names[1]', 'names.names[1-backend]')
a=a.replace('atr_bytes=atr[j]', 'atr_bytes=atr[j^backend]').replace('atr_size=sizes[j]', 'atr_size=sizes[j^backend]')
a=a.replace('host={session,GscMapTreeInvoke};','host={session,GscMapTreeInvoke,normalProvider};')
a=a.replace('CHECK(gsc_session_start(session,id,now,error,sizeof(error)));','''ok=gsc_session_start(session,id,now,error,sizeof(error));
        if(scenario){
            printf("refusal %d %d %s\\n",backend,scenario,error);
            CHECK(!ok&&entries==(scenario==3)&&late==(scenario==3)&&!starts&&!stops);
            CHECK(strstr(error,scenario==3?"entity tree host refused":"scripted Entity requires normal mode"));
            return 0;
        }
        CHECK(ok&&starts==4&&stops==2&&entries==6);''')
replace('    strcpy(source,','    CHECK(gsc_session_prepare_program',r'''    rowChecks=entries=starts=stops=late=denials=0;
    memset(&stagedOwner,0,sizeof(stagedOwner));
    strcpy(source,"#using_animtree(\"animation_rig_parachute\");\nmain(){"
        "t=spawn(\"script_model\",(1,2,3));t useAnimTree(#animtree);t setmodel(\"xmodel/c47\");"
        "a=%player_landing_roll;b=%parachute_idleA;");
    if(scenario==1)strcat(source,"t animscripted(\"bad\",(4,5,6),(0,90,0),a,\"plant\");}");
    else if(scenario==2)strcat(source,"t animscripted(\"bad\",(4,5,6),(0,90,0),a,\"normal\",b);}");
    else strcat(source,
        "t animscripted(\"scriptedanimdone\",(4,5,6),(0,90,0),a);"
        "t animscripted(\"again\",(4,5,6),(0,90,0),a,\"normal\");"
        "t animscripted(\"loop\",(4,5,6),(0,90,0),b,\"normal\",%root);"
        "t animscripted(\"loop\",(4,5,6),(0,90,0),b);"
        "t stopanimscripted();t stopanimscripted();wait 0.05;"
        "t delete();u=spawn(\"script_model\",(2,3,4));u setmodel(\"xmodel/crate_misc1\");u useAnimTree(#animtree);"
        "u stopanimscripted();wait 0.05;u delete();}");
''')
a=a.replace('scenario==3?GSC_SESSION_RUNNING:GSC_SESSION_FAILED','GSC_SESSION_FAILED')
replace('    if(scenario==1){\n        CHECK(ScriptModelThreadCurrent','    G_Cod1EntityMapEnd();','''    if(!scenario)CHECK(entries==7&&starts==4&&stops==3&&denials==28&&rowChecks==12);
    printf("tree=%d rows=%u ",backend+1,rowChecks);\n    printf("entries=%u starts=%u stops=%u rejected=%u late=%u\\n",entries,starts,stops,denials,late);
''')
a=a.replace('    for(backend=0;', '''    loadClip(1,"parachute_idleA");loadClip(2,"player_landing_roll");
    CHECK(meta[1].loop&&!meta[2].loop&&!strcmp(meta[2].payload[0],"detach player"));
    for(backend=0;''')
a=a.replace('scenario++)run();','scenario++)run();\n    for(n=1;n<3;n++)C1AR14_Free((c1ar14Root_t*)resources[n]);')
save('host.c',a)
a=read(base/'engine.c')
a=a.replace('    if(mode==3)return;', '    if(mode)return;')
a=a.replace('assert(resets==1+(mode==3));if(mode==1)assert(drops==1&&unlinks==2);','assert(resets==1);')
a+='''
int treeOwner(const cod1SpatialActorKey_t *key,uint64_t topology,uint64_t revision,
              uint64_t definition,unsigned nodes,int time){
    cdTreeSlot_t *s=cdTrees+slot;
    svCod1DObjFrameWork_t work=SV_Cod1DObjFrameWorkCurrent();
    return work.generation&&work.gameTime==time&&s->owner&&s->server.tree==s->owner&&
        s->server.model&&s->server.model->serial==topology&&s->revision==revision&&
        CS_KeyEqual(key,&s->owner->key)&&s->owner->definition==definition&&s->owner->nodes==nodes;
}
'''
save('engine.c',a)
save('probe.cmd',read(base/'probe.cmd').replace('0411','0413'))
