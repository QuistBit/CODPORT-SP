from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0546')
prev=w.parent/'iteration-0545'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0545/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0547' and b['source']['after']['sha256']=='7213d8495ff4429756ce99d0d21c0b723f71c2bf8a238a7d2b0bbc007dbacaa8'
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
name=v+'gsc_fixture.c'
previous_code=block(name,'int gsc_start_configured_main_after_bootstrap(','int gsc_advance(GscRuntime *r,int now_ms)')
edit(name,(previous_code,inc('start.inc')),('uint64_t map_model_start_stamp; Task *array_dispatch_root;',
    'uint64_t map_model_start_stamp; Task *map_model_start_root, *array_dispatch_root;'))
name=v+'gsc_fixture.h'
sig=block(name,'int gsc_start_configured_main_after_bootstrap(','/* R204 selected synchronous')
edit(name,(sig,sig+'''/* Cached map with a completed, non-retained Actor bootstrap. The
 * Session callback is borrowed only while validating the root handoff. */
int gsc_start_composed_map_after_bootstrap(GscRuntime *,
    const GscMapExecutionCertificate *,int (*)(void *),void *);

'''))
name=v+'gsc_session.c'
line='        }else ok=gsc_start_configured_main_after_bootstrap(s->runtime,&s->actor_bootstrap.map_certificate);'
edit(name,before_line('int gsc_session_start(GscSession *s, uint64_t id, int64_t now, char *err, size_t cap) {',inc('composed.inc')),
    (line,'''        }else if(s->map_actor_program_enabled&&s->r237_frame_buckets_enabled&&s->r243_thread_start_enabled){
            SessionComposedStart pin={{s,s->runtime,id,s->root_map},s->actor_bootstrap.map_certificate,s->actor_construct_program};
            ok=gsc_start_composed_map_after_bootstrap(s->runtime,&s->actor_bootstrap.map_certificate,
                session_composed_start_current,&pin);
'''+line))

name=v+'gsc_vm_r237_frame_buckets.inc'
digest=read(base/name)
tail=digest[digest.index('int gsc_runtime_model_starting(const GscRuntime *r){'):]
assert tail.rstrip().endswith('r237_owner_current(r,r->map_model_start_stamp);\n}')
edit(name,('  r->map_model_start_stamp=stamp;','''  if(r->map_model_start_root||r->map_model_start_stamp||!task->map_certificate.receipt||
     !task->map_certificate.current||task->serial!=r->resources_entry_serial)
      return r237_finish_operation(r,rfail(r,0,"cached root lacks a distinct current model scope"));
  r->map_model_start_stamp=stamp;r->map_model_start_root=task;'''),
('  r->map_model_start_stamp=0;','  r->map_model_start_root=NULL;r->map_model_start_stamp=0;'),
(tail,'''int gsc_runtime_model_starting(const GscRuntime *r){
    const Task *root,*active;
    /* The inline R237 clock has no allocated controller incarnation.
     * The exact synchronous entry, not its clock representation, pins this
     * borrow. A registered, retiring or detached clock cannot become inline. */
    if(!r||!(root=r->map_model_start_root)||!(active=r->executing_task)||
       !r->advancing||!r->execution_budget||!r->r237_start_draining||
       r->now_ms||r->r237_frame_open||r->error[0]||
       root->serial!=r->resources_entry_serial||
       (root!=active&&(!r->r243_thread_start_depth||!root->host_entry_pins))||
       !root->map_certificate.receipt||!root->map_certificate.current||
       active->map_certificate.receipt!=root->map_certificate.receipt||
       active->map_certificate.current!=root->map_certificate.current)return 0;
    return r237_owner_current(r,r->map_model_start_stamp)&&r237_bucket(r)==0;
}
'''))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
