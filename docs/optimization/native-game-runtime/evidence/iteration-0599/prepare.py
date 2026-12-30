from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0599')
prev=w.parent/'iteration-0598'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0598/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0600' and b['source']['after']['sha256']=='9d00b8010681e65a5aa9474ff1e144ad036982e455482eab4dbcfd96736ff3a1'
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

entry=json.loads(prior(598,'ENTRY.json'))
assert entry['source_set']==b['source']['after'] and entry['failed']['script_line']==570
assert entry['failed']['helper']=='getWeaponClassname' and entry['starts'][0][1]==1150
edit(v+'gsc_session.c',
    ('GscWeaponClassnameHost weapon_classname;int weapon_classname_enabled,weapon_classname_busy;',
     'GscWeaponClassnameHost weapon_classname;int weapon_classname_enabled,weapon_classname_busy,weapon_classname_host_time;'))
selector='int gsc_session_select_weapon_classname(GscSession*,const GscWeaponClassnameHost*,char*,size_t);'
edit(v+'gsc_session.h',(selector,selector+'\n/* GAME class names use the current physical frame. Relative service selection stays available. */\n'+selector.replace('select_','select_game_')))
adapter=v+'gsc_session_weapon_classname.inc'
t=read(base/adapter)
edit(adapter,(t[t.index('static int session_weapon_classname('):],inc('frame.inc')))
select='!gsc_session_select_weapon_classname(gscTestSession,G_Cod1WeaponClassnameHost(),error,sizeof(error))'
edit(h+'g_cod1_gsc_test.c',(select,select.replace('select_weapon','select_game_weapon')))
revision_headers=json.loads(prior(589,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
