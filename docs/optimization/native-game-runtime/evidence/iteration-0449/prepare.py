"""E0451 isolated matched modules proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0449')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0447/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='f927c56cef8583659a79f6912c889ff37794e2bebd8e9c599d0dafad920e7e77'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path(name) if name.startswith('tools/') else Path('src')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
def body(k):return (e/k).read_text(encoding="utf-8-sig").rstrip()
versions=['tools/source-revisions/'+rev+'/game/q_shared.h' for rev in ('118C','453A')]
for name in versions:assert (base/name).read_bytes()==(base/'src/game/q_shared.h').read_bytes()
for name in ['game/q_shared.h']+versions:
    change(name,[('#define COD1_STATE_ABI 84 /* Linked player PS and paired snapshot codec. */',
                  '#define COD1_STATE_ABI 85 /* Body yaw and body pitch in playerState_t. */'),
                 ('#define COD1_STATE_PROTOCOL 59 /* usercmd includes temporary stance intent */',
                  '#define COD1_STATE_PROTOCOL 60 /* Shared player orientation in snapshots. */'),
                 ('} playerState_t;', '''    /* The camera pitch centre above is independent of the body.
     * Contact samples belong to the current query, not this snapshot. */
    float cod1ProneYaw;
    float cod1ProneBodyPitch;
} playerState_t;''')])
change('game/bg_cod1_actor_runtime.h',[('#define COD1_ACTOR_CGAME_ABI 60 /* Paired linked player PS. */',
    '#define COD1_ACTOR_CGAME_ABI 61 /* Paired player orientation PS. */')])
mark='{ PSF( cod1LinkAngles[2] ), 0 },'
change('qcommon/msg.c',[(mark,mark+'''
    { PSF( cod1ProneYaw ), 0 },
    { PSF( cod1ProneBodyPitch ), 0 },''')])
path='game/bg_cod1_prone_pitch.h'
old=(base/'src'/path).read_text(encoding="latin1")
mark=old[old.index('static void BG_Cod1PronePitchReset'):old.index('static void BG_Cod1PronePitchClamp')].rstrip()
change(path,[(mark,body('pitch.inc'))])
change('game/g_save.c',[
    ('enum { C1_OLD_PS=1544, C1_OLD_CLIENT=2248 };','enum { C1_OLD_PS=1544, C1_OLD_CLIENT=2248, C1_LINK_PS=1560, C1_LINK_CLIENT=2264 };'),
    ('sizeof(playerState_t)==C1_OLD_PS+16','offsetof(playerState_t,cod1ProneYaw)==C1_LINK_PS &&\n    sizeof(playerState_t)==C1_OLD_PS+24'),
    ('1928+16 && sizeof(gclient_t)==C1_OLD_CLIENT+16','1928+24 && sizeof(gclient_t)==C1_OLD_CLIENT+24'),
    ('|| size==C1_OLD_CLIENT;', '|| size==C1_OLD_CLIENT || size==C1_LINK_CLIENT;'),
    ('''    if(size==C1_OLD_CLIENT) {
        memmove(bytes+sizeof(playerState_t),bytes+C1_OLD_PS,C1_OLD_CLIENT-C1_OLD_PS);
        memset(bytes+C1_OLD_PS,0,sizeof(playerState_t)-C1_OLD_PS);
    }''','''    if(size!=sizeof(gclient_t)) {
        int prior=size==C1_OLD_CLIENT?C1_OLD_PS:C1_LINK_PS;
        memmove(bytes+sizeof(playerState_t),bytes+prior,size-prior);
        memset(bytes+prior,0,sizeof(playerState_t)-prior);
        /* No body yaw or pitch in these layouts. Recover support in
         * ordinary movement, never give this record link authority. */
        temp->ps.cod1PronePitchValid=0;
    }''')])
candidate=index(stage)
manifest={'revision_headers':{k:pin((stage/k).read_bytes()) for k in versions},'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
