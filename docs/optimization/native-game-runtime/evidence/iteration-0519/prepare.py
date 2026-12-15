from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0519')
prev=w.parent/'iteration-0518'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0518/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1938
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
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit(v+'gsc_session.c',
    ('q!=&c->copy||out!=&c->result||epoch!=c->root.receipt||now!=c->host||!session_map_player_scope(c))return -1;',
     '''q!=&c->copy||out!=&c->result)return -1;
 /* A copied or foreign call consumes nothing. An exact receiver seen
  * under the wrong host tick or owner cannot be revived by restoration. */
 if(epoch!=c->root.receipt||now!=c->host||!session_map_player_scope(c)){
    c->cancelled=1;return -1;
 }'''),
    ('!s->player_natives.invoke||s->map_player_methods_enabled||s->player_normal_health_enabled)',
     '!s->player_natives.invoke||s->map_player_methods_enabled||s->player_normal_health_enabled||s->player_max_ammo_enabled)'),
    ('s->player_normal_health_enabled=1;s->map_player_methods_enabled=1;return 1;',
     's->player_normal_health_enabled=1;s->player_max_ammo_enabled=1;s->map_player_methods_enabled=1;return 1;'),
    ('request->kind==GSC_PLAYER_SHELLSHOCK||request->kind==GSC_PLAYER_STOP_SHELLSHOCK))',
     'request->kind==GSC_PLAYER_GIVE_MAX_AMMO||request->kind==GSC_PLAYER_SHELLSHOCK||request->kind==GSC_PLAYER_STOP_SHELLSHOCK))'))
edit(v+'gsc_player_descriptor.inc',
    ('(k==GSC_PLAYER_SET_NORMAL_HEALTH||k==GSC_PLAYER_GET_NORMAL_HEALTH))',
     '(k==GSC_PLAYER_SET_NORMAL_HEALTH||k==GSC_PLAYER_GET_NORMAL_HEALTH||k==GSC_PLAYER_GIVE_MAX_AMMO))'))
edit(v+'gsc_vm_player_natives.inc',
    ('||!args[0].str[0])\n            return rfail(r,line,"player weapon name requires a nonempty plain string");',
     '||\n           (!args[0].str[0]&&!(r->program->map_player_methods_selected&&kind==GSC_PLAYER_GIVE_MAX_AMMO)))\n            return rfail(r,line,"player inventory name missing or invalid");'))
edit(h+'g_cod1_player_natives.inc',
    before_line('extern int GscMapPlayerSessionTake(','''static int PlayerMapStockInvoke(const GscPlayerNativeRequest*,GscPlayerNativeResult*,
 char*,size_t,int(*)(void*),void*);
'''),
    ('    if(input->kind==GSC_PLAYER_GIVE_MAX_AMMO)return PlayerMaxAmmoInvoke(input,output,error,size,current,lease);',
     '    '+inc('stock_gate.inc').rstrip()))
edit(h+'g_cod1_entity_host.c',
    before_line('int G_Cod1EntityStorageProtected(const void *pointer,size_t size) {','static int PlayerStockPrivate(const void*,size_t);\n'),
    ('if(PlacedFieldProofPrivate(pointer,size)||G_Cod1Bsp592SealPrivate(pointer,size))',
     'if(PlayerStockPrivate(pointer,size)||PlacedFieldProofPrivate(pointer,size)||G_Cod1Bsp592SealPrivate(pointer,size))'))
edit(h+'g_cod1_ammo_inventory.inc',
    (block(h+'g_cod1_ammo_inventory.inc','static int AmmoInventoryProject(','/* Compare relevant fields'),inc('layout.inc')+'\n'+inc('stock.inc')+'\n'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
