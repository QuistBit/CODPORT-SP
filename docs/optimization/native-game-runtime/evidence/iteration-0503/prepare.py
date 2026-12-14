from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0503')
prev=w.parent/'iteration-0502'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0502/BUILD_INPUTS.json').read_bytes())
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
game='src/game/'
f=h+'g_cod1_gsc_test.c'
t=read(base/f)
marker='static void GscTestInitPhase( int levelTime,int early ) {'
t=sub(t,marker,inc('selection.inc')+'\n'+marker)
t=sub(t,'    int nodeProgramSelected=0;','    int nodeProgramSelected=0,mapActors=0;')
probe='!strcmp(path,"maps/vehicle_factory_probe.gsc")'
old='('+probe+'||!strcmp(path,"maps/pathfinder.gsc"))'
assert t.count(old)==2
t=t.replace(old,'('+probe+'||mapActors)')
key='        if(gscTestSession&&('+probe+'||mapActors)&&'
t=sub(t,key,r'''        if(gscTestSession&&(mapActors=GscProgramMapActors(path))<0){
            G_Printf("[Campaign] map Actor provider owner retired\n");GscTestDrop();GscTestLeave();return;
        }
'''+key)
key='         gscVehicleFramesSelected=1;'
t=sub(t,key,key+r'''
         if(mapActors){
            if(!GscProgramSelectDamage()){
                G_Printf("[Campaign] map damage selection refused\n");GscTestDrop();GscTestLeave();return;
            }
            G_Printf("[Campaign] map Actor providers selected with loaded damage table\n");
         }''')
old='!strcmp(path,"maps/pathfinder.gsc")'
assert t.count(old)==7
t=t.replace(old,'mapActors')
line=next(x for x in t.splitlines() if 'char probePath[128]' in x and 'GscVehicleResourcesBegin' in x)
t=sub(t,line,'    if(gscVehicleFramesSelected&&!GscVehicleResourcesBegin()){'+line.split('GscVehicleResourcesBegin()){')[1][:-1])
assert 'maps/pathfinder.gsc' not in t
put(root/f,t.encode())
f=h+'g_cod1_client_startup.inc'
t=read(base/f)
t=t[:t.index('/* Map/script pairing')]+inc('voice.inc')+t[t.index('static int GscTestClientStartupOptions'):]
t=t[:t.index('unsigned i;int briefing=')]+'''unsigned i;
 const c1cp47Route*r=GscTestVoiceRoute();
 for(i=0;i<sizeof(values)/sizeof(values[0]);i++){
  int wanted=values[i];
  if(r&&(keys[i]==C1CP47_F_VOICE||keys[i]==C1CP47_F_SOUND_NOTIFY||
     keys[i]==C1CP47_F_AI_ARRAYS||keys[i]==C1CP47_F_DELETE)&&
     !C1CP47_ExpectedFeature(r->profile,(c1cp47Feature)keys[i],&wanted))return 0;
  if(gscTestStopRequested||GscConfigInteger47(keys[i])!=wanted||gscTestStopRequested)return 0;
 }
'''+t[t.index(' return 1;\n}',t.index('unsigned i;int briefing=')):]
assert 'pathfinder' not in t
put(root/f,t.encode())
edit(game+'g_cod1_entity_host.h',('int G_Cod1DamageTableBegin(void);','int G_Cod1DamageTableBegin(void);\nint G_Cod1DamageTablePrepared(uint64_t epoch);'))
key='int G_Cod1DamageTableCurrent(uint64_t epoch){'
edit(h+'g_cod1_damage_table.inc',(key,'''/* Binding only. Execution still requires a ready world, not just the table. */
int G_Cod1DamageTablePrepared(uint64_t epoch){
    return level.spawning&&!level.restarted&&!cod1EntityReady&&cod1DamageTable.loaded&&DamageTableOwner(epoch);
}
'''+key))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1937 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
