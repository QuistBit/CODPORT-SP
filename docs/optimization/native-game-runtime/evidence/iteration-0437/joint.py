from pathlib import Path
import sys,zipfile,hashlib,json
w=Path('build/native-game-runtime/iteration-0437')
base=w.parent/'iteration-0434/joint'
j=w/'joint'
src=w/'candidate-src/src'
g=src/'game'
h=g/'gsc_host'
def text(p):return p.read_text(encoding="utf-8-sig")
def piece(p,b,e):
    raw=text(p)
    start=raw.index(b)
    return raw[start:raw.index(e,start)].rstrip()
def save(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (j/name).read_bytes()==data
    else:
        (j/name).parent.mkdir(exist_ok=True,parents=True)
        (j/name).write_bytes(data)
for name in ['basic.inc','session_fixture.inc','model_fixture.inc','spatial.inc','driver.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(name,(base/name).read_bytes())
pins=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0430/rig-plain.json').read_bytes())['inputs']
for key in ('xmodel/parachute_animrig','xmodelparts/parachute_animrig1'):
    if __name__!='verify':
        with zipfile.ZipFile(Path(sys.argv[1])/'pak0.pk3') as z:
            save('vfs/'+key,z.read(key))
    assert hashlib.sha256((j/'vfs'/key).read_bytes()).hexdigest()==pins[key]['sha256']
a=text(base/'extracted.inc')
mark='/* Allocation authority'
end='static int ScriptSetModelReady'
a=a[:a.index(mark)]+piece(h/'g_cod1_script_model_thread.inc',mark,'/* Actual supported spawn')+'\n'+a[a.index(end,a.index(mark)):]
save('extracted.inc',a)
a=text(base/'life.inc')
for macro in ('EntityLinksReset','EntityLinksRetire','G_Cod1EntityLinksBeforeFree'):
    a='\n'.join(line for line in a.split('\n') if not line.startswith('#define '+macro+'('))
save('life.inc',a)
a=text(base/'engine.c')
a=a.replace('    cdTreeSlot_t *s=cdTrees+ent->s.number;','''    if(ent->s.number==143){assert(ent==SV_GentityNum(143));ent->r.linked=qtrue;return;}
    cdTreeSlot_t *s=cdTrees+ent->s.number;''')
save('engine.c',a.replace('xmodel/c47','xmodel/parachute_animrig'))
a=text(base/'dispatch.inc')
a=a.replace('return SV_Cod1DObjScriptTag(VMA(1),VMA(2));','''{
            int rc=SV_Cod1DObjScriptTag(VMA(1),VMA(2));
            extern void tagReturn(int,const cod1ScriptTagResult_t *);
            tagReturn(rc,VMA(2));
            return rc;
        }''')
save('dispatch.inc',a)
p=g/'g_main.c'
def enabled(data):
    lines=[]
    keep=True
    for line in data.splitlines():
        if line.startswith('#if defined(COD1_GSC_TEST_WIP)'):keep=True
        elif line.startswith('#else'):keep=False
        elif line.startswith('#endif'):keep=True
        elif keep:lines.append(line)
    return '\n'.join(lines)
guard=piece(p,'enum { G_FRAME_CLOSED','static int G_ReserveBoundary(')
guard=enabled(guard)
rest=text(base/'frame.inc')
reserve=rest[rest.index('static int G_ReserveBoundary('):rest.index('static int G_OpenFrame(')]
opening=piece(p,'static int G_OpenFrame(int levelTime) {','/* A slot and its parent placement')
owner=piece(p,'static void G_RunFrameOwner(int slot,','#endif')
slices=text(p)
slices=enabled(slices[slices.index('static int G_RunFrameSliceImpl(int levelTime,int budgetMs) {'):slices.index('\n}',slices.index('int G_RunFrame(int levelTime){'))+2])
save('frame.inc','\n'.join([guard,reserve,opening,owner,slices,rest[rest.index('static int runCommand('):]]))
a=text(base/'host.c')
a=a.replace('#include "extracted.inc"', '''uint64_t G_Cod1LinkReadStamp(const GscEntityRef *);
#include "extracted.inc"
static int ActorGoalBuffers(const void *p,size_t n,void *out,size_t b,char *err,size_t cap){
    return p&&n==sizeof(GscEntityLinkRequest)&&!out&&!b&&err&&cap==256;
}
const GscEntityLinkHost *G_Cod1EntityLinkHost(void);
'''+piece(h/'g_cod1_actor_registry.inc','static inline int ActorOverlap(','\n}')+'\n}\n#include "gsc_host/g_cod1_entity_links.inc"')
a=a.replace('static int step(int now', 'static void bindChild(void);\nstatic void releaseChild(void);\nstatic int step(int now')
a=a.replace('        CHECK(r->playback.cursor&&r->tree.topology);','        CHECK(r->playback.cursor&&r->tree.topology);\n        bindChild();')
a=a.replace('    if(visits==2)return 1;', '    if(visits==2)return 1;\n    if(visits==3)releaseChild();')
a=a.replace('#define G_RunFrameEntity(x,y) ((void)0)','static void visitChild(int,gentity_t *);\n#define G_RunFrameEntity(x,y) visitChild(x,y)')
a=a.replace('#define ClientEndFrame(x) abort()', 'static void visitTail(gentity_t *);\n#define ClientEndFrame(x) visitTail(x)')
a=a.replace('#include "frame.inc"', '#include "frame.inc"\n'+text(Path(__file__).parent/'observe.inc'))
a=a.replace('    lifecycle(scenario);','    lifecycle(scenario);\n    CHECK(!g_linkReadPhysical&&!g_linkSliceRunning&&!G_Cod1LinkReadStamp(&tailRef));')
a=a.replace('    printf("tag before=', '    reportTurns();\n    printf("tag before=')
save('host.c',a.replace('xmodel/c47','xmodel/parachute_animrig').replace('TAG_origin','TAG_player').replace('tag_origin','tag_player').replace('lookup.index==0','lookup.index==2').replace('row->index==0','row->index==2').replace('savedTag.index==0','savedTag.index==2'))
