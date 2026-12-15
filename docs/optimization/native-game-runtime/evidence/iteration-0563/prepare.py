from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0563')
prev=w.parent/'iteration-0562'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0562/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0564' and b['source']['after']['sha256']=='49b3caad79ae399f169fba6a3ef6a2d9196726c806527874af7d936d8bffe9c9'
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
edit(h+'g_cod1_actor_script_fields.inc',
 ("    /* Sentient registration 4005, generic float load from +18. This is\n     * independent of Actor initialization and the movement controller. */\n    if(!Q_stricmp(name,\"goalradius\")){\n        const cod1SentientRecord_t *s;\n        if(ScriptSentientProtected(out,sizeof(*out))||ScriptSentientProtected(error,size))return 0;\n        s=ScriptSentientOwner(input);\n        if(!s){EntityError(error,size,\"goalradius requires the current sentient\");return 0;}\n        memset(&copy,0,sizeof(copy));copy.type=4;copy.number=s->defaults.goalradius;\n        *out=copy;return 1;\n    }",
  "    /* GAME 4001 returns the signed bits of the sentient cell at +28. */\n    if(!Q_stricmp(name,\"threatbias\")){\n        const cod1SentientRecord_t *s;\n        if(ScriptSentientProtected(out,sizeof(*out))||ScriptSentientProtected(error,size))return 0;\n        s=ScriptSentientOwner(input);\n        if(!s){EntityError(error,size,\"threatbias requires the current sentient\");return 0;}\n        memset(&copy,0,sizeof(copy));copy.type=5;\n        memcpy(&copy.integer,&s->defaults.threatbias,sizeof(copy.integer));\n        *out=copy;return 1;\n    }\n    /* Sentient registration 4005, generic float load from +18. This is\n     * independent of Actor initialization and the movement controller. */\n    if(!Q_stricmp(name,\"goalradius\")){\n        const cod1SentientRecord_t *s;\n        if(ScriptSentientProtected(out,sizeof(*out))||ScriptSentientProtected(error,size))return 0;\n        s=ScriptSentientOwner(input);\n        if(!s){EntityError(error,size,\"goalradius requires the current sentient\");return 0;}\n        memset(&copy,0,sizeof(copy));copy.type=4;copy.number=s->defaults.goalradius;\n        *out=copy;return 1;\n    }"),
 ("    /* GAME 20074230, dispatched by 200417A2. Round the numeric argument\n     * to float, enforce the native minimum and store both cells together.\n     * No goal assignment, path search or movement service is implied. */\n    if(!Q_stricmp(name,\"goalradius\")){\n        cod1SentientRecord_t *s;\n        float radius,square;\n        if(ScriptSentientProtected(error,size)||ScriptSentientProtected(value,sizeof(*value))||\n           ActorOverlap(input,sizeof(*input),value,sizeof(*value)))return 0;\n        copy=*value;\n        if(copy.type==5)radius=(float)copy.integer;\n        else if(copy.type==4&&isfinite(copy.number))radius=copy.number;\n        else {EntityError(error,size,\"goalradius requires a finite number\");return 0;}\n        s=ScriptSentientOwner(input);\n        if(!s){EntityError(error,size,\"goalradius requires the current sentient\");return 0;}\n        if(radius<4.0f)radius=4.0f;\n        square=radius*radius;\n        s->defaults.goalradius=radius;\n        s->defaults.goalradiusSquared=square;\n        return 1;\n    }",
  "    /* GAME 20041750, Sentient 4001 takes ENGINE 469B20 parameter zero.\n     * This assignment does not alter the current AI target. */\n    if(!Q_stricmp(name,\"threatbias\")){\n        cod1SentientRecord_t *s;int32_t bias;\n        if(ScriptSentientProtected(error,size)||ScriptSentientProtected(value,sizeof(*value))||\n           ActorOverlap(input,sizeof(*input),value,sizeof(*value)))return 0;\n        copy=*value;\n        if(!ActorScriptInteger(&copy,&bias)){EntityError(error,size,\"threatbias requires an admitted int32\");return 0;}\n        s=ScriptSentientOwner(input);\n        if(!s){EntityError(error,size,\"threatbias requires the current sentient\");return 0;}\n        memcpy(&s->defaults.threatbias,&bias,sizeof(bias));return 1;\n    }\n    /* GAME 20074230, dispatched by 200417A2. Round the numeric argument\n     * to float, enforce the native minimum and store both cells together.\n     * No goal assignment, path search or movement service is implied. */\n    if(!Q_stricmp(name,\"goalradius\")){\n        cod1SentientRecord_t *s;\n        float radius,square;\n        if(ScriptSentientProtected(error,size)||ScriptSentientProtected(value,sizeof(*value))||\n           ActorOverlap(input,sizeof(*input),value,sizeof(*value)))return 0;\n        copy=*value;\n        if(copy.type==5)radius=(float)copy.integer;\n        else if(copy.type==4&&isfinite(copy.number))radius=copy.number;\n        else {EntityError(error,size,\"goalradius requires a finite number\");return 0;}\n        s=ScriptSentientOwner(input);\n        if(!s){EntityError(error,size,\"goalradius requires the current sentient\");return 0;}\n        if(radius<4.0f)radius=4.0f;\n        square=radius*radius;\n        s->defaults.goalradius=radius;\n        s->defaults.goalradiusSquared=square;\n        return 1;\n    }"))
edit(h+'g_cod1_actor_registry.inc',
 ("    s->defaults.threatbias=0x3f800000u;",
  "    /* GAME 20014886 allocates a zeroed row. The 1.0f at +2C is\n     * scariness. The preceding signed integer at +28 stays zero. */\n    s->defaults.scariness=1.0f;"))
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
