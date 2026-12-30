from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0560')
prev=w.parent/'iteration-0559'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0559/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0561' and b['source']['after']['sha256']=='6245f0c13c9ba1c0b6b10b6c46f043e9bd2855d06bd0fe596d571e93bdbca24e'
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
edit('src/game/gsc_host/g_cod1_entity_native_static.inc',
 ("int G_Cod1EntityReadNoteworthy(const GscEntityRef *ref,GscStringCastValue *out,char *error,size_t size) {",
  "static int NativeStaticReadTextField(const GscEntityRef *ref,GscStringCastValue *out,\n    char *error,size_t size,int exportField) {"),
 ("        EntityError(error,size,\"script_noteworthy requires captured or projected entity fields\");",
  "        EntityError(error,size,exportField?\"export requires captured or projected entity fields\":\n            \"script_noteworthy requires captured or projected entity fields\");"),
 ("text=&record->stored.scriptNoteworthy;",
  "text=exportField?&record->stored.exportName:&record->stored.scriptNoteworthy;"),
 ("static void NativeStaticDetachAndRetire(const GscEntityRef *ref) {",
  "int G_Cod1EntityReadNoteworthy(const GscEntityRef *ref,GscStringCastValue *out,char *error,size_t size) {\n    return NativeStaticReadTextField(ref,out,error,size,0);\n}\nstatic void NativeStaticDetachAndRetire(const GscEntityRef *ref) {"))
edit(h+'g_cod1_actor_script_fields.inc',
 ("    /* Sentient registration 4005, generic float load from +18. This is",
  "    /* GAME 2008A420/430: native type 4 fields, independent of Actor\n     * activation. No token means undefined only for a captured record. */\n    if(!Q_stricmp(name,\"export\")||!Q_stricmp(name,\"script_noteworthy\")){\n        if(level.spawning||level.restarted||ScriptSentientProtected(out,sizeof(*out))||\n           ScriptSentientProtected(error,size)||\n           ActorOverlap(out,sizeof(*out),cod1EntityNativeStatic,sizeof(cod1EntityNativeStatic))||\n           ActorOverlap(error,size,cod1EntityNativeStatic,sizeof(cod1EntityNativeStatic)))return 0;\n        return NativeStaticReadTextField(input,out,error,size,!Q_stricmp(name,\"export\"));\n    }\n    /* Sentient registration 4005, generic float load from +18. This is"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
