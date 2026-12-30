"""Separate preparation and ordered steps on exact E0418 candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0417')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0416/candidate-src'
stage=w/'candidate-src'
game=Path('src')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='74995887fe9f955edaf578351b613a4f10133ea2424f3784ee45cc0bee73fb67'
if not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
def create(name,text):
    p=game/name
    data=text.rstrip().encode()+b'\n'
    assert not (base/p).exists()
    if (stage/p).exists():assert (stage/p).read_bytes()==data
    (stage/p).write_bytes(data)

def body(path,start,end=''):
    raw=(base/game/path).read_text(encoding="utf-8")
    n=raw.index(start)
    return raw[n:raw.index(end,n) if end else len(raw)].rstrip()
apply('game/q_shared.h',[('#define COD1_STATE_ABI 81','#define COD1_STATE_ABI 82')])
apply('game/cod1_dobj.h',[('Paired ABI81','Paired ABI82'),('COD1_PLAYBACK_VERSION 1u','COD1_PLAYBACK_VERSION 2u'),
    ('COD1_PLAY_STEP, COD1_PLAY_RESUME','COD1_PLAY_PREPARE, COD1_PLAY_STEP, COD1_PLAY_RESUME')])
apply('server/sv_cod1_script_playback.inc',[('unsigned activeClip,stepped,pending;','unsigned activeClip,stepped,pending,prepared;\n    int prepareTime;')])
api='server/sv_cod1_play_api.inc'
apply(api,[
    (body(api,'    if (!p || !batch) return 0;','    if (!C1AGC14_AdvanceDisposable'),'''    if (!p) return 0;
    if (q->operation==COD1_PLAY_PREPARE) {
        if (p->pending || (p->prepared && q->gameTime<=p->prepareTime) ||
            (p->stepped && q->gameTime<=p->time)) return 0;
        CDP_Read(tree,&stage);
        for (i=0;i<tree->nodes;++i) {
            stage.nodes[i].oldPhase=stage.nodes[i].phase;
            stage.nodes[i].oldCycle=stage.nodes[i].cycle;
            if (!C1ATL14_AdvanceWeight(stage.nodes+i,.05f)) return 0;
        }
        if (!CDP_Commit(tree,space,&stage,0,NULL)) return 0;
        p->prepareTime=q->gameTime;p->prepared=1;
        return 1;
    }
    if (!batch) return 0;
    if (q->operation==COD1_PLAY_STEP) {
        /* A tree first created during current inside stage 3 has not
         * visited stage 2. Never prepare it implicitly on first Step. */
        if (p->pending || (p->stepped && q->gameTime<=p->time) ||
            ((p->prepared || p->stepped) && (!p->prepared || q->gameTime!=p->prepareTime))) return 0;
    } else if (!p->pending || q->gameTime!=p->time) return 0;
    CDP_Read(tree,&stage);'''),
    ('ok=batch ? CDPA_Clock','ok=q.operation>=COD1_PLAY_PREPARE ? CDPA_Clock')])
apply('game/g_cod1_entity_host.h',[
    ('    uint32_t clip;\n    unsigned char record[104];','    uint32_t clip,pending;\n    unsigned char record[104];'),
    ('} GscScriptPlayback;','''} GscScriptPlayback;
int G_Cod1ScriptPlayingSet(const GscEntityRef *,GscTreeModel *);
int G_Cod1ScriptPlayingNext(unsigned,GscEntityRef *);
GscTreeModel *G_Cod1ScriptTreePlaying(const GscEntityRef *);''')])
h='game/gsc_host/'
apply(h+'g_cod1_script_model_thread.inc',[
    ('static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];',
     'static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];\n'+read('owner.inc')),
    ('    memset(&r->playback,0,sizeof(r->playback));','    ScriptPlayingSet(ref->slot,0);\n    memset(&r->playback,0,sizeof(r->playback));')])
x=h+'g_cod1_entity_host.c'
changes=[]
for begin in ['void G_Cod1EntityMapBegin( void ) {','void G_Cod1EntityMapEnd( void ) {']:
    old=body(x,begin,'\n}')
    marker='    memset(scriptModelThreads,0,sizeof(scriptModelThreads));'
    assert old.count(marker)==1
    changes.append((old,old.replace(marker,marker+'\n    memset(scriptPlaying,0,sizeof(scriptPlaying));')))
apply(x,changes+[('    if(ActorOverlap(pointer,size,scriptModelThreads,sizeof(scriptModelThreads)))return 1;',
                 '''    if(ActorOverlap(pointer,size,scriptModelThreads,sizeof(scriptModelThreads)))return 1;
    if(ActorOverlap(pointer,size,scriptPlaying,sizeof(scriptPlaying)))return 1;''')])
apply(h+'g_cod1_gsc_test.c',[
    ('            play->cursor=0;','            play->cursor=0;play->pending=0;\n            if(!G_Cod1ScriptPlayingSet(&q->entity,m))return 0;')])
v='game/cod1_gsc/'
for path,key,prefix in [
    ('gsc_fixture.h','GscEntityTreeNode gsc_runtime_entity_tree_node(','''typedef struct {
    uint64_t runtime,program,catalog,definition;
    unsigned index,nodes;
} GscEntityClock;
int gsc_runtime_entity_clock(const GscRuntime *,GscEntityClock,const GscAnimationCatalog *);'''),
    ('gsc_fixture.c','int gsc_runtime_entity_tree_matches(',read('runtime.inc')),
    ('gsc_session.h','GscEntityTreeNode gsc_session_entity_tree_node(','''int gsc_session_entity_clock(const GscSession *,uint64_t,int,uint64_t,uint64_t,GscEntityClock);'''),
    ('gsc_session.c','#include "gsc_session_r237_frame_buckets.inc"',read('session.inc'))]:
    apply(v+path,[(key,prefix+'\n'+key)])
play=h+'g_cod1_entity_playback.inc'
apply(play,[
    ('    state->clip=start?in.clip:0;', '    state->clip=start?in.clip:0;\n    if(!G_Cod1ScriptPlayingSet(&q->entity,model))return 0;'),
    (body(play,'/* The caller owns current physical'),read('phase.inc'))])
apply(h+'g_cod1_map_animation_namespace.inc',[('host={session,GscMapTreeInvoke};','host={session,GscMapTreeInvoke,GscPlaybackInvoke};')])
apply(h+'g_cod1_native_thread_frame.inc',[
    ('GscVehicleSessionFrame c;int decision;','GscVehicleSessionFrame c;GscPlaybackCursor playback={0};int decision;'),
    ('GSC53_CURRENT)&&GscProfilePhase53(c.session','GSC53_CURRENT)&&\n  GscPlaybackFrame(&playback,c.generation,NULL,error,cap)==1&&\n  GscProfilePhase53(c.session')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
