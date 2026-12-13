"""Drive an unbound model through the real paired VM and entity visit in the E0458 fixture."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0458')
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
    if f.is_file() and f.name!='extracted.inc':put(dest/f.relative_to(prev),f.read_bytes())

x=(prev/'extracted.inc').read_text(encoding="utf-8-sig")
x=replace(x,'uint32_t clip,pending;', 'uint32_t clip,pending,recordLive;')
g=w/'candidate-src/src/game'
assert x[x.index('uint64_t cursor;\n    cod1PlaySpace_t'):x.index('} GscScriptPlayback;')+20].strip() in (g/'g_cod1_entity_host.h').read_text(encoding='utf-8-sig')
before=(prev.parent/'candidate-src/src/game/gsc_host/g_cod1_gsc_test.c').read_text(encoding="utf-8-sig")
after=(g/'gsc_host/g_cod1_gsc_test.c').read_text(encoding="utf-8-sig")
def tree(t):
    return t[t.index('static int GscTreeCommit('):t.index('#include "g_cod1_actor_methods_game.inc"')].strip()
x=replace(x,tree(before),tree(after))
put(dest/'extracted.inc',x.encode())
import zipfile
with zipfile.ZipFile(Path('C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/main/pak0.pk3')) as z:
    for name in ['c47_idleA','c47_idleB']:
        put(dest/'vfs/xanim'/name,z.read('xanim/'+name))
host=(prev/'host.c').read_text(encoding="utf-8-sig")
host=replace(host,'#include "gsc_host/g_cod1_entity_links.inc"',r'''#include "gsc_host/g_cod1_entity_links.inc"
/* This fixture has no independent motion. Expose both ownership slots. */
static struct {GscEntityRef owner;} scriptMotion[MAX_GENTITIES][2];
#include "gsc_host/g_cod1_script_record_visit.inc"
static int visits458,retire458,terminal458,late458;
static int expectedTime;
static float lastPose[6];
static FILE *tape;
static int nested458;
void verifyPublication458(sharedEntity_t *p);
'''.replace('sharedEntity_t *p','void *p'))
host=replace(host,'    CHECK(q->method==GSC_ANIMATION_USE_TREE);', '''    if(q->method==GSC_ANIMATION_STOP_USE_TREE)
        return GscMapTreeInvoke(u,q,e,n,f,c);
    CHECK(q->method==GSC_ANIMATION_USE_TREE);''')
host=replace(host,'        bindChild();',r'''        CHECK(r->playback.recordLive);
        CHECK(G_Cod1ScriptRecordVisit(g_entities+144)==-1);
        CHECK(g_entities[144].s.density==COD1_SCRIPT_MODEL_NET_MARKER);
        expectedTime=17000;''')
host=replace(host,'    if(visits==3)releaseChild();','')
host=section(host,'static void visitChild(int slot,gentity_t *e){','static void visitTail(gentity_t *e){',r'''
void verifyPublication458(void *ptr){
    gentity_t *e=ptr;
    CHECK(e==g_entities+144 && e->s.pos.trType==TR_STATIONARY && e->s.apos.trType==TR_STATIONARY);
    CHECK(!memcmp(e->s.pos.trBase,e->r.currentOrigin,12)&&!memcmp(e->s.apos.trBase,e->r.currentAngles,12));
    CHECK(level.time==expectedTime && G_Cod1LinkReadStamp(&ref));
    if(!late458){CHECK(G_Cod1ScriptRecordVisit(e)==-1);++nested458;}
    ++late458;
}
int publishing458;
static void visitChild(int slot,gentity_t *e){
    if(slot!=144)return;
    ScriptModelThreadOwner *r=scriptModelThreads+slot;
    GscScriptPlayback *p=&r->playback;
    uint64_t cursor=p->cursor;
    int tick=(level.time-17000)/50;
    int prior=late458,finalTick=scenario==9?1:scenario==8?2:134;
    CHECK(level.time==expectedTime && !p->pending && p->recordLive);
    CHECK(!G_Cod1ScriptFrameEntered()&&G_Cod1LinkReadStamp(&ref));
    if(!tick){
        scriptMotion[144][0].owner=ref;
        CHECK(G_Cod1ScriptRecordVisit(e)==-1 && late458==prior);
        memset(scriptMotion,0,sizeof(scriptMotion));
        p->pending=1;
        CHECK(G_Cod1ScriptRecordVisit(e)==-1 && late458==prior);
        p->pending=0;
        CHECK(cursor==p->cursor);
    }
    publishing458=1;
    int result=G_Cod1ScriptRecordVisit(e);
    publishing458=0;
    CHECK(result==1 && late458==prior+1);
    CHECK((tick<=finalTick)==!!p->recordLive);
    if(tick==finalTick&&scenario!=9){
        CHECK(!p->clip&&p->cursor>cursor);
        ++terminal458;
    }else CHECK(cursor==p->cursor);
    if(tick<=finalTick){
        c1asr14Record_t a;
        memcpy(&a,p->record,sizeof(a));
        CHECK(a.firstUpdate==1 && a.clip==p->clip && C1ASR14_Record(&a));
        CHECK(e->s.pos.trType==TR_INTERPOLATE&&e->s.apos.trType==TR_INTERPOLATE);
        ++visits458;
    }else{
        unsigned char empty[104]={0};
        CHECK(tick==finalTick+1&&!p->clip&&!memcmp(p->record,empty,sizeof(empty)));
        CHECK(!memcmp(lastPose,e->r.currentOrigin,12)&&!memcmp(lastPose+3,e->r.currentAngles,12));
        CHECK(e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY);
        ++retire458;
    }
    memcpy(lastPose,e->r.currentOrigin,12);memcpy(lastPose+3,e->r.currentAngles,12);
    CHECK(fwrite(lastPose,1,24,tape)==24 && fwrite(p->record,1,104,tape)==104);
    expectedTime+=50;
}
''')
host=section(host,'    if(scenario==4||scenario==6||scenario==5){','    CHECK(gsc_session_prepare_program',r'''    if(scenario==9)strcat(source,"wait 0.05;t stopUseAnimTree();wait 0.05;t delete();}");
    else if(scenario==8)strcat(source,"wait 0.05;t swapdef();wait 0.1;t delete();}\n"
          "#using_animtree(\"c47\");\nswapdef(){x=%c47_idleA;y=%c47_idleB;self useAnimTree(#animtree);}");
    else strcat(source,"t waittillmatch(\"scriptedanimdone\",\"end\");wait 0.1;t delete();}");
    visits458=retire458=terminal458=late458=0;
''')
host=replace(host,'    rebirth456();G_Cod1EntityMapEnd();',r'''    CHECK(visits458==(scenario==9?2:scenario==8?3:135)&&retire458==1&&terminal458==(scenario!=9)&&late458==visits458+1);
    printf("pose=%d terminal=%d retire=%d publish=%d\n",visits458,terminal458,retire458,late458);
    G_Cod1EntityMapEnd();''')
host=section(host,'    CHECK(wakes==1+(scenario==3));','    CHECK(!G_Cod1ScriptPlayingNext',r'''    if(scenario>=8)CHECK(!wakes&&!signals&&!postSteps&&!pauses);
    else CHECK(wakes==1&&signals==3&&postSteps==2&&pauses==2);
''')
host=replace(host,'G_RegisterCvars();series456();frames=fopen("ps.bin","wb");CHECK(frames);','tape=fopen("records.bin","wb");CHECK(tape);')
host=host[:host.index('        for(scenario=0;scenario<=4;')]+'''        {scenario=1;run();scenario=8;run();scenario=9;run();}
    CHECK(nested458==6 && ftell(tape)==143*128*2);
    fclose(tape);printf("PASS records\\n");
    return 0;
}
'''
engine=(prev/'engine.c').read_text(encoding="utf-8-sig")
engine=replace(engine,'    ent->r.linked=qtrue; ++links;',r'''    {extern int publishing458;extern void verifyPublication458(void *);
        if(publishing458)verifyPublication458(ent);}
    ent->r.linked=qtrue; ++links;''')
engine=replace(engine,'static int playback(int *args){',r'''
static unsigned samples458,blocked458,bad458;
static int playback(int *args){''')
engine=replace(engine,'    status=pairedDispatch(args);',r'''    if(op==COD1_PLAY_SAMPLE){
        if(!s->owner->playback){
            assert(modeNow==8 && !in->cursor && s->owner->inheritedClip==in->clip);
            assert(pairedDispatch(args)==COD1_DOBJ_OK && !out->cursor);
            cod1PlaySample_t empty;
            memcpy(&empty,out->record,sizeof(empty));
            assert(!empty.present && empty.clip==in->clip && empty.q[0]==0&&empty.q[1]==1);
            assert(empty.translation[0]==0&&empty.translation[1]==0&&empty.translation[2]==0);
            bad.clip^=65536;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_STALE);
            bad.operation=COD1_PLAY_STOP;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_INVALID);
            assert(!s->owner->playback && s->owner->inheritedClip==in->clip);
            ++samples458;bad458+=2;
            return COD1_DOBJ_OK;
        }
        cdPlayback_t *p=s->owner->playback,held=*p;
        uint64_t serial=cdPlaySerial,mut=cod1DObjMutation;
        int madeBefore=made,readsBefore=reads;
        assert(!batch&&!layout&&p&&!p->pending);
        assert(pairedDispatch(args)==COD1_DOBJ_OK);
        assert(out->cursor==in->cursor && !out->count && !out->resume);
        cod1PlaySample_t sample;
        memcpy(&sample,out->record,sizeof(sample));
        assert(sample.present&&sample.clip==p->activeClip && sample.phase==p->state.nodes[2].phase);
        if(!samples458){
            cod1PlayResult_t blank={0};
            bad.version=2;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_INVALID);
            bad=*in;bad.cursor++;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_STALE);
            bad=*in;bad.revision++;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_STALE);
            bad=*in;bad.key.generation++;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_STALE);
            bad=*in;bad.gameTime++;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_STALE);
            bad=*in;bad.clip++;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_STALE);
            bad=*in;bad.space.definition++;
            assert(SV_Cod1DObjPlayback(&bad,NULL,&tmp,NULL)==COD1_DOBJ_STALE);
            assert(!memcmp(&blank,&tmp,sizeof(tmp)));
            bad458+=7;
        }
        assert(!memcmp(&held,p,sizeof(held)) && serial==cdPlaySerial && mut==cod1DObjMutation);
        assert(made==madeBefore && reads==readsBefore);
        ++samples458;
        return COD1_DOBJ_OK;
    }
    status=pairedDispatch(args);''')
engine=replace(engine,'    if(op==COD1_PLAY_START)++starts;',r'''    if(out->resume||op==COD1_PLAY_PREPARE){
        cod1PlayRequest_t denied=*in;
        denied.operation=COD1_PLAY_SAMPLE;denied.clip=s->owner->playback->activeClip;denied.cursor=out->cursor;
        if(denied.clip){
            assert(SV_Cod1DObjPlayback(&denied,NULL,&tmp,NULL)==COD1_DOBJ_STALE);
            ++blocked458;
        }
    }
    if(op==COD1_PLAY_START)++starts;''')
engine=section(engine,'    const unsigned prep[]=','    drops=unlinks=',r'''    modeNow=mode;loads=starts=stops=controls=late=0;
    samples458=blocked458=bad458=0;
    assert(!cdAssetList);
''')
engine=replace(engine,'    {extern void issue454(int);issue454(0);}','')
engine=replace(engine,'    {extern void issue454(int);issue454(1);}','')
engine=section(engine,'    if(recording){assert(!fclose','void closed(int mode)',r'''    printf("load=%u start=%u stop=%u prepare=%u step=%u samples=%u blocked=%u stale=%u\n",
        loads,starts,stops,prepares,advances,samples458,blocked458,bad458);
    assert(starts==1&&loads==1&&stops==1&&samples458==135&&blocked458==136&&bad458==7);
    assert(prepares==134&&advances==136);
    assert(execute(GAME_RUN_FRAME,23750,0)==COD1_FRAME_DONE);
    assert(execute(GAME_RUN_FRAME,23800,0)==COD1_FRAME_DONE);
    assert(!s->script&&!cdRetired&&!s->owner&&!s->client.model&&made==gone&&!cdAssetList);
}
''')
engine=replace(engine,'else if(loads>1)assert(reads==n&&cdAssetList->refs==1);',
    'else if(loads>1)assert(modeNow==8&&reads>n&&cdAssetList->refs==1);')
engine=replace(engine,'    for(i=1;i<=(mode==1||mode==3?134:99);++i){',r'''    if(mode==9){
        cdTree_t *old=s->owner;
        assert(execute(GAME_RUN_FRAME,17050,0)==COD1_FRAME_DONE);
        assert(VM_Call(gvm,GAME_OPEN_FRAME,17100)==1);
        assert(execute(GAME_RUN_FRAME_SLICE,17100,1)==COD1_FRAME_TAIL);
        assert(s->client.tree==old && cdRetired==old && old->playback&&old->assets);
        assert(!s->owner && !s->server.tree);
        assert(execute(GAME_RUN_FRAME,17100,0)==COD1_FRAME_DONE);
        assert(!cdRetired&&!cdAssetList&&!s->client.tree);
        assert(execute(GAME_RUN_FRAME,17150,0)==COD1_FRAME_DONE);
        assert(!s->script&&!cdRetired&&!s->owner&&!s->client.model&&made==gone&&!cdAssetList);
        assert(samples458==2 && starts==1&&!stops&&loads==1);
        printf("detach samples=%u blocked=%u stale=%u\n",samples458,blocked458,bad458);
        return;
    }
    if(mode==8){
        cdTree_t *old=s->owner;
        assert(execute(GAME_RUN_FRAME,17050,0)==COD1_FRAME_DONE);
        assert(VM_Call(gvm,GAME_OPEN_FRAME,17100)==1);
        assert(execute(GAME_RUN_FRAME_SLICE,17100,1)==COD1_FRAME_TAIL);
        assert(s->client.tree==old && cdRetired==old && old->playback&&old->assets);
        assert(s->owner && s->owner!=old && s->owner->playback && !s->owner->inheritedClip);
        cdPlayback_t *p=s->owner->playback;
        assert(!p->activeClip && !p->state.flags[2].token && p->state.flags[2].cursor==-1);
        assert(p->state.nodes[2].phase==0 && p->state.nodes[2].goalWeight==1 &&
               p->state.nodes[2].currentWeight==.001f&&p->state.nodes[2].remaining==.2f);
        assert(execute(GAME_RUN_FRAME,17100,0)==COD1_FRAME_DONE);
        assert(!cdRetired && cdAssetList && !cdAssetList->next && s->client.tree==s->owner);
        assert(execute(GAME_RUN_FRAME,17150,0)==COD1_FRAME_DONE);
        assert(execute(GAME_RUN_FRAME,17200,0)==COD1_FRAME_DONE);
        assert(!s->script&&!cdRetired&&!s->owner&&!s->client.model&&made==gone&&!cdAssetList);
        assert(samples458==3 && starts==1&&stops==1&&loads==2&&bad458==9);
        printf("replacement load=%u start=%u stop=%u prepare=%u step=%u samples=%u blocked=%u stale=%u\n",
                loads,starts,stops,prepares,advances,samples458,blocked458,bad458);
        return;
    }
    for(i=1;i<=(mode==1||mode==3?134:99);++i){''')
for f,t in [('host.c',host),('engine.c',engine)]:put(dest/f,t.encode())
