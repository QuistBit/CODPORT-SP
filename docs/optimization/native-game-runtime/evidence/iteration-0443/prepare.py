"""E0445 isolated matched modules proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0443')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0440/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='73dbc9545ae7a6e6cd878efebef6f3e75ea3aa5c2673cab01f5b1abd5998c5a1'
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
assert list(map(int,(w/'old.txt').read_text().split()))==[1544,2248,1544,1928,1804,1540,40]
# The compiler uses two historical revisions in addition to the current header.
versions=['tools/source-revisions/'+rev+'/game/q_shared.h' for rev in ('118C','453A')]
for name in ['game/q_shared.h',*versions]:
    path=base/name if name in versions else base/'src'/name
    line=next(x for x in path.read_text(encoding='latin1').splitlines() if x.startswith('#define COD1_STATE_ABI '))
    change(name,[(line,'#define COD1_STATE_ABI 84 /* Linked player PS and paired snapshot codec. */'),
        ('} playerState_t;', '''    /* Native command mode is distinct from RTCW pm_type. No pointer or
     * parent allocation is carried in this snapshot. */
    int cod1LinkMode;
    vec3_t cod1LinkAngles;
} playerState_t;''')])
change('game/bg_cod1_actor_runtime.h',[('#define COD1_ACTOR_CGAME_ABI 59 /* R232: current animated turret tag query. */',
    '#define COD1_ACTOR_CGAME_ABI 60 /* Paired linked player PS. */')])
mark='{ PSF( cod1ViewHands ), 2 },'
change('qcommon/msg.c',[(mark,mark+'''
    { PSF( cod1LinkMode ), 8 },
    { PSF( cod1LinkAngles[0] ), 0 },
    { PSF( cod1LinkAngles[1] ), 0 },
    { PSF( cod1LinkAngles[2] ), 0 },''')])
mark='int G_Cod1PlayerLinkEndFrame(gentity_t *);'
change('game/g_cod1_player_lifetime.h',[(mark,mark+'\nvoid G_Cod1PlayerLinkInput(gentity_t *);')])
mark='\tmonsterslick = Pmove( &pm );'
change('game/g_active.c',[(mark,'''#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    G_Cod1PlayerLinkInput(ent);
#endif
'''+mark)])
p='game/g_cod1_player_lifetime.inc'
text=(base/'src'/p).read_text(encoding='utf-8')
old=text[text.index('/* This state is owned by the completed'):].rstrip()
tail=old[old.index('int G_Cod1PlayerLinkReady'):].replace('r->link.mode','r->client->ps.cod1LinkMode')
tail=tail.replace('    linked=G_Cod1EntityLinkPlayerBound(&r->born);','''    if(!e->client || r->client!=e->client || e->client!=level.clients+slot)return 0;
    linked=G_Cod1EntityLinkPlayerBound(&r->born);''')
tail=tail.replace('prior[3],position[3];','prior[3],position[3],angles[3];')
tail=tail.replace('!memcmp(ps->origin,t->prior','!memcmp(ps->cod1LinkAngles,t->angles,sizeof(t->angles)) &&\n        !memcmp(ps->origin,t->prior')
tail=tail.replace('    ++t->read.revision;', '    ++t->read.revision;\n    memcpy(t->angles,e->client->ps.cod1LinkAngles,sizeof(t->angles));')
tail=tail.replace('    memcpy(t.prior,ps->origin','    memcpy(t.angles,ps->cod1LinkAngles,sizeof(t.angles));\n    memcpy(t.prior,ps->origin')
change(p,[
    ('    float previous[3],scale[3],accumulated[3];\n    int mode;', '    float previous[3],scale[3];'),
    ('    /* The enclosing lifetime is zeroed on every begin and retirement. */','''    e->client->ps.cod1LinkMode=0;
    memset(e->client->ps.cod1LinkAngles,0,sizeof(e->client->ps.cod1LinkAngles));'''),
    ('prior.accumulated,r->link.accumulated','prior.accumulated,r->client->ps.cod1LinkAngles'),
    ('r->link.accumulated,next.accumulated','r->client->ps.cod1LinkAngles,next.accumulated'),
    (old,body('input.inc')+'\n\n'+tail)])
p='game/g_save.c'
src=(base/'src'/p).read_text(encoding='latin1')
a=src.index('void G_Save_Decode(')
b=src.index('\n}',a)+2
old=src[a:b]
new=old.replace('void G_Save_Decode','static int C1SaveDecodeBytes').replace(
    '\t\t\tmemset( out + outcount', '\t\t\tif(!count || count>outsize-outcount)return -1;\n\t\t\tmemset( out + outcount').replace(
    '\t\t\t// copy the data','\t\t\tif(!count || count>outsize-outcount || count>insize-incount)return -1;\n\t\t\t// copy the data')
new=new[:-1]+'''    return outcount;
}
void G_Save_Decode( byte *in, int insize, byte *out, int outsize ) {
    if(C1SaveDecodeBytes(in,insize,out,outsize)<0)G_Error("Invalid save data block");
}'''
a=src.index('int decodedSize;',src.index('void ReadClient('))
b=src.index('// convert any feilds',a)
mark='byte clientBuf[ 2 * sizeof( gclient_t ) ];'
change(p,[('#include "../game/g_local.h"','#include <stddef.h>\n#include "../game/g_local.h"'),(old,new),
    (mark,mark+'\n\n'+body('save.inc')),
    (src[a:b],'''if(!C1ClientReadBody(f,&temp,size)){
        G_Error("G_LoadGame: incompatible client record");
        return;
    }

    '''),
    ('memcpy( client, &temp, size );','memcpy( client, &temp, sizeof(temp) );'),
    ('if ( size != sizeof( gclient_t ) )','if ( !C1ClientSize(size) )')])
candidate=index(stage)
manifest={'revision_headers':{k:pin((stage/k).read_bytes()) for k in versions},'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
