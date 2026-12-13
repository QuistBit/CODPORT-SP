"""Change the E0458 synthetic scenario only. Two live children, same and changed definition."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0457')
prev=w.parent/'iteration-0456/joint'
dest=w/'joint'
def replace(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)
def section(t,a,b,body):
    i=t.index(a)
    return t[:i]+body+t[t.index(b,i):]
def put(p,b):
    if __name__=='__main__':
        p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists() or p.read_bytes()!=b:p.write_bytes(b)
    else:assert p.read_bytes()==b,p
for f in [*prev.glob('*.inc'),prev/'movement.c',*prev.glob('*.atr'),*(prev/'vfs').rglob('*')]:
    if f.is_file():put(dest/f.relative_to(prev),f.read_bytes())
host=(prev/'host.c').read_text(encoding="utf-8-sig")
host=replace(host,'static unsigned tagBefore,tagAfter;',r'''
static unsigned tagBefore,tagAfter;
static int same457,changed457,child457[2],queries457;
static int childRead457;
static GscEntityRef addEdge(unsigned,const char *);
static GscTreeModel prior457;
static GscScriptPlayback play457;
static C1LinkTag tag457;
static float local457[12];
static unsigned scans,absences;
static int scanning;
''')
host=replace(host,'    int ok=(selection?',r'''    int reselection=selection && level.time>17000;
    unsigned beforeScans=scans;
    printf("select=%d time=%d def=%llu\n",selection,level.time,q->definition_identity);
    if(reselection){
        GscScriptPlayback *activeRow=&scriptModelThreads[144].playback;
        CHECK(activeRow->cursor>0 && activeRow->clip==play457.clip);
        CHECK(!memcmp(activeRow->record,play457.record,104));
        play457=*activeRow;scanning=1;
    }
    int ok=(selection?''')
host=replace(host,'        if(selection)CHECK(!play->cursor);',r'''        if(reselection){
            scanning=0;
            CHECK(!memcmp(&prior457.key,&m->key,sizeof(m->key))&&prior457.topology==m->topology);
            CHECK(!memcmp(local457,cod1EntityLinks[142].local,48));
            CHECK(cod1EntityLinkHeads[144]==142&&cod1EntityLinks[141].next==143);
            CHECK(!cod1EntityLinks[141].named&&cod1EntityLinks[142].named);
            CHECK(!absences && EntityLinkModelCurrent(&q->entity,cod1LinkTags+142));
            if(m->revision==prior457.revision){
                CHECK(!memcmp(&play457,play,sizeof(*play))&&!memcmp(&tag457,cod1LinkTags+142,sizeof(tag457)));
                CHECK(scans==beforeScans);++same457;
            }else{
                CHECK(m->revision>prior457.revision && !EntityLinkModelCurrent(&q->entity,&tag457));
                CHECK(play->space.definition!=play457.space.definition && !play->cursor && !play->pending);
                CHECK(play->clip==play457.clip&&!memcmp(play->record,play457.record,104));
                CHECK(scans==beforeScans+1&&!G_Cod1ScriptPlayingNext(4,&replacement457));
                ++changed457;
            }
        }else if(selection)CHECK(!play->cursor);'''.replace("if(reselection){","if(reselection){\n            GscEntityRef replacement457;"))
host=section(host,'        bindChild();','/* Execute the production',r'''        addEdge(142,"tag_shake");addEdge(141,"");
        prior457=r->tree;play457=r->playback;tag457=cod1LinkTags[142];
        memcpy(local457,cod1EntityLinks[142].local,48);
        return 0;
    }
    if(visits==2)return 1;
    CHECK(tick>=1&&tick<=4);
    CHECK(GscVehicleSessionAdvance(now,&advanced,error,sizeof(error))&&advanced);
    if(tick==1){CHECK(!same457&&!changed457);}
    else if(tick==2){
        printf("tick=%d same=%d changed=%d\n",tick,same457,changed457);
        CHECK(1==same457&&1==changed457);
        CHECK(!G_Cod1ScriptTreePlaying(&ref));
    }else{
        CHECK(!G_Cod1EntitySameAllocation(&ref));
        CHECK(!cod1EntityLinkHeads[144] && !cod1EntityLinks[141].parent.epoch && !cod1EntityLinks[142].parent.epoch);
    }
    return 1;
}
''')
host=replace(host,'#include "probe.inc"', '#include "reselect.inc"')
probe=(prev/'probe.inc').read_text(encoding="utf-8-sig")
probe=probe[probe.index('/* Returned status'):probe.index('extern void newBank')]
put(dest/'reselect.inc',('static int fault;\n'+probe).encode())
host=section(host,'static void releaseChild(void){','int gameCommand(', 'static void releaseChild(void){abort();}\n')
host=section(host,'    if(scenario==4||scenario==6||scenario==5){','    CHECK(gsc_session_prepare_program',r'''    strcat(source,"wait 0.05;t useAnimTree(t.animtree);t swapdef();wait 0.05;t delete();}\n"
        "#using_animtree(\"c47\");\nswapdef(){self useAnimTree(#animtree);}");
    scans=absences=same457=changed457=0;
    queries457=child457[0]=child457[1]=0;
''')
host=section(host,'    CHECK(wakes==1+','G_Cod1EntityMapEnd();',r'''    CHECK(!G_Cod1ScriptPlayingNext(4,&replacement));
    CHECK(child457[0]==3&&child457[1]==3&&queries457==3);
    printf("root=%d named=%d pose=%d\n",child457[0],child457[1],queries457);
    printf("same=%d changed=%d scan=%u dropped=%u\n",same457,changed457,scans,absences);
    ''')
host=replace(host,'G_RegisterCvars();series456();frames=fopen("ps.bin","wb");CHECK(frames);','')
host=host[:host.index('        for(scenario=0;scenario<=4;')]+'''        run();
    printf("PASS reselect\\n");
    return 0;
}
'''
engine=(prev/'engine.c').read_text(encoding="utf-8-sig")
engine=section(engine,'    const unsigned prep[]=','void closed(int mode)',r'''    modeNow=mode;loads=starts=stops=controls=late=0;
    assert(!cdAssetList);
    drops=unlinks=prepares=advances=0;
    before=svDObjWorkGeneration;
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17000)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_MORE);
    assert(s->owner&&s->owner->playback&&!s->client.tree);
    assert(execute(GAME_RUN_FRAME_SLICE,17000,1)==COD1_FRAME_TAIL);
    assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);
    assert(s->client.tree==s->owner&&s->owner->playback->names[0]);
    cdTree_t *old=s->owner;
    assert(execute(GAME_RUN_FRAME,17050,0)==COD1_FRAME_DONE);
    assert(VM_Call(gvm,GAME_OPEN_FRAME,17100)==1);
    assert(execute(GAME_RUN_FRAME_SLICE,17100,1)==COD1_FRAME_TAIL);
    assert(s->owner&&s->owner!=old&&!s->owner->playback);
    assert(s->client.tree==old && cdRetired==old && old->playback&&old->assets);
    assert(execute(GAME_RUN_FRAME,17100,0)==COD1_FRAME_DONE);
    assert(!cdRetired&&!cdAssetList&&s->client.tree==s->owner);
    assert(execute(GAME_RUN_FRAME,17150,0)==COD1_FRAME_DONE);
    assert(!s->script&&!cdRetired&&!s->owner&&!s->client.model&&made==gone&&!cdAssetList);
    printf("load=%u start=%u prepare=%u advance=%u\n",loads,starts,prepares,advances);
}
''')

host=section(host,'static void visitChild(int slot,gentity_t *e){','static void visitTail(gentity_t *e){',r'''static void visitChild(int slot,gentity_t *e){
    if(slot==141||slot==142){
        if(level.time>=17150){CHECK(!cod1EntityLinks[slot].parent.epoch);return;}
        int prior=queries457;
        CHECK(child457[slot-141]++==(level.time-17000)/50);
        CHECK(cod1EntityLinks[slot].parent.epoch);
        childRead457=slot;
        CHECK(G_Cod1EntityLinkRunEntity(e) && e->r.linked);
        childRead457=0;
        CHECK(queries457==prior+(slot==142));
    }
}
''')
host=replace(host,'    if(!which)return;', '''    if(childRead457){
        CHECK(childRead457==142 && status==COD1_DOBJ_OK && row && row->hasMatrix && row->index==1);
        ++queries457;
    }
    if(!which)return;''')
host=replace(host,'/50,result,advanced=1;','/50,advanced=1;')
engine=replace(engine,'if(ent->s.number==143){assert(ent==SV_GentityNum(143));','if(ent->s.number==141||ent->s.number==142){assert(ent==SV_GentityNum(ent->s.number));')
engine=replace(engine,'    unsigned i;\n    modeNow=mode;', '    modeNow=mode;')
for f,t in [('host.c',host),('engine.c',engine)]:put(dest/f,t.encode())
