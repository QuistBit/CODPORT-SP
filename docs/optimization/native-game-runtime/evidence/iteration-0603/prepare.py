from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0603')
prev=w.parent/'iteration-0602'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0602/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0604' and b['source']['after']['sha256']=='6e59aad8825bff40dc42512a29d49fcd0cb1dc65519f25d11a967d0b9fb711f6'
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

entry=json.loads(prior(602,'ENTRY.json'))
assert entry['source_set']==b['source']['after'] and entry['layout_estimate']['checks_per_trace']==144
assert entry['experiment']=='E0604' and entry['reaped'] and all(entry['checks'].values())
edit(v+'gsc_postcohort_private.h',before_line('/* These are real fixed GAME implementations',inc('reader_api.inc')))
edit(v+'gsc_vm_postcohort.inc',before_line('int gsc_placed_postcohort_current(',inc('reader_vm.inc')))
edit(v+'gsc_vm_cohort_storage.inc',*[
    ('!memcmp(r->'+key+',','R242ExactATRBytesEqual(r->'+key+',')
    for key in ('arrays','array_entries','state_fields')
])
edit(h+'g_cod1_actor_bootstrap_host.inc',
    before_line('static int Cod1ActorPrefixAdoptBsp(void*user,const GscActorBootstrapServices*services,char*error,size_t size){',inc('reader_game.inc')))
edit('src/game/g_cod1_node_prepare.inc',before_line(
    ' if(!gsc_session_postcohort_graph_map_matches(s,id,receipt,&map)', ' '+inc('reader_node.inc')))
edit(v+'gsc_session_postcohort.inc',
    ('static int session_postcohort_pure(SessionActorBootstrapLease*l){',
     'static int session_postcohort_observe(SessionActorBootstrapLease*l,int compare){'),
    ('l->late_current(l->late_context)==1&&gsc_placed_postcohort_current(l->runtime,l->id)&&',
     'l->late_current(l->late_context)==1&&(!compare||gsc_placed_postcohort_current(l->runtime,l->id))&&'),
    before_line('int gsc_session_postcohort_graph_current(GscSession*s',inc('reader_view.inc')+inc('reader_session.inc')),
    ('SessionActorBootstrapLease*l=session_cohort_active;GscRuntime*r;GscProgram*p;int ok;',
     'SessionActorBootstrapLease*l=session_cohort_active;GscRuntime*r;GscProgram*p;int ok,compare;'),
    ('r=s->runtime;p=s->program;l->late_checking=1;', 'r=s->runtime;p=s->program;l->late_checking=1;\n compare=!session_postcohort_readers(l);'),
    ('ok=session_actor_map_current(s)&&session_postcohort_pure(l)&&session_actor_program_current(s)&&\n  session_postcohort_pure(l)&&session_node_scripts_current(s)&&session_postcohort_pure(l);',
     'ok=session_actor_map_current(s)&&session_postcohort_observe(l,compare)&&session_actor_program_current(s)&&\n  session_postcohort_observe(l,compare)&&session_node_scripts_current(s)&&session_postcohort_observe(l,compare);'),
    ('/* The last check already covers the live witness after the last owner\n  * callback. Neither it nor the fixed VM lease check reads late_checking. */',
     '/* The complete witness is checked on entry, and again after each\n  * possible foreign callback. The live grant is always rechecked. */'),
    before_line('int gsc_session_postcohort_native_begin(',inc('reader_refs.inc')))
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
assert aggregate(after)['sha256']=='8d6a3519eddb20f65896597930ec7655765eb975a600c486ac7b6fe1f616dd6b'
study=prev/'owner-study'
pilot=study/'readers-src'
paired=prev/'paired'
integ=study/'integration'
receipt=json.loads((integ/'PAIRED_BUILD.json').read_bytes())
assert receipt['source_set']==aggregate(after)
assert json.loads((w/'source.json').read_bytes())==json.loads((study/'source.json').read_bytes())
profile='tools/tests/opt_r47b_campaign_features_test.c'
fresh=(prev/'paired-lf'/profile).read_bytes()
old=(base/profile).read_bytes()
correction=old.replace(b'1,1,1,0,0,0,0,0,1,0,0,1,1,1,0};',b'1,1,1,0,0,0,1,1,1,0,0,1,1,1,1};')
assert correction.replace(b'\r\n',b'\n')==fresh and old!=correction
put(root/profile,correction)
def provide(k,p):
    dest=w/k
    if __name__!='verify':dest.parent.mkdir(exist_ok=True,parents=True)
    data=p.read_bytes()
    if __name__!='verify' and not dest.exists():
        with dest.open('xb') as f:f.write(data)
    assert dest.read_bytes()==data,dest
provide('game-inputs.json',integ/'PILOT_GAME_INPUTS.json')
provide('ABI_GAME.txt',prev/'paired-game.txt')
provide('ABI_PAIR.txt',prev/'paired-abi.txt')
provide('game-fields/bin/qagamex86.dll',paired/'bin/qagamex86.dll')
assert pin((w/'game-fields/bin/qagamex86.dll').read_bytes())['sha256']==receipt['artifacts']['qagamex86.dll']['sha256']
# Reuse only the very same objects. Keep the compiler dependency paths
# pointing to the actual archived inputs, never to an invented output root.
objects=list((paired/'obj/game').glob('*.obj'))
assert len(objects)==60
for p in objects:provide('game-fields/obj/game/'+p.name,p)
