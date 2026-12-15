from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0537')
prev=w.parent/'iteration-0536'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0536/BUILD_INPUTS.json').read_bytes())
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
probes=block(h+'g_cod1_gsc_test.c','    if((gscTestEntityMode==30 ||','    if((gscTestEntityMode==40||')
assert probes.count("GscTestCreateMode40(&host,error")==4
edit('src/game/gsc_host/g_cod1_gsc_test.c',
 ('''static int TrainingFactoryPrepare(void *unused,const GscActorSpawnRequest *q,GscActorSpawnTicket *ticket,int *created,char *error,size_t size){
 return G_Cod1ActorFactoryPrepareSession(gscTestSession,gscTestId,q,ticket,created,error,size);
}
static int TrainingFactoryFinish(void *unused,const GscActorSpawnTicket *ticket,int published,char *error,size_t size){
 return G_Cod1ActorFactoryFinishSession(gscTestSession,gscTestId,ticket,published,error,size);
}
static GscSession *GscTestCreateMode40(const GscSessionHost *host,
    char *error,size_t capacity) {
    GscSession *session;GscScriptSoundHost sound;
    GscActorSpawnHost factory={NULL,TrainingFactoryPrepare,TrainingFactoryFinish};
    int rigs=gscTestEntityMode==43&&G_Cod1GscFeature47(C1CP47_F_RIGS)==1;''',
  '''static int GscActorFactoryPrepare(void *unused,const GscActorSpawnRequest *q,GscActorSpawnTicket *ticket,int *created,char *error,size_t size){
 return G_Cod1ActorFactoryPrepareSession(gscTestSession,gscTestId,q,ticket,created,error,size);
}
static int GscActorFactoryFinish(void *unused,const GscActorSpawnTicket *ticket,int published,char *error,size_t size){
 return G_Cod1ActorFactoryFinishSession(gscTestSession,gscTestId,ticket,published,error,size);
}
static GscSession *GscTestCreateMode40(const GscSessionHost *host,int mapActors,
    char *error,size_t capacity) {
    GscSession *session;GscScriptSoundHost sound;
    GscActorSpawnHost factory={NULL,GscActorFactoryPrepare,GscActorFactoryFinish};
    int spawn=gscTestEntityMode==43&&(mapActors||G_Cod1GscFeature47(C1CP47_F_RIGS)==1);'''),
 ('''        (rigs||gscTestEntityMode==45)?G_Cod1SpawnerPoseEntityHost():G_Cod1EntityHost(),G_Cod1EntityAccessHost(),
        gscTestEntityMode==45?GscTestSpawnerPoseControlHost():rigs?G_Cod1SpawnerPoseControlHost():G_Cod1EntityControlHost(),
        G_Cod1EntityCollectionHost(),G_Cod1EntityPredicateHost(),rigs?&factory:NULL,''',
  '''        (spawn||gscTestEntityMode==45)?G_Cod1SpawnerPoseEntityHost():G_Cod1EntityHost(),G_Cod1EntityAccessHost(),
        gscTestEntityMode==45?GscTestSpawnerPoseControlHost():spawn?G_Cod1SpawnerPoseControlHost():G_Cod1EntityControlHost(),
        G_Cod1EntityCollectionHost(),G_Cod1EntityPredicateHost(),spawn?&factory:NULL,'''),
 ('''/* 1 selects existing map services and constructor plan. 0 leaves a separate
 * declaration, specialised owner or probe alone. -1 refuses stale input. */
static int GscProgramMapActors(const char*path){
 GscDeclarationSelectionSeal seal;
 if(!gscTestPreparingEarly||gscTestEntityMode!=43||gscTestTurret.selected)return 0;
 if(!GscProgramHas(C1CP47_K_ROOT,path))return -1;
 if(gscTestEarlyProgram.declarationTrees[0]||!GscProgramHas(C1CP47_F_GRAPH_STARTUP,"1"))return 0;
 if(!GscProgramHas(C1CP47_F_BSP_CONSTRUCT,"1")||!GscProgramHas(C1CP47_F_CLIENT_STARTUP,"1")||
    !GscProgramHas(C1CP47_F_ENABLE,"1")||!GscProgramHas(C1CP47_F_MODE,"43")||
    !GscProgramHas(C1CP47_F_ACTOR_PREFIX,"1")||!GscProgramHas(C1CP47_F_AI_ARRAYS,"1")||
    !GscProgramHas(C1CP47_F_DELETE,"1"))return 0;
 if(strncmp(path,"maps/",5))return 0;
 if(!C1CP47_ProgramPair(GscProgramOption(C1CP47_K_MAP),path))return -1;
 GscDeclarationSelectionCapture(&seal);
 return GscDeclarationSelectionCurrent(&seal)?1:-1;
}''',
  '''/* 1 selects existing map services and constructor plan. 0 leaves a separate
 * declaration, specialised owner or probe alone. -1 refuses stale input. */
/* Pure read of the early configuration. The same test runs again on the
 * allocated Session before it can compile or dispatch any script. */
static int GscProgramMapActorProfile(const char*path){
 if(!gscTestPreparingEarly||gscTestEntityMode!=43||gscTestTurret.selected)return 0;
 if(!GscProgramHas(C1CP47_K_ROOT,path))return -1;
 if(gscTestEarlyProgram.declarationTrees[0]||!GscProgramHas(C1CP47_F_GRAPH_STARTUP,"1"))return 0;
 if(!GscProgramHas(C1CP47_F_BSP_CONSTRUCT,"1")||!GscProgramHas(C1CP47_F_CLIENT_STARTUP,"1")||
    !GscProgramHas(C1CP47_F_ENABLE,"1")||!GscProgramHas(C1CP47_F_MODE,"43")||
    !GscProgramHas(C1CP47_F_ACTOR_PREFIX,"1")||!GscProgramHas(C1CP47_F_AI_ARRAYS,"1")||
    !GscProgramHas(C1CP47_F_DELETE,"1"))return 0;
 if(strncmp(path,"maps/",5))return 0;
 if(!C1CP47_ProgramPair(GscProgramOption(C1CP47_K_MAP),path))return -1;
 return 1;
}
static int GscProgramMapActors(const char*path){
 GscDeclarationSelectionSeal seal;
 int selected=GscProgramMapActorProfile(path);
 if(selected!=1)return selected;
 GscDeclarationSelectionCapture(&seal);
 return GscDeclarationSelectionCurrent(&seal)?1:-1;
}'''),
 ('''    if((gscTestEntityMode==40||(gscTestEntityMode==41||(gscTestEntityMode==42||gscTestEntityMode==43)))) {
        gscTestSession=GscTestCreateMode40(&host,error,sizeof(error));''',
  '''    if((gscTestEntityMode==40||(gscTestEntityMode==41||(gscTestEntityMode==42||gscTestEntityMode==43)))) {
        int profile=GscProgramMapActorProfile(path);
        if(profile<0){G_Printf("[Campaign] map Actor configuration refused before Session creation\\n");GscTestDrop();GscTestLeave();return;}
        gscTestSession=GscTestCreateMode40(&host,profile,error,sizeof(error));'''),
 ("if(gscTestSession&&(mapActors=GscProgramMapActors(path))<0)",
  "if(gscTestSession&&((mapActors=GscProgramMapActors(path))<0||mapActors!=profile))"),
 (probes,probes.replace("GscTestCreateMode40(&host,error","GscTestCreateMode40(&host,0,error")))
edit(h+'g_cod1_actor_scripted_controller.inc',
 ("4D7E0 absent/numeric target, immediately-returning INIT branch.",
  "4D7E0 after current target selection, immediately-returning INIT branch."))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
