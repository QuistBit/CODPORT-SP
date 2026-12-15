from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0566')
prev=w.parent/'iteration-0565'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0565/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0567' and b['source']['after']['sha256']=='1ed15a21bb51f3271cddd67af9174aabf8c1c0e1f74e12bff491cd34266d3682'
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
edit('src/game/g_cod1_actor.h',
 ("const GscEntityFieldHost *G_Cod1ActorPoseFieldHost(void);",
  "const GscEntityFieldHost *G_Cod1ActorPoseFieldHost(void);\nint G_Cod1ActorReadMapPoseField(const GscEntityRef *ref,GscStringCastValue *out,char *error,size_t size);\nint G_Cod1ActorWriteMapPoseField(const GscEntityRef *ref,const GscStringCastValue *value,char *error,size_t size);"))
edit(h+'g_cod1_actor_script_fields.inc',
 ("static int ActorPoseRead(void *user,const GscEntityRef *input,const char *name,\n    GscStringCastValue *out,char *error,size_t size) {\n    cod1ActorLease_t lease;GscStringCastValue value;const cod1ActorScriptStrings_t *strings;int selected;(void)user;\n    if(!name||Q_stricmp(name,\"anim_pose\")||!input||!out||\n       !ActorArguments(input,sizeof(*input),out,sizeof(*out),error,size)||\n       ActorOverlap(input,sizeof(*input),out,sizeof(*out)))return 0;\n    selected=ActorFacePoseRead(input,out,error,size);if(selected>=0)return selected;\n    if(!ActorPoseLease(input,&lease))return 0;\n    strings=&cod1Actors[lease.actorIndex].scriptStrings;\n    if(!strings->posePresent){EntityError(error,size,\"native anim_pose getter requires an assigned owned string\");return 0;}\n    memset(&value,0,sizeof(value));value.type=1;strcpy(value.string,strings->pose);*out=value;return 1;\n}",
  "static int ActorPoseReadSelected(int allowUnset,const GscEntityRef *input,const char *name,\n    GscStringCastValue *out,char *error,size_t size) {\n    cod1ActorLease_t lease;GscStringCastValue value;const cod1ActorScriptStrings_t *strings;int selected;\n    if(!name||Q_stricmp(name,\"anim_pose\")||!input||!out||\n       !ActorArguments(input,sizeof(*input),out,sizeof(*out),error,size)||\n       ActorOverlap(input,sizeof(*input),out,sizeof(*out)))return 0;\n    selected=ActorFacePoseRead(input,out,error,size);if(selected>=0)return selected;\n    if(!ActorPoseLease(input,&lease))return 0;\n    strings=&cod1Actors[lease.actorIndex].scriptStrings;\n    /* GAME 20041B73 emits no value for an unassigned WORD. Preserve\n     * the narrower pre-assignment contract of the earlier pose host. */\n    if(!strings->posePresent&&allowUnset){memset(out,0,sizeof(*out));return 1;}\n    if(!strings->posePresent){EntityError(error,size,\"native anim_pose getter requires an assigned owned string\");return 0;}\n    if(!memchr(strings->pose,0,sizeof(value.string)))return 0;\n    memset(&value,0,sizeof(value));value.type=1;strcpy(value.string,strings->pose);*out=value;return 1;\n}\nstatic int ActorPoseRead(void *user,const GscEntityRef *input,const char *name,\n    GscStringCastValue *out,char *error,size_t size) {\n    (void)user;return ActorPoseReadSelected(0,input,name,out,error,size);\n}\nint G_Cod1ActorReadMapPoseField(const GscEntityRef *ref,GscStringCastValue *out,char *error,size_t size){\n    if(ScriptSentientProtected(out,sizeof(*out))||ScriptSentientProtected(error,size))return 0;\n    return ActorPoseReadSelected(1,ref,\"anim_pose\",out,error,size);\n}\nint G_Cod1ActorWriteMapPoseField(const GscEntityRef *ref,const GscStringCastValue *value,char *error,size_t size){\n    if(ScriptSentientProtected(value,sizeof(*value))||ScriptSentientProtected(error,size)||\n       ActorOverlap(ref,sizeof(*ref),value,sizeof(*value)))return 0;\n    return G_Cod1ActorPoseFieldHost()->write(NULL,ref,\"anim_pose\",value,error,size);\n}"))
edit(h+'g_cod1_actor_bootstrap_host.inc',
 ("    return G_Cod1ActorTrainingFieldHost()->read(user,ref,name,out,error,size);",
  "    if(name&&!Q_stricmp(name,\"anim_pose\"))\n        return G_Cod1ActorReadMapPoseField(ref,out,error,size);\n    return G_Cod1ActorTrainingFieldHost()->read(user,ref,name,out,error,size);"),
 ("    return G_Cod1ActorTrainingFieldHost()->write(user,ref,name,value,error,size);",
  "    if(name&&!Q_stricmp(name,\"anim_pose\"))\n        return G_Cod1ActorWriteMapPoseField(ref,value,error,size);\n    return G_Cod1ActorTrainingFieldHost()->write(user,ref,name,value,error,size);"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
