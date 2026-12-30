from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0502')
prev=w.parent/'iteration-0501'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0501/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1937
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
server='src/server/'
game='src/game/'
edit(h+'g_cod1_actor_generic_host.inc',
 ('} C1BodyPose;', '} C1BodyPose;\n'+inc('pose_decl.inc')),
 (' int poseBusy,poseCancelled;', ' int poseBusy,poseCancelled;\n C1PoseOwner publication;'),
 (' memset(cod1MapTrees.pose,0,sizeof(cod1MapTrees.pose));',''' memset(cod1MapTrees.pose,0,sizeof(cod1MapTrees.pose));
 memset(&cod1MapTrees.publication,0,sizeof(cod1MapTrees.publication));'''))
owner='/* Private storage consumer only.'
edit(h+'g_cod1_entity_host.c',(owner,inc('pose_transfer.inc')+'\n'+owner))
edit(game+'g_cod1_entity_host.h',('void G_Cod1ActorPublishAnimClocks(void);','void G_Cod1ActorPublishAnimClocks(void);\nint G_Cod1PublishPoseFields(int now);'))
edit(game+'g_public.h',('#define COD1_XANIM_PUBLISH_API 0x58410101','''#define COD1_XANIM_PUBLISH_API 0x58410101
/* Private negotiated GAME_COD1_XANIM_PUBLISH subcommand. Mode 3
 * transfers raw pose fields after the due loop and before send. */
#define COD1_POSE_FIELDS_API 0x50530101'''))
edit(game+'g_main.c',('case GAME_COD1_XANIM_PUBLISH:', '''case GAME_COD1_XANIM_PUBLISH:
        if (arg1 == COD1_POSE_FIELDS_API) {
            if (!arg0) return COD1_POSE_FIELDS_API;
            return arg0 == 3 && g_frameSliceStage == G_FRAME_CLOSED &&
                !g_scriptSliceEntered && G_ReserveBoundary() && G_Cod1PublishPoseFields(arg2);
        }'''))
edit(server+'server.h',('void SV_SetXAnimPublishSupport( qboolean supported );','void SV_SetXAnimPublishSupport( qboolean supported );\nvoid SV_SetPoseFieldsSupport( qboolean supported );'))
edit(server+'sv_game.c',('SV_SetXAnimPublishSupport( gvm->dllHandle', '''SV_SetPoseFieldsSupport( gvm->dllHandle && gvm->entryPoint &&
        VM_Call(gvm,GAME_COD1_XANIM_PUBLISH,0,COD1_POSE_FIELDS_API)==COD1_POSE_FIELDS_API );
    SV_SetXAnimPublishSupport( gvm->dllHandle'''))
edit(server+'sv_main.c',
 ('static qboolean svXAnimPublish, svXAnimNeedsPublish;', '''static qboolean svXAnimPublish, svXAnimNeedsPublish;
static qboolean svPoseSupported, svPosePublished;
void SV_SetPoseFieldsSupport(qboolean supported) {
    svPoseSupported = supported;
    svPosePublished = qfalse;
}'''),
 ('svXAnimPublish = svXAnimNeedsPublish = qfalse;', '''svXAnimPublish = svXAnimNeedsPublish = qfalse;
    SV_SetPoseFieldsSupport(qfalse);'''),
 ('if ( svXAnimPublish && advanced ) svXAnimNeedsPublish = qtrue;', '''/* Separate from the post-send XAnim transfer. Retries with no new
     * completed simulation keep the previous pose publication. */
    if ( advanced && svPoseSupported )
        svPosePublished = VM_Call(gvm,GAME_COD1_XANIM_PUBLISH,3,COD1_POSE_FIELDS_API,svs.time)==1;
    if ( svXAnimPublish && advanced ) svXAnimNeedsPublish = qtrue;'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1937 and len(changes)==8,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
