from pathlib import Path
import hashlib,json,re
w=Path('build/native-game-runtime/iteration-0606').resolve()
prev=w.parent/'iteration-0605'
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def agg(d):return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def write(name,d):
    data=(json.dumps(d,sort_keys=True,indent=2)+'\n').encode()
    if __name__!='verify' and where.resolve()==w and not (w/name).exists():(w/name).write_bytes(data)
    assert (w/name).read_bytes()==data
def witness(folder,k):
    src=ev/folder
    body=(src/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(body)==read(src/'MANIFEST.json')['files'][k],k
    assert (w.parent/folder/k).read_bytes().removeprefix(b'\xef\xbb\xbf').replace(b'\r\n',b'\n').strip()==body.strip()
    return json.loads(body)
entry=witness('iteration-0605','ENTRY.json')
proof=witness('iteration-0605','BUILD_INPUTS.json')
rebuilt=witness('iteration-0605','REBUILT.json')
g=read(prev/'game-inputs.json')
assert proof['source']['after']==entry['source_set'] and proof['artifacts']['qagamex86.dll']==entry['runtime_inputs']['qagamex86.dll']
assert agg(g)==rebuilt['targets']['game']['revision_aware_inputs']
log=w.parents[1]/'native-campaign-runtime/e0607-ambient-loop/profile/main/console.log'
assert pin(log.read_bytes())==entry['private_hashes']['console.log']
lines=log.read_bytes().decode('cp1252','replace').splitlines()
def found(rx):return [(i,m.groups()) for i,line in enumerate(lines,1) if(m:=re.search(rx,line))]
clips={int(v[0]):list(v[1:]) for i,v in found(r'^\[377 locomotion resource\] ordinal=(914|918|927) name=(\w+) frames=(\d+) intervals=(\d+) fps=(\d+) notes=(\d+)$')}
assert clips=={914:['pisser_pissidle','301','300','30','1'],918:['chess_standguy_thinktwitch','76','75','30','1'],927:['chess_sitguy_thinktwitch','76','75','30','0']}
started=found(r'^\[Foley private\] original scripted init returned slot=(\d+) gen=(\d+) ordinal=(\d+) admitted=(\d+) argc=(\d+)$')
assert [list(map(int,x)) for i,x in started]==[[536,50,927,1,4],[537,1,918,1,4],[178,1,914,1,4]]
assert not found(r'^\[E0607 (?:STOP|RETIRE)\]')
assert (entry['pathfinder']['sample_receipts'][0][0]>started[-1][0]>entry['starts'][0][0])
used={}
def src(k):
    k='src/game/'+k
    p=prev/'candidate-src'/k
    used[k]=pin(p.read_bytes());assert used[k]==g[k]
    return text(p)
host=src('gsc_host/g_cod1_gsc_test.c')
prefix=src('gsc_host/g_cod1_actor_scripted_prefix.inc')
controller=src('gsc_host/g_cod1_actor_scripted_controller.inc')
placed=src('gsc_host/g_cod1_actor_placed_init.inc')
assert host.count('gscTestTurret.selected=1;')==1
assert 'if(GscTestTurretEntryPath(path)){' in host[:host.index('gscTestTurret.selected=1;')][-400:]
assert 'pathfinder' not in host.split('static int GscTestTurretEntryPath(',1)[1].split('}',1)[0].lower()
selection=host.split('static int GscMapActorScriptedSelect(',1)[1].split('}',1)[0]
assert 'gsc_session_select_map_scripted_pair' in selection and 'gsc_session_select_map_scripted_stop' in selection and 'controller' not in selection
stage=host.split('gscFrameCursor.stage=GSC_FRAME_ACTORS;',1)[1].split('if(!GscTestLoop',1)[0]
assert stage.index('if(gscTestTurret.selected){')<stage.index('result=GscTestTurretFrame(')
assert 'G_Cod1ActorScriptedQueuePush(&lease,&admitted' in prefix and 'scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED' in prefix
assert 'if(o->kind!=C1CTRL_INIT||!G_Cod1ActorPlacedMapDataCurrent' in placed
assert 'f->frame==o->q.step.frame_generation&&f->tick==o->now&&!f->open&&f->done' in controller
assert controller.index('queue.commands[0].operation!=2||queue.commands[0].state!=9')<controller.index('if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb)')
receipt=dict(experiment='E0608',base='E0607',source=proof['source']['after'],local_witness=pin(log.read_bytes()),inputs=used,
    resources=clips,observed_requests=[dict(line=i,slot=int(v[0]),generation=int(v[1]),ordinal=int(v[2]),admitted=int(v[3]),argc=int(v[4])) for i,v in started],
    live_controller_invocations_measured=False,live_clip_end_measured=False,live_stop_seen=False)
write('QUEUE.json',receipt)
print('E0607 requests',len(started),'sources',len(used))
