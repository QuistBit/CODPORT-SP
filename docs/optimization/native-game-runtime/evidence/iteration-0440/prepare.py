"""E0442 isolated GAME proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0440')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0439/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='6280129b7ba62d2e1beba3a6258a2914e0adcba1af729af1536f37770cc325de'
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
p='game/g_cod1_entity_host.h'
mark='void G_Cod1EntityLinkOriginBorn(const GscEntityRef*);'
change(p,[(mark,mark+'''
void G_Cod1EntityLinkPlayerBorn(const GscEntityRef *);
int G_Cod1EntityLinkPlayerBound(const GscEntityRef *);
int G_Cod1EntityLinkPlayerVisit(const GscEntityRef *,uint64_t,
        int (*)(void *,const float *),void *);''')])
mark='void G_Cod1PlayerLifetimeActivity(gentity_t*);'
change('game/g_cod1_player_lifetime.h',[(mark,mark+'''
int G_Cod1PlayerLinkReady(const GscEntityRef *);
int G_Cod1PlayerLinkEndFrame(gentity_t *);''')])
mark='    memcpy(position,next.position,sizeof(next.position));\n    return 1;\n}'
change('game/g_cod1_player_lifetime.inc',[
    ('    float previous[3],scale[3],accumulated[3];','    float previous[3],scale[3],accumulated[3];\n    int mode;'),
    (' r->pending=0;r->activity=activity;r->receipt=result;',' r->pending=0;r->activity=activity;r->receipt=result;\n if(r->link.revision)G_Cod1EntityLinkPlayerBorn(&r->born);'),
    (mark,mark+'\n\n'+body('tail.inc'))])
mark='static int EntityLinkContext('
change('game/gsc_host/g_cod1_entity_links.inc',[
    (' return e->classname&&!strcmp(e->classname,"script_origin")',' if(r->slot<MAX_CLIENTS)return G_Cod1PlayerLinkReady(r);\n return e->classname&&!strcmp(e->classname,"script_origin")'),
    (mark,body('visit.inc')+'\n'+mark),
    (' childBefore=g_entities[q.child.slot];parentBefore=g_entities[q.parent.slot];',''' childBefore=g_entities[q.child.slot];parentBefore=g_entities[q.parent.slot];
 if(!q.explicit_offsets && q.child.slot<MAX_CLIENTS){
    feet=childBefore.client->ps.mins[2];
    memcpy(bindOrigin,childBefore.r.currentOrigin,12);
    bindOrigin[2]+=feet;
    if(!C1EL_Finite(bindOrigin,3))goto done;
 }'''),
    (' if(cod1EntityLinkHeads[q.parent.slot]&&',' if(!q.explicit_offsets && q.child.slot<MAX_CLIENTS && childBefore.client->ps.mins[2]!=feet)goto done;\n if(cod1EntityLinkHeads[q.parent.slot]&&'),
    ('float frame[12],local[12];int ok=0,limit=0;', 'float frame[12],local[12],bindOrigin[3],feet=0;int ok=0,limit=0;'),
    ('q.explicit_offsets?q.origin:childBefore.r.currentOrigin,','q.explicit_offsets?q.origin:(q.child.slot<MAX_CLIENTS?bindOrigin:childBefore.r.currentOrigin),')])
mark='\t// burn from lava, etc\n\tP_WorldEffects( ent );'
change('game/g_active.c',[(mark,'''#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(!G_Cod1PlayerLinkEndFrame(ent)){
        G_Error("CoD player link lost frame or entity ownership");
        return;
    }
#endif
'''+mark)])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
