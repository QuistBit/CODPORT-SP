from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0554')
prev=w.parent/'iteration-0553'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0553/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0555' and b['source']['after']['sha256']=='739d51ff6a6bf5cc14e1d52c736d8e6e31d158301db46dae194dc50628e088be'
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
edit(v+'gsc_vm_flow.inc',before_line("static int flow_budget(GscRuntime *r,int *budget,int line) {",inc('edge.inc')))
edit(v+'gsc_fixture.c',
 ("uint64_t map_model_start_stamp; Task *map_model_start_root, *array_dispatch_root;",
  "int map_start_loop_limit,map_start_loop_count;\n                    uint64_t map_model_start_stamp; Task *map_model_start_root, *array_dispatch_root;"))
edit(v+'gsc_stack_exec.inc',
 ("        case SB_JUMP:\n            frame->pc = arg;",
  "        case SB_JUMP:\n            if(arg<frame->pc&&!flow_map_edge(r,budget,line))return 0;\n            frame->pc = arg;"))
edit(v+'gsc_vm_results.inc',
 ("        p->stage=2;\n    }\n    if(p->stage==2) {\n        if((p->boundary||p->loop.kind!=I_DO_WHILE)",
  "        /* Exactly once, after a possibly suspended for-step. */\n        if(p->boundary&&p->loop.kind!=I_DO_WHILE&&!flow_map_edge(r,budget,line))return 0;\n        p->stage=2;\n    }\n    if(p->stage==2) {\n        if((p->boundary||p->loop.kind!=I_DO_WHILE)"),
 ("        if(passes) {\n            if(!p->boundary)f->classic->loops[f->loop_count++]=p->loop;",
  "        if(passes) {\n            if(p->boundary&&p->loop.kind==I_DO_WHILE&&!flow_map_edge(r,budget,line))return 0;\n            if(!p->boundary)f->classic->loops[f->loop_count++]=p->loop;"))
edit(v+'gsc_vm_r237_frame_buckets.inc',
 ("  r->map_model_start_stamp=stamp;r->map_model_start_root=task;\n  ok=r237_dispatch_task(r,task,&budget,stamp);\n  r->map_model_start_root=NULL;r->map_model_start_stamp=0;",
  "  if(r->map_start_loop_limit||r->map_start_loop_count)\n      return r237_finish_operation(r,rfail(r,0,\"stale initial dispatch budget\"));\n  /* Only the composed map invocation after the completed bootstrap.\n   * Neither ordinary starts nor placed-cohort starts borrow this allowance.\n   * Inline children inherit the very same budget address and loop count. */\n  if(!r->placed_cohort&&r->bootstrap_returned&&r->r243_thread_start_enabled){\n   budget=MAP_START_WORK;r->map_start_loop_limit=MAX_STEPS;\n  }\n  r->map_model_start_stamp=stamp;r->map_model_start_root=task;\n  ok=r237_dispatch_task(r,task,&budget,stamp);\n  r->map_start_loop_limit=r->map_start_loop_count=0;\n  r->map_model_start_root=NULL;r->map_model_start_stamp=0;"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==5,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
