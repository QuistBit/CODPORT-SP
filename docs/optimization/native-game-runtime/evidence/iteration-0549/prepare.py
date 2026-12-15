from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0549')
prev=w.parent/'iteration-0548'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0548/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0550' and b['source']['after']['sha256']=='c9eb280e1687ab9e5257a6b2d193fa57cbb13822e964110bb29c8d6cd5a95153'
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
edit(v+'gsc_vm_r232_source_float.inc',
 ("    return module>=0&&module<r->program->module_count&&(!strcmp(r->program->modules[module],\"animscripts/combat\")||!strcmp(r->program->modules[module],\"animscripts/mg42/common\"));",
  "    if(module<0||module>=r->program->module_count)return 0;\n    /* ENGINE opcode 0x31 applies to the operand, without a module lookup.\n     * The map arithmetic profile covers every dependency of its root. */\n    if(r->program->map_source_float_selected||r->map_source_float_enabled)\n        return r->program->map_source_float_selected&&r->map_source_float_enabled&&\n            t->status!=TASK_DEAD&&t->map_certificate.receipt&&t->map_certificate.current;\n    return (!strcmp(r->program->modules[module],\"animscripts/combat\")||!strcmp(r->program->modules[module],\"animscripts/mg42/common\"));"),
 ("        if(console_context(r)<=0)return 0;scalar_integer(&staged,integer);*out=staged;return 1;",
  "        /* With state enabled, console_context already checks the Task's map. */\n        if(r->map_source_float_enabled&&!r->state_enabled&&!entity_task_current(r))return 0;\n        if(console_context(r)<=0)return 0;scalar_integer(&staged,integer);*out=staged;return 1;"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==1,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
