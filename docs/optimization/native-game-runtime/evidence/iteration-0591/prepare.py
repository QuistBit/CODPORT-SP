from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0591')
prev=w.parent/'iteration-0590'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0590/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0592' and b['source']['after']['sha256']=='626f3a27dcfabf0baf4f6046e6ac409360e96ae25c33d66c3ed7f8c977cb30d2'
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
# Drop the E0592 failure-only observers and verify the ordinary E0591 set.
ordinary=w.parent/'iteration-0589'/'candidate-src'
refset=json.loads(prior(589,'BUILD_INPUTS.json'))['source']['after']
reference=scan(ordinary)
assert aggregate(reference)==refset==b['source']['before']==b['observed']['ordinary_candidate']
diag_files={'src/game/g_main.c','src/game/g_cod1_player_lifetime.inc',h+'g_cod1_entity_links.inc',h+'g_cod1_script_model_thread.inc'}
assert {k for k,t in before.items() if reference.get(k)!=t}==diag_files
base=ordinary
for target in diag_files:
    assert 'E0592' not in read(base/target)
    if __name__!='verify':put(root/target,(base/target).read_bytes())

edit('src/game/g_cod1_player_lifetime.inc',
 ("/* A server command cannot infer a link from restored PS bytes. */",
  "/* Suppressing the user's input must not switch a live native player to\n * the legacy movement format. ClientSpawn runs its first command between\n * creation of the link history and completion of the spawn transaction.\n * This check cannot grant a completed lifetime or permit a link read. */\nint G_Cod1PlayerPauseMovement(gentity_t *e) {\n    int slot=Cod1PlayerLifeSlot(e);\n    C1PlayerLife *r;\n    if(slot<0 || g_reloading.integer!=RELOAD_SAVEGAME ||\n       !Cod1PlayerLifeDomain(slot) || !e->client ||\n       !Cod1PlayerLifeSelection(e,slot) ||\n       e->client->sess.sessionTeam==TEAM_SPECTATOR ||\n       e->client->ps.pm_type!=PM_NORMAL || e->client->cameraPortal ||\n       e->client->noclip || e->health<=0 ||\n       e->client->ps.stats[STAT_HEALTH]<=0)return 0;\n    r=cod1PlayerLife+slot;\n    if(!r->link.revision)return 0;\n    if(!r->pending)return Cod1PlayerLifeCompleted(&r->born)==r;\n    return Cod1PlayerLifeBound(e,r,slot) && r->spawn_entered && !r->spawn_returned &&\n        e->client->ps.persistant[PERS_SPAWN_COUNT]==r->expected_spawn;\n}\n\n/* A server command cannot infer a link from restored PS bytes. */"))
edit('src/game/g_cod1_player_lifetime.h',
 ("int G_Cod1PlayerLinkInput(gentity_t *);",
  "int G_Cod1PlayerPauseMovement(gentity_t *);\nint G_Cod1PlayerLinkInput(gentity_t *);"))
edit('src/game/g_active.c',
 ("#include \"g_cod1_player_lifetime.h\"",
  "#include \"g_cod1_player_lifetime.h\"\n#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n#include \"bg_cod1_stance.h\"\n#endif"),
 ("\tstatic int wolfkicktimer = 0;\n\tG_Cod1PlayerLifetimeActivity( ent );",
  "\tstatic int wolfkicktimer = 0;\n#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n    int cod1PauseStance=0;\n#endif\n\tG_Cod1PlayerLifetimeActivity( ent );"),
 ("\tif ( ( ( saveGamePending || !ent->aiCharacter ) && g_reloading.integer && ( g_reloading.integer != RELOAD_FAILED ) ) || client->cameraPortal ) {\n\n\t\tucmd->buttons = 0;",
  "\tif ( ( ( saveGamePending || !ent->aiCharacter ) && g_reloading.integer && ( g_reloading.integer != RELOAD_FAILED ) ) || client->cameraPortal ) {\n#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n        /* Preserve only the incoming movement format. Keep the command,\n         * action latches and all requested directions suppressed below. */\n        cod1PauseStance=ucmd->wbuttons & WBUTTON_COD1_STANCE;\n#endif\n\t\tucmd->buttons = 0;"),
 ("    if(!G_Cod1PlayerLinkInput(ent)){\n        G_Error(\"Stale player link at movement entry\");\n        return;\n    }",
  "    if(!G_Cod1PlayerLinkInput(ent)){\n        G_Error(\"Stale player link at movement entry\");\n        return;\n    }\n    if(cod1PauseStance && !pm.cmd.wbuttons && G_Cod1PlayerPauseMovement(ent)){\n        pm.cmd.wbuttons=cod1PauseStance;\n        pm.cmd.cod1StanceTemporary=0;\n    }"))
revision_headers=json.loads(prior(589,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
