from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0505')
prev=w.parent/'iteration-0504'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0504/BUILD_INPUTS.json').read_bytes())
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
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
game='src/game/'
f=game+'g_client.c'
t=read(base/f)
a=t.index('#if defined(COD1_GSC_TEST_WIP)',t.index('BG_PlayerStateToEntityState( &client->ps, &ent->s, qtrue );',t.index('void ClientSpawn( gentity_t *ent ) {')))
if 'Selected native SP playerinit' not in t[a:a+200]:
 a=t.rindex('#if defined(COD1_GSC_TEST_WIP)',0,t.index('Selected native SP playerinit'))
z=t.index('#endif\n',a)+len('#endif\n')
assert 'G_Cod1TurretShotPlayerBegin' in t[a:z]
t=sub(t[:a]+t[z:],'#include "g_cod1_turret_shot.h"\n','')
t=sub(t,'\tclient->pers.connected = CON_CONNECTING;\n','''\tclient->pers.connected = CON_CONNECTING;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\tif ( !isBot && G_Cod1LocalPlayerBody(clientNum) && !Cod1PlayerLifeConnect(ent) ) {
\t\tG_Error("CoD SP player allocation refused at connect");
\t\treturn "Player allocation failed";
\t}
#endif
''')
a=t.index('void ClientBegin( int clientNum ) {')
z=t.index('\tclient->pers.connected = CON_CONNECTED;',a)
m=t[a:z]
m=sub(m,'\tuint64_t cod1LifeBegin;','''\tuint64_t cod1LifeBegin;
\tint cod1Local = G_Cod1LocalPlayerBody(clientNum);''')
m=sub(m,'\tG_Cod1PlayerLifetimeRetire( ent );','''#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\tif ( !cod1Local ) G_Cod1PlayerLifetimeRetire( ent );
#endif''')
m=sub(m,'\tcod1LifeBegin = Cod1PlayerLifeBegin( ent );','''\tcod1LifeBegin = cod1Local ? Cod1PlayerLifeContinue(ent) : Cod1PlayerLifeBegin(ent);
\tif ( cod1Local && !cod1LifeBegin ) {
\t\tG_Error("CoD SP player connection missing at begin");
\t\treturn;
\t}''')
a1=m.index('\t#if defined(COD1_GSC_TEST_WIP)',m.index('trap_UnlinkEntity'))
m=m[:a1]+'''#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\tif ( cod1Local ) {
\t\tif ( !Cod1PlayerLifeBeginCurrent(ent,cod1LifeBegin) ) {
\t\t\tG_Error("CoD SP player connection retired during unlink");
\t\t\treturn;
\t\t}
\t} else
#endif
\t{
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\t\tCod1PlayerLifeExpectBirth( ent, cod1LifeBegin );
#endif
\t\tG_InitGentity( ent );
\t\tent->client = client;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\t\tCod1PlayerLifeBind( ent, cod1LifeBegin );
#endif
\t}
\tent->touch = 0;
\tent->pain = 0;

'''
t=t[:a]+m+t[z:]
a=t.index('void ClientDisconnect( int clientNum ) {')
m=t[a:]
m=sub(m,'\tent = g_entities + clientNum;\n\tG_Cod1PlayerLifetimeRetire( ent );','''\tent = g_entities + clientNum;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\tGscEntityRef cod1Leaving;
\tint cod1Local = G_Cod1LocalPlayerBody(clientNum) && G_Cod1EntityMapEpoch() && ent->inuse;
\tif ( cod1Local && !G_Cod1EntityCapture(ent,&cod1Leaving) ) {
\t\tG_Error("CoD SP missing allocation at disconnect");
\t\treturn;
\t}
#endif
\tG_Cod1PlayerLifetimeRetire( ent );''')
m=sub(m,'\ttrap_UnlinkEntity( ent );\n\tent->s.modelindex = 0;','''#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\tif ( cod1Local && !G_Cod1EntitySameAllocation(&cod1Leaving) ) return;
#endif
\ttrap_UnlinkEntity( ent );
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\tif ( cod1Local && (!G_Cod1EntityFree(&cod1Leaving) ||
\t                    !G_Cod1EntitySameAllocation(&cod1Leaving)) ) {
\t\tG_Error("CoD SP allocation retired during disconnect");
\t\treturn;
\t}
#endif
\tent->s.modelindex = 0;''')
put(root/f,(t[:a]+m).encode())
old=game+'g_cod1_turret_shot.h'
assert read(base/old).count('G_Cod1TurretShotPlayerBegin')==1
if __name__!='verify' and (root/old).exists():
 assert (root/old).read_bytes()==(base/old).read_bytes()
 (root/old).unlink()
assert not (root/old).exists()
f=h+'g_cod1_turret_shot_host.inc'
t=read(base/f)
a=t.index('/* Original playerinit14800')
z=t.index('typedef struct {int inuse,linked',a)
put(root/f,(t[:a]+'''static int TurretShotSentient(const GscEntityRef*ref,cod1ActorLease_t*lease,int*team){
    unsigned value;
    if(!SentientLeaseForEntity(ref,lease))return 0;
    value=cod1Sentients[lease->sentientIndex].defaults.team;
    if(value<1||value>3)return 0;
    *team=(int)value;return 1;
}
'''+t[z:]).encode())
edit(game+'g_cod1_player_lifetime.h',('int G_Cod1StartupPlayerEvent(','''/* Internal owner contract for the pending Connect, never a VM permission. */
int G_Cod1PlayerLifetimeConnecting(const GscEntityRef*);
uint64_t G_Cod1PlayerSentientConnect(const GscEntityRef*);
int G_Cod1PlayerSentientCurrent(const GscEntityRef*,uint64_t);
int G_Cod1StartupPlayerEvent('''))
edit(game+'g_cod1_player_lifetime.inc',
 ('uint64_t pending,epoch,activity;','uint64_t pending,epoch,activity,connection;\n int connecting,beginEntered;'),
 ('private ClientBegin transaction','private Connect/Begin transaction'),
 ('static uint64_t Cod1PlayerLifeSpawnEntered(',inc('life.inc')+'static uint64_t Cod1PlayerLifeSpawnEntered('),
 ('if(!Cod1PlayerLifeBound(e,r,slot)||r->spawn_entered','if((r->connection&&!r->beginEntered)||!Cod1PlayerLifeBound(e,r,slot)||r->spawn_entered'))
edit(h+'g_cod1_actor_registry.inc',
 ('static int ActorOwnerAllowed(', 'enum { C1_OWNER_CONNECT=2 };\nstatic int ActorOwnerAllowed('),
 ('e->client->pers.connected == CON_CONNECTED && !e->client->ps.aiChar &&',
 '''( player==C1_OWNER_CONNECT ?
            (!ref->slot && e->client->pers.connected==CON_CONNECTING) :
            e->client->pers.connected==CON_CONNECTED ) && !e->client->ps.aiChar &&'''),
 ('#include "g_cod1_actor_observation.inc"',inc('owner.inc')+'#include "g_cod1_actor_observation.inc"'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1937 and len(changes)==5,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,removed={old:before[old]}),indent=2)+'\n').encode())
print(aggregate(after))
