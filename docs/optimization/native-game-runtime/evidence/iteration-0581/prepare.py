from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0581')
prev=w.parent/'iteration-0580'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0580/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0582' and b['source']['after']['sha256']=='841679a5327aa09f3d84e7cc4d7679ddb7e4686458469f3fccfedfb9a1eb3eb9'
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
assert aggregate(before)==b['source']['after'] and len(before)==1942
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
# Drop all six disposable observers before the ordinary change.
ordinary=w.parent/'iteration-0579'/'candidate-src'
refset=json.loads(prior(579,'BUILD_INPUTS.json'))['source']['after']
reference=scan(ordinary)
assert aggregate(reference)==refset==b['source']['before']==b['observed']['ordinary_candidate']
diag_files={'src/server/sv_game.c','src/server/sv_cod1_play_sample.inc','src/client/cl_cod1_keybinding.inc',
            'src/cgame/cg_cod1_keybinding.inc',h+'g_cod1_keybinding_host.inc',h+'g_cod1_script_record_visit.inc'}
assert {k for k,t in before.items() if reference.get(k)!=t}==diag_files
base=ordinary
for target in diag_files:
    assert 'E0582' not in read(base/target)
    if __name__!='verify':put(root/target,(base/target).read_bytes())
edit('src/game/bg_cod1_keybinding.h',
 ("#define COD1_KEYBINDING_WIRE_ABI 1u",
  "#define COD1_KEYBINDING_WIRE_ABI 1u\n/* Same layout. GAME to SV only, for the verified fresh-map pause. */\n#define COD1_KEYBINDING_STARTUP_ABI 2u"))
edit('src/game/g_cod1_player_lifetime.h',
 ("gentity_t *G_Cod1CompletedLocalPlayer( void );",
  "uint64_t G_Cod1BindingPauseCompletion(uint64_t epoch);\ngentity_t *G_Cod1CompletedLocalPlayer( void );"))
edit('src/game/g_save.c',
 ("#include \"g_cod1_player_lifetime.h\"",
  "#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n#include \"g_cod1_entity_host.h\"\n#endif\n#include \"g_cod1_player_lifetime.h\""),
 ("static gentity_t *G_PendingSavePlayer( int loadMode ) {",
  "#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n/* G_CheckPendingSaveGame also sets g_reloading on an ordinary start.\n * Only the no-restore path with the completed local ClientBegin can\n * identify that pause. No identity survives another pending load. */\nstatic struct {\n    cod1PlayerLifetime_t player;\n    int start,until;\n} cod1BindingPause;\nstatic void Cod1BindingPauseReset(void) {\n    memset(&cod1BindingPause,0,sizeof(cod1BindingPause));\n}\nstatic gentity_t *Cod1BindingPausePlayer(void) {\n    gentity_t *e=G_Cod1CompletedLocalPlayer();\n    GscEntityRef ref;\n    cod1PlayerLifetime_t life;\n    if(e && e==&g_entities[0] && !level.reloadDelayTime && !level.reloadPauseTime &&\n       G_Cod1EntityCapture(e,&ref) && !ref.slot &&\n       G_Cod1PlayerLifetimeRead(&ref,&life) && life.completion){\n        cod1BindingPause.player=life;\n        cod1BindingPause.start=level.time;\n    }\n    return e;\n}\nstatic void Cod1BindingPauseCommit(gentity_t *e) {\n    if(cod1BindingPause.player.completion && !saveGamePending && e==&g_entities[0] &&\n       cod1BindingPause.start==level.time && level.reloadPauseTime>level.time)\n        cod1BindingPause.until=level.reloadPauseTime;\n    else Cod1BindingPauseReset();\n}\nuint64_t G_Cod1BindingPauseCompletion(uint64_t epoch) {\n    const cod1PlayerLifetime_t *owner=&cod1BindingPause.player;\n    cod1PlayerLifetime_t life;\n    if(!epoch || !owner->completion || !cod1BindingPause.until ||\n       owner->entity.epoch!=epoch)return 0;\n    /* Player activity may advance, the completed spawn may not. */\n    if(saveGamePending || level.restarted || level.reloadDelayTime ||\n       level.reloadPauseTime!=cod1BindingPause.until || level.time<cod1BindingPause.start ||\n       level.time>cod1BindingPause.until || g_reloading.integer!=RELOAD_SAVEGAME ||\n       !G_Cod1GscNativeCampaignActive() || !G_Cod1PlayerLifetimeRead(&owner->entity,&life) ||\n       life.completion!=owner->completion || life.spawn_count!=owner->spawn_count ||\n       life.completed_time!=owner->completed_time || !g_entities[0].client ||\n       g_entities[0].client->ps.pm_type==PM_DEAD || g_entities[0].health<=0) {\n        Cod1BindingPauseReset();\n        return 0;\n    }\n    return owner->completion;\n}\n#endif\n\nstatic gentity_t *G_PendingSavePlayer( int loadMode ) {"),
 ("return G_Cod1CompletedLocalPlayer();",
  "return Cod1BindingPausePlayer();"),
 ("\ttrap_Cvar_Set( \"cg_norender\", \"1\" );",
  "#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n    Cod1BindingPauseReset();\n#endif\n\ttrap_Cvar_Set( \"cg_norender\", \"1\" );"),
 ("\t\ttrap_SendServerCommand( -1, \"rockandroll\\n\" );\n\t\tlevel.reloadPauseTime = level.time + 1100;",
  "\t\ttrap_SendServerCommand( -1, \"rockandroll\\n\" );\n\t\tlevel.reloadPauseTime = level.time + 1100;\n#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n        Cod1BindingPauseCommit(player);\n#endif"))
edit('src/game/gsc_host/g_cod1_keybinding_host.inc',
 ("static int GscTestKeyBindingQuery(",
  "/* The private startup wire ends at SV. VM and CGAME still exchange v1.\n * Keep the original result private until the completed spawn is rechecked. */\nstatic int GscTestKeyBindingTransfer(GscKeyBindingRequest *query,uint64_t epoch,uint64_t pause) {\n    GscKeyBindingRequest wire;\n    if(pause!=G_Cod1BindingPauseCompletion(epoch))return 0;\n    if(!pause)return trap_Cod1KeyBindingQuery(query);\n    wire=*query;\n    wire.abi=COD1_KEYBINDING_STARTUP_ABI;\n    if(trap_Cod1KeyBindingQuery(&wire)!=1 || wire.abi!=COD1_KEYBINDING_STARTUP_ABI ||\n       G_Cod1BindingPauseCompletion(epoch)!=pause)return 0;\n    wire.abi=COD1_KEYBINDING_WIRE_ABI;\n    *query=wire;\n    return 1;\n}\nstatic int GscTestKeyBindingQuery("),
 ("uint64_t epoch;int hostTime,accepted;",
  "uint64_t epoch,pause;int hostTime,accepted;"),
 ("accepted=trap_Cod1KeyBindingQuery(&result);",
  "pause=G_Cod1BindingPauseCompletion(epoch);\n    accepted=GscTestKeyBindingTransfer(&result,epoch,pause);"),
 ("trap_Cod1KeyBindingQuery(&validated)",
  "GscTestKeyBindingTransfer(&validated,epoch,pause)"),
 ("!keybinding_filled_same(&lease,&validated)||!keybinding_filled_same(&before,query)",
  "!keybinding_filled_same(&lease,&validated)||!keybinding_filled_same(&before,query)||\n        G_Cod1BindingPauseCompletion(epoch)!=pause"))
edit('src/server/sv_game.c',
 ("static qboolean SV_Cod1KeyBindingQuery(int low,int high) {\n    uint64_t raw;uintptr_t pointer;\n    if(!gvm||!gvm->dllHandle||!gvm->entryPoint||currentVM!=gvm||\n       sv.state!=SS_GAME||sv.restarting||!sv_gametype||sv_gametype->integer!=GT_SINGLE_PLAYER||\n       (sv_reloading&&sv_reloading->integer))return qfalse;\n    raw=(uint64_t)(uint32_t)low|((uint64_t)(uint32_t)high<<32);pointer=(uintptr_t)raw;\n    if((uint64_t)pointer!=raw||!pointer)return qfalse;\n    return CL_Cod1KeyBindingQuery((cod1KeyBindingQuery_t *)pointer);\n}",
  "extern qboolean CL_Cod1KeyBindingStartupQuery(cod1KeyBindingQuery_t *,int);\nstatic qboolean SV_Cod1BindingOwner(vm_t *owner,int serverId) {\n    return owner && owner==gvm && gvm->dllHandle && gvm->entryPoint && currentVM==gvm &&\n        sv.state==SS_GAME && !sv.restarting && sv_gametype && sv_gametype->integer==GT_SINGLE_PLAYER &&\n        sv.serverId==serverId;\n}\nstatic qboolean SV_Cod1BindingPause(vm_t *owner,int serverId) {\n    return SV_Cod1BindingOwner(owner,serverId) && serverId>0 &&\n        serverId==sv.restartedServerId && sv_reloading &&\n        sv_reloading->integer==RELOAD_SAVEGAME && !Cvar_VariableIntegerValue(\"savegame_loading\");\n}\nstatic qboolean SV_Cod1KeyBindingQuery(int low,int high) {\n    uint64_t raw;uintptr_t pointer;\n    vm_t *owner=gvm;\n    int serverId=sv.serverId;\n    cod1KeyBindingQuery_t *query,before,copy;\n    if(!SV_Cod1BindingOwner(owner,serverId))return qfalse;\n    raw=(uint64_t)(uint32_t)low|((uint64_t)(uint32_t)high<<32);pointer=(uintptr_t)raw;\n    if((uint64_t)pointer!=raw||!pointer)return qfalse;\n    query=(cod1KeyBindingQuery_t *)pointer;\n    if(!sv_reloading || !sv_reloading->integer)\n        return query->abi==COD1_KEYBINDING_WIRE_ABI ? CL_Cod1KeyBindingQuery(query) : qfalse;\n    if(!SV_Cod1BindingPause(owner,serverId) || query->abi!=COD1_KEYBINDING_STARTUP_ABI)return qfalse;\n    before=*query;copy=before;copy.abi=COD1_KEYBINDING_WIRE_ABI;\n    if(!CL_Cod1KeyBindingStartupQuery(&copy,serverId) || !SV_Cod1BindingPause(owner,serverId) ||\n       copy.abi!=COD1_KEYBINDING_WIRE_ABI || memcmp(query,&before,sizeof(before)))return qfalse;\n    copy.abi=COD1_KEYBINDING_STARTUP_ABI;\n    *query=copy;\n    return qtrue;\n}"))
edit('src/client/client.h',
 ("qboolean CL_Cod1KeyBindingQuery(cod1KeyBindingQuery_t *);",
  "qboolean CL_Cod1KeyBindingQuery(cod1KeyBindingQuery_t *);\nqboolean CL_Cod1KeyBindingStartupQuery(cod1KeyBindingQuery_t *,int);"))
edit('src/client/cl_cod1_keybinding.inc',
 ("static int CL_Cod1KeyBindingDomainReady(int inspectBindings) {",
  "/* During the fresh GAME pause, CG_INIT can precede the first snapshot.\n * This scope exists only around the dedicated, synchronous VM call. */\nstatic struct {\n    int serverId,state;\n    uint64_t generation,operation;\n    unsigned phase;\n    vm_t *owner;\n} cl_bindingPause;\nstatic int CL_Cod1BindingState(void) {\n    if(!cl_bindingPause.serverId)return cls.state==CA_ACTIVE;\n    return (cls.state==CA_ACTIVE || cls.state==CA_PRIMED) &&\n        (int)cls.state==cl_bindingPause.state && cl.serverId==cl_bindingPause.serverId &&\n        cgvm==cl_bindingPause.owner && cl_cod1KeyBindingGeneration==cl_bindingPause.generation;\n}\nstatic int CL_Cod1KeyBindingDomainReady(int inspectBindings) {"),
 ("cls.state!=CA_ACTIVE||!cls.cgameStarted",
  "!CL_Cod1BindingState()||!cls.cgameStarted"),
 ("    if(query->cgame_generation)return",
  "    if(cl_bindingPause.serverId && (query->operation_id!=cl_bindingPause.operation ||\n       query->phase!=cl_bindingPause.phase))return qfalse;\n    if(query->cgame_generation)return"),
 ("qboolean CL_Cod1KeyBindingQuery(cod1KeyBindingQuery_t *query) {",
  "static qboolean CL_Cod1KeyBindingSubmit(cod1KeyBindingQuery_t *query) {"),
 ("    *query=reply;return qtrue;\n}",
  "    *query=reply;return qtrue;\n}\nqboolean CL_Cod1KeyBindingQuery(cod1KeyBindingQuery_t *query) {\n    if(cl_bindingPause.serverId)return qfalse;\n    return CL_Cod1KeyBindingSubmit(query);\n}\nqboolean CL_Cod1KeyBindingStartupQuery(cod1KeyBindingQuery_t *query,int serverId) {\n    qboolean accepted;\n    if(!query || !query->operation_id || cl_bindingPause.serverId || serverId<=0 ||\n       serverId!=cl.serverId || !cl_cod1KeyBindingGeneration || !cgvm)return qfalse;\n    cl_bindingPause.serverId=serverId;\n    cl_bindingPause.state=(int)cls.state;\n    cl_bindingPause.owner=cgvm;\n    cl_bindingPause.generation=cl_cod1KeyBindingGeneration;\n    cl_bindingPause.operation=query->operation_id;\n    cl_bindingPause.phase=query->phase;\n    accepted=CL_Cod1KeyBindingSubmit(query);\n    memset(&cl_bindingPause,0,sizeof(cl_bindingPause));\n    return accepted;\n}"))
revision_headers=json.loads(prior(579,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==10,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
