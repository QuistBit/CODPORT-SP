"""E0439 isolated GAME proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0437')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0436/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='7d1bf97f349b83da749152eb892aaf6210a4b2dd06e4079651ff7200384324c2'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path('src')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
def body(k):return (e/k).read_text(encoding="utf-8-sig").rstrip()
mark='int G_Cod1EntityLinkRunEntity(gentity_t*);'
change('game/g_cod1_entity_host.h',[(mark,'uint64_t G_Cod1LinkReadStamp(const GscEntityRef *);\n'+mark)])
mark='static int g_scriptSliceEntered;'
guard='#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'
tail='\t\t\tClientEndFrame( ent );'
change('game/g_main.c',[
    (mark,mark+'\n'+guard+body('turn.inc')+'\n#endif'),
    ('\tg_scriptSliceEntered = 0;\n\tg_frameSliceEntity = -1;','\tg_scriptSliceEntered = 0;\n'+guard+'    g_linkReadPhysical=0;g_linkSliceRunning=0;g_linkTailClient=-1;\n#endif\n\tg_frameSliceEntity = -1;'),
    ('\tg_scriptSliceEntered = 0;\n\tg_frameSliceStage = G_FRAME_CLOSED;', '\tg_scriptSliceEntered = 0;\n'+guard+'    g_linkReadPhysical=0;g_linkSliceRunning=0;g_linkTailClient=-1;\n#endif\n\tg_frameSliceStage = G_FRAME_CLOSED;'),
    (tail,guard+'            g_linkTailClient=G_Cod1EntityCapture(ent,&g_linkTailOwner)?i:-1;\n#endif\n'+tail+'\n'+guard+'            g_linkTailClient=-1;\n#endif'),
    ('    int result=G_RunFrameSliceImpl(levelTime,budgetMs);','''    int result;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    int outer=!g_linkSliceRunning;
    g_linkSliceRunning=1;
    g_linkReadPhysical=(!outer || g_linkReadCounter==UINT64_MAX)?0:++g_linkReadCounter;
#endif
    result=G_RunFrameSliceImpl(levelTime,budgetMs);
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    g_linkReadPhysical=0;
    if(outer)g_linkSliceRunning=0;
#endif''')])
p='game/gsc_host/g_cod1_script_model_thread.inc'
begin='int G_Cod1ScriptTag(const GscEntityRef *ref,const GscTreeModel *model,'
end='/* Actual supported spawn'
data=(base/'src'/p).read_text(encoding="utf-8")
old=data[data.index(begin):data.index(end)].rstrip()
signature=old[:old.index('{')]
new=old.replace('int G_Cod1ScriptTag(', 'static int ScriptTagRead(').replace('cod1ScriptTagResult_t *result) {','''cod1ScriptTagResult_t *result,
        const GscEntityRef *child,uint64_t turn) {''').replace('!G_Cod1ScriptFrameEntered()', '(turn ? (expected<0 || G_Cod1LinkReadStamp(child)!=turn) : !G_Cod1ScriptFrameEntered())')
assert new.count('G_Cod1LinkReadStamp')==2
change(p,[(old,new+'\n\n'+signature+'{\n    return ScriptTagRead(ref,model,name,expected,result,NULL,0);\n}')])
p='game/gsc_host/g_cod1_entity_links.inc'
a='static int EntityLinkContext('
start=' /*44B90 commits unlink'
end=' parent=q.parent;'
data=(base/'src'/p).read_text(encoding="utf-8")
change(p,[
    ('float local[12];} C1EntityLink;', 'float local[12];int named;} C1EntityLink;\n'+body('sample.inc')),
    (' ActorOverlap(p,n,entityVisits',' ActorOverlap(p,n,cod1LinkTags,sizeof(cod1LinkTags))||\n ActorOverlap(p,n,entityVisits'),
    (' memset(&l->parent,0,sizeof(l->parent));',' if(l->named){memset(cod1LinkTags+r->slot,0,sizeof(C1LinkTag));l->named=0;}\n memset(&l->parent,0,sizeof(l->parent));'),
    (' memset(entityVisits,0,sizeof(entityVisits));',' memset(cod1LinkTags,0,sizeof(cod1LinkTags));\n memset(entityVisits,0,sizeof(entityVisits));'),
    (' GscEntityLinkRequest q;C1EntityLink*l;', ' C1LinkTag tag={0};\n GscEntityLinkRequest q;C1EntityLink*l;'),
    (data[data.index(start):data.index(end)],''' /* The unlink prefix precedes tag errors. Lookup never loads a model. */
 if(!EntityLinkDetach(&q.child,1))goto done;
 if(q.tag[0]&&(!EntityLinkLookup(&q,&tag)||cod1EntityLinkCancelled||
    !EntityLinkCapable(&q.child)||!G_Cod1EntitySameAllocation(&q.parent))){
    EntityError(error,cap,"linkto requires a current parent tag");goto done;
 }
'''),
    (' if(!C1EL_Parent(parentBefore.r.currentOrigin,parentBefore.r.currentAngles,0,NULL,frame))goto done;',
     ''' if(!q.explicit_offsets && !EntityLinkParentFrame(&q.child,&q.parent,q.tag[0]?&tag:NULL,0,frame))goto done;'''),
    (' if(!C1EL_Bind(frame,q.explicit_offsets,',' if(!C1EL_Bind(q.explicit_offsets?NULL:frame,q.explicit_offsets,'),
    (' l=cod1EntityLinks+q.child.slot;cod1EntityLinkParents', ''' if(q.tag[0]&&(!G_Cod1ScriptFrameEntered()||!EntityLinkModelCurrent(&q.parent,&tag)))goto done;
 l=cod1EntityLinks+q.child.slot;
 if(q.tag[0]){cod1LinkTags[q.child.slot]=tag;l->named=1;}
 cod1EntityLinkParents'''),
    ('supported empty tag transform','supported parent transform'),
    (' GscEntityRef child,parent;C1EntityLink before;', ' uint64_t turn=0;\n GscEntityRef child,parent;C1EntityLink before;'),
    (' if(!EntityLinkCapable(&child)||!G_Cod1EntitySameAllocation(&parent)||!C1EL_Parent(g_entities[parent.slot].r.currentOrigin,g_entities[parent.slot].r.currentAngles,0,NULL,frame)||!C1EL_Multiply(before.local,frame,world)||!C1EL_Angles(world,angles))goto done;',
    ''' if(before.named && !(turn=G_Cod1LinkReadStamp(&child)))goto done;
 if(!EntityLinkCapable(&child)||
    !EntityLinkParentFrame(&child,&parent,before.named?cod1LinkTags+child.slot:NULL,turn,frame)||
    cod1EntityLinkCancelled || !EntityLinkCapable(&child) ||
    memcmp(&before,cod1EntityLinks+child.slot,sizeof(before)) ||
    !C1EL_Multiply(before.local,frame,world)||!C1EL_Angles(world,angles))goto done;'''),
    (' ok=!cod1EntityLinkCancelled&&EntityLinkMap()',''' ok=(!before.named || (G_Cod1LinkReadStamp(&child)==turn && EntityLinkModelCurrent(&parent,cod1LinkTags+child.slot))) &&
    !cod1EntityLinkCancelled&&EntityLinkMap()''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
