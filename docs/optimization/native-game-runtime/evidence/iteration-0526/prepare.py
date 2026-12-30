from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0526')
prev=w.parent/'iteration-0525'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0525/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1938
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]

edit(h+'g_cod1_actor_registry.inc',(
'''    int32_t activation;
    uint64_t serial;
    GscEntityRef owner;
    uint32_t actorIndex, kind;''',
'''    int32_t activation;
    /* 200892A0, script field 4008. Sentient +30, shared by Actor and
     * player. Reserve and retirement clear this value with the whole row. */
    int32_t ignoreMe30;
    uint64_t serial;
    GscEntityRef owner;
    uint32_t actorIndex, kind;'''))
edit('src/game/g_cod1_player_lifetime.h',('int G_Cod1PlayerLifetimeRead(',
'''int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*,uint64_t);
int G_Cod1PlayerLifetimeRead('''))
edit('src/game/g_cod1_player_lifetime.inc',('int G_Cod1PlayerLifetimeRead(',
'''/* A second reservation can have the same entity generation. Require the
 * actual connection that owns the completed spawn, even for a field read. */
int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*ref,uint64_t serial){
    C1PlayerLife *r;
    if(!ref || !serial || ref->slot)return 0;
    r=Cod1PlayerLifeCompleted(ref);
    return r && r->connection==serial && G_Cod1PlayerSentientCurrent(ref,serial);
}
int G_Cod1PlayerLifetimeRead('''))
access='''/* GAME 417A9 / 41AA9 dereference entity +10C. No actor state,
 * health or enemy test here. The checked lease names the physical row.
 * Neither a detached player nor a recycled connection may supply it. */
static cod1SentientRecord_t *ScriptSentientOwner(const GscEntityRef *ref){
    cod1ActorLease_t lease;
    if(!cod1EntityReady || level.spawning || level.restarted ||
       !SentientLeaseForEntity(ref,&lease))return NULL;
    if(lease.kind==COD1_ACTOR_LEASE_PLAYER &&
       !G_Cod1PlayerLifetimeOwnsSentient(ref,lease.serial))return NULL;
    return cod1Sentients+lease.sentientIndex;
}
static int ScriptSentientProtected(const void *p,size_t n){
    return G_Cod1EntityStorageProtected(p,n) ||
        ActorOverlap(p,n,cod1Actors,sizeof(cod1Actors)) ||
        ActorOverlap(p,n,cod1Sentients,sizeof(cod1Sentients)) ||
        ActorOverlap(p,n,cod1ActorByEntity,sizeof(cod1ActorByEntity)) ||
        ActorOverlap(p,n,cod1SentientByEntity,sizeof(cod1SentientByEntity)) ||
        ActorOverlap(p,n,g_entities,sizeof(gentity_t)*MAX_GENTITIES) ||
        ActorOverlap(p,n,g_clients,sizeof(gclient_t)*MAX_CLIENTS) ||
        ActorOverlap(p,n,&level,sizeof(level));
}
'''
edit(h+'g_cod1_actor_script_fields.inc',
('static int ActorScriptFieldReadSelected(',access+'static int ActorScriptFieldReadSelected('),
('    if(!(runtime?ActorPoseLease(input,&lease):ActorScriptLease(input,&lease))&&',
'''    if(!Q_stricmp(name,"ignoreme")){
        const cod1SentientRecord_t *s;
        if(ScriptSentientProtected(out,sizeof(*out)) || ScriptSentientProtected(error,size))return 0;
        s=ScriptSentientOwner(input);
        if(!s){EntityError(error,size,"ignoreme requires the current sentient");return 0;}
        memset(&copy,0,sizeof(copy));copy.type=5;copy.integer=s->ignoreMe30;
        *out=copy;return 1;
    }
    if(!(runtime?ActorPoseLease(input,&lease):ActorScriptLease(input,&lease))&&'''),
('''    copy=*value;
    if(!Q_stricmp(name,"allowdeath")){''',
'''    if(!Q_stricmp(name,"ignoreme")){
        int32_t v;
        cod1SentientRecord_t *s;
        if(ScriptSentientProtected(error,size))return 0;
        s=ScriptSentientOwner(input);
        if(!s){EntityError(error,size,"ignoreme requires the current sentient");return 0;}
        if(!ActorScriptInteger(value,&v)){
            EntityError(error,size,"ignoreme requires a numeric int32 value");return 0;
        }
        s->ignoreMe30=v;return 1;
    }
    copy=*value;
    if(!Q_stricmp(name,"allowdeath")){'''))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
