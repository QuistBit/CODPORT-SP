from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0556')
prev=w.parent/'iteration-0555'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0555/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0557' and b['source']['after']['sha256']=='3a8e08a4b2ec32a394c73ed643f22d8b885074fe5d744ec6d708af44428db444'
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
edit(h+'g_cod1_actor_bootstrap_host.inc',
 ("/* Entity field 2 (type 12) is a read of the current model namespace.\n * Only route actual script_model bodies here. Their model registration is\n * independent of the Actor table. No registration or write is performed. */\nstatic int cod1MapModelReading;\nstatic int Cod1MapModelPrivate(const void *p,size_t n){\n    return n&&(!p||n>UINTPTR_MAX-(uintptr_t)p||\n        Cod1AiOverlap(p,n,&cod1MapModelReading,sizeof(cod1MapModelReading))||\n        Cod1ActorPrefixPrivate(p,n)||Cod1AiPrivate(p,n)||G_Cod1EntityStorageProtected(p,n));\n}\nstatic int Cod1MapModelCurrent(GscMapExecutionCertificate *map,const GscEntityRef *input,\n    const GscEntityRef *ref,const gentity_t *snapshot,int now){\n    const gentity_t *e=&g_entities[ref->slot];\n    /* The existing pure non-Actor predicate checks both reservation tables. */\n    return cod1MapModelReading==1&&Cod1CampaignFieldCurrent(map)&&cod1MapModelReading==1&&\n        level.time==now&&!level.restarted&&!memcmp(input,ref,sizeof(*ref))&&\n        G_Cod1EntitySameAllocation(ref)&&G_Cod1EntityHost()->validate(NULL,ref)==1&&\n        !memcmp(e,snapshot,sizeof(*e))&&e->classname&&!strcmp(e->classname,\"script_model\")&&\n        G_Cod1ScriptBlastNonActor(e);\n}\nstatic int Cod1MapModelRead(const GscEntityRef *input,GscStringCastValue *out,char *error,size_t size){\n    GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;\n    GscEntityRef ref;\n    GscStringCastValue value={0};\n    gentity_t snapshot;\n    int now=level.time,ok;\n    if(cod1MapModelReading){cod1MapModelReading=-1;return 0;}\n    if(Cod1MapModelPrivate(input,sizeof(*input))||Cod1MapModelPrivate(out,sizeof(*out))||\n       Cod1MapModelPrivate(error,size)||Cod1AiOverlap(input,sizeof(*input),out,sizeof(*out))||\n       Cod1AiOverlap(error,size,input,sizeof(*input))||Cod1AiOverlap(error,size,out,sizeof(*out))||\n       !G_Cod1EntitySameAllocation(input))return 0;\n    ref=*input;snapshot=g_entities[ref.slot];cod1MapModelReading=1;\n    ok=Cod1MapModelCurrent(&map,input,&ref,&snapshot,now)&&\n        G_Cod1EntityReadModelField(input,&value,error,size)&&\n        Cod1MapModelCurrent(&map,input,&ref,&snapshot,now)&&value.type==1;\n    cod1MapModelReading=0;\n    if(ok)*out=value;\n    return ok;\n}\nstatic int Cod1CampaignFieldRead(void *user,const GscEntityRef *ref,const char *name,\n    GscStringCastValue *out,char *error,size_t size){\n    const char *field=Cod1CampaignPlayerHealthName(ref,name);\n    if(field){\n        GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;\n        return G_Cod1PlayerHealthFieldRead(ref,field,out,error,size,Cod1CampaignFieldCurrent,&map);\n    }\n    if(name&&!Q_stricmp(name,\"model\")&&G_Cod1EntitySameAllocation(ref)&&\n       g_entities[ref->slot].classname&&!strcmp(g_entities[ref->slot].classname,\"script_model\"))\n        return Cod1MapModelRead(ref,out,error,size);\n    return G_Cod1ActorTrainingFieldHost()->read(user,ref,name,out,error,size);",
  "/* GAME 41097 writes the *N index at +0c. Inline construction 397b0\n * leaves the independent model byte +12d at its fresh allocation value.\n * Require the completed, generation-bound brush record; the port stores\n * the inline index, not a model byte, in s.modelindex. */\nstatic int Cod1CampaignInlineOwner(const GscEntityRef *ref,const gentity_t *e){\n    const C1PathEntityRecord *r=&cod1PathEntities[ref->slot];\n    const char *p;int index=0;\n    if(!r->present||r->kind||r->birth||r->projected||!Cod1AiRefEqual(ref,&r->entity)||\n       !r->modelName[0]||!memchr(r->modelName,0,sizeof(r->modelName))||!e->model||\n       strcmp(r->modelName,e->model)||r->modelName[0]!='*'||r->model<=0||r->model>=MAX_INLINE_MODELS||\n       e->s.modelindex!=r->model||e->spawnflags!=r->spawnflags||r->flags!=((r->spawnflags&1)?0x3000u:0)||\n       e->s.eType!=ET_MOVER||!e->r.bmodel||!e->r.linked||e->s.solid!=SOLID_BMODEL||\n       (e->r.svFlags&(SVF_BOT|SVF_CASTAI))||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL)return 0;\n    for(p=r->modelName+1;*p;p++){\n        if(*p<'0'||*p>'9')return 0;\n        index=index*10+(*p-'0');if(index>=MAX_INLINE_MODELS)return 0;\n    }\n    return index==r->model;\n}\nstatic int Cod1CampaignInlineValue(const gentity_t *e,int flags,GscStringCastValue *out){\n    char text[MAX_STRING_CHARS];\n    if(flags){out->type=5;out->integer=e->spawnflags;return 1;}\n    /* Ask for the live configstring even at index zero. Do not synthesize\n     * an empty string, expose *N, or register a model on this read. */\n    memset(text,0xa5,sizeof(text));trap_GetConfigstring(CS_MODELS,text,sizeof(text));\n    if(!memchr(text,0,sizeof(text))||strlen(text)>=sizeof(out->string))return 0;\n    out->type=1;strcpy(out->string,text);return 1;\n}\nstatic int cod1MapModelReading;\nstatic int Cod1MapModelPrivate(const void *p,size_t n){\n    return n&&(!p||n>UINTPTR_MAX-(uintptr_t)p||\n        Cod1AiOverlap(p,n,&cod1MapModelReading,sizeof(cod1MapModelReading))||\n        Cod1PathEntityOverlap(p,n)||Cod1ActorPrefixPrivate(p,n)||Cod1AiPrivate(p,n)||G_Cod1EntityStorageProtected(p,n));\n}\nstatic int Cod1MapModelCurrent(GscMapExecutionCertificate *map,const GscEntityRef *input,\n    const GscEntityRef *ref,const gentity_t *snapshot,int now,int brush){\n    const gentity_t *e=&g_entities[ref->slot];\n    /* The existing pure non-Actor predicate checks both reservation tables. */\n    return cod1MapModelReading==1&&Cod1CampaignFieldCurrent(map)&&cod1MapModelReading==1&&\n        level.time==now&&!level.restarted&&!memcmp(input,ref,sizeof(*ref))&&\n        G_Cod1EntitySameAllocation(ref)&&G_Cod1EntityHost()->validate(NULL,ref)==1&&\n        !memcmp(e,snapshot,sizeof(*e))&&e->classname&&!strcmp(e->classname,brush?\"script_brushmodel\":\"script_model\")&&\n        (!brush||Cod1CampaignInlineOwner(ref,e))&&\n        G_Cod1ScriptBlastNonActor(e);\n}\nstatic int Cod1MapModelRead(const GscEntityRef *input,GscStringCastValue *out,char *error,size_t size,int brush,int flags){\n    GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;\n    GscEntityRef ref;\n    GscStringCastValue value={0};\n    gentity_t snapshot;\n    int now=level.time,ok;\n    if(cod1MapModelReading){cod1MapModelReading=-1;return 0;}\n    if(Cod1MapModelPrivate(input,sizeof(*input))||Cod1MapModelPrivate(out,sizeof(*out))||\n       Cod1MapModelPrivate(error,size)||Cod1AiOverlap(input,sizeof(*input),out,sizeof(*out))||\n       Cod1AiOverlap(error,size,input,sizeof(*input))||Cod1AiOverlap(error,size,out,sizeof(*out))||\n       !G_Cod1EntitySameAllocation(input))return 0;\n    ref=*input;snapshot=g_entities[ref.slot];cod1MapModelReading=1;\n    ok=Cod1MapModelCurrent(&map,input,&ref,&snapshot,now,brush)&&\n        (brush?Cod1CampaignInlineValue(g_entities+ref.slot,flags,&value):\n         G_Cod1EntityReadModelField(input,&value,error,size))&&\n        Cod1MapModelCurrent(&map,input,&ref,&snapshot,now,brush)&&value.type==(flags?5u:1u);\n    cod1MapModelReading=0;\n    if(ok)*out=value;\n    return ok;\n}\nstatic int Cod1CampaignFieldRead(void *user,const GscEntityRef *ref,const char *name,\n    GscStringCastValue *out,char *error,size_t size){\n    const char *field=Cod1CampaignPlayerHealthName(ref,name);\n    if(field){\n        GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;\n        return G_Cod1PlayerHealthFieldRead(ref,field,out,error,size,Cod1CampaignFieldCurrent,&map);\n    }\n    if(name&&G_Cod1EntitySameAllocation(ref)){\n        const char *classname=g_entities[ref->slot].classname;\n        int brush=classname&&!strcmp(classname,\"script_brushmodel\");\n        if(classname&&!Q_stricmp(name,\"model\")&&(brush||!strcmp(classname,\"script_model\")))\n            return Cod1MapModelRead(ref,out,error,size,brush,0);\n        if(brush&&!Q_stricmp(name,\"spawnflags\"))\n            return Cod1MapModelRead(ref,out,error,size,1,1);\n    }\n    return G_Cod1ActorTrainingFieldHost()->read(user,ref,name,out,error,size);"))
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
