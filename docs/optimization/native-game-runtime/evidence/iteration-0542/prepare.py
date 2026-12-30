from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0542')
prev=w.parent/'iteration-0541'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0541/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0543' and b['source']['after']['sha256']=='33211502daa6aeb9afdb1e601847177123de4a96eda15ad19c162a7d6b2acec8'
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
assert aggregate(before)==b['source']['after'] and len(before)==1939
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
edit('src/game/g_cod1_path_entity_registry.inc',
 (" float multipleWait,multipleRandom;",
  ''' GscEntityRef doorPeer;int doorStage,doorDue;
 float multipleWait,multipleRandom;'''),
 (" r->kind=!strcmp(ent->classname,\"script_origin\")",
  ''' r->kind=!strcmp(ent->classname,"func_door_rotating")?12:
  !strcmp(ent->classname,"script_origin")'''),
 (''' if(r->kind==2){
  r->spawnflags''',
  ''' if(r->kind==2||r->kind==12){
  r->spawnflags'''),
 ("static int Cod1EntityFlagRead(",
  '''static int Cod1DoorCurrent(const GscEntityRef*);
static int Cod1EntityFlagRead('''),
 (" if(r->kind==2&&!G_Cod1PathTriggerMultipleCurrent(&ref))return 0;",
  ''' if((r->kind==12||r->kind==13)&&!Cod1DoorCurrent(&ref))return 0;
 if(r->kind==2&&!G_Cod1PathTriggerMultipleCurrent(&ref))return 0;'''),
 ("else if(r->kind==2){if((uint32_t)e->r.contents",
  "else if(r->kind==2||r->kind==12||r->kind==13){if((uint32_t)e->r.contents"),
 ("#include \"g_cod1_path_sight.inc\"",
  inc('door.inc')+'#include "g_cod1_path_sight.inc"'))
edit('src/game/g_spawn.c',
 ("\t\tif ( !strcmp(ent->classname, \"info_grenade_hint\") )",
  '''		if (!strcmp(ent->classname,"func_door_rotating")&&Cod1DoorSpawn(ent))return qtrue;
		if ( !strcmp(ent->classname, "info_grenade_hint") )'''))
edit('src/game/g_mover.c',
 ("#include \"g_local.h\"",
  '''#include "g_local.h"
#include "g_cod1_path_entity_host.h"'''),
 ("void Think_MatchTeam( gentity_t *ent ) {",
  '''void Think_MatchTeam( gentity_t *ent ) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	if (G_Cod1PathDoorThink(ent,2)) return;
#endif'''),
 ('''void finishSpawningKeyedMover( gentity_t *ent ) {
	gentity_t       *slave;''',
  '''void finishSpawningKeyedMover( gentity_t *ent ) {
	gentity_t       *slave;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	if (G_Cod1PathDoorThink(ent,1)) return;
#endif'''),
 ("void Touch_DoorTrigger( gentity_t *ent, gentity_t *other, trace_t *trace ) {",
  '''void Touch_DoorTrigger( gentity_t *ent, gentity_t *other, trace_t *trace ) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	if (!G_Cod1PathDoorTouchCurrent(ent)) return;
#endif'''))
edit('src/game/g_cod1_path_entity_host.h',
 ("uint32_t G_Cod1TriggerMultipleContents(int);",
  '''int G_Cod1PathDoorScheduled(gentity_t *);
int G_Cod1PathDoorThink(gentity_t *,int);
int G_Cod1PathDoorTouchCurrent(gentity_t *);
uint32_t G_Cod1TriggerMultipleContents(int);'''))
edit('src/game/g_main.c',
 (" if(ent->think==G_Cod1SpawnPointThink){",
  " if(ent->think==G_Cod1SpawnPointThink||G_Cod1PathDoorScheduled(ent)){"))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==5,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
