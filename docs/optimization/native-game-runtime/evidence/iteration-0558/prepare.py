from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0558')
prev=w.parent/'iteration-0557'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0557/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0559' and b['source']['after']['sha256']=='78bc68af7dcdbf8feea87524861b474123100fddff005cc996db853e6dbabb78'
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
edit('src/game/gsc_host/g_cod1_map_items.inc',
 ("static int GscMapItemSelect(char*error,size_t cap){",
  "/* count is a native field for both owners. On a composed Actor map the\n * Session forwards every spelling of it to this host before Actor dispatch.\n * A missing, stale or ambiguous allocation is never a script variable. */\n#include \"../g_cod1_spawner.h\"\nenum { MAP_COUNT_NONE, MAP_COUNT_ITEM, MAP_COUNT_SPAWNER };\nstatic int GscMapCountOwner(const GscEntityRef *ref) {\n    int item,spawner;\n    if(!ref||!GscMapItemCurrent(NULL)||!gscOrdinaryBspSelected||\n       !G_Cod1EntitySameAllocation(ref))return MAP_COUNT_NONE;\n    item=G_Cod1ItemLifecycleOwns(ref)!=0;\n    spawner=G_Cod1SpawnerIntakeIdentity(ref)!=0;\n    if(item==spawner)return MAP_COUNT_NONE;\n    return item?MAP_COUNT_ITEM:MAP_COUNT_SPAWNER;\n}\nstatic int GscMapCountClassify(void *user,const GscEntityRef *ref,\n    const char *name,char *error,size_t size) {\n    (void)user;(void)error;(void)size;\n    if(!name)return -1;\n    if(strcmp(name,\"count\"))return 0;\n    return GscMapCountOwner(ref)!=MAP_COUNT_NONE?1:-1;\n}\nstatic int GscMapCountRead(void *user,const GscEntityRef *ref,\n    const char *name,GscStringCastValue *out,char *error,size_t size) {\n    if(!name||strcmp(name,\"count\")||!out)return 0;\n    switch(GscMapCountOwner(ref)){\n    case MAP_COUNT_ITEM:return GscMapItemFieldRead(user,ref,name,out,error,size);\n    case MAP_COUNT_SPAWNER:return G_Cod1SpawnerCountRead(ref,out,error,size);\n    default:return 0;\n    }\n}\nstatic int GscMapCountWrite(void *user,const GscEntityRef *ref,\n    const char *name,const GscStringCastValue *value,char *error,size_t size) {\n    if(!name||strcmp(name,\"count\")||!value)return 0;\n    switch(GscMapCountOwner(ref)){\n    case MAP_COUNT_ITEM:return GscMapItemFieldWrite(user,ref,name,value,error,size);\n    case MAP_COUNT_SPAWNER:return G_Cod1SpawnerCountWrite(ref,value,error,size);\n    default:return 0;\n    }\n}\nstatic const GscEntityFieldHost *GscMapCountFieldHost(void) {\n    static const GscEntityFieldHost host={NULL,GscMapCountClassify,\n        GscMapCountRead,GscMapCountWrite};return &host;\n}\n\nstatic int GscMapItemSelect(char*error,size_t cap){"),
 ("gsc_session_select_map_items(gscTestSession,GscMapItemFieldHost(),error,cap)",
  "gsc_session_select_map_items(gscTestSession,gscOrdinaryBspSelected?\n        GscMapCountFieldHost():GscMapItemFieldHost(),error,cap)"))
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
