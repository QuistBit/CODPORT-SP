from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0578')
prev=w.parent/'iteration-0577'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0577/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0579' and b['source']['after']['sha256']=='577a0d6b3bd722aaaf4ac5e697b8097988f47001a2910c0e2ebf7f571e3d353b'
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
assert aggregate(before)==b['source']['after'] and len(before)==1941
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
edit('src/game/cod1_dobj.h',
 ("#define COD1_DOBJ_NAME_MAX 128u",
  "#define COD1_DOBJ_NAME_MAX 128u\n\n/* SCRIPT_MODEL 1033: optional, versioned GAME/server request. The\n * single-model request, tag reads and the result keep their v1 layout.\n * Unlike a resource reference, the model index is a scene configstring. */\n#define COD1_SCRIPT_COMPOSITION_API 2u\ntypedef struct {\n    uint32_t index;\n    char path[64];\n    char tag[COD1_DOBJ_NAME_MAX];\n} cod1ScriptPart_t;\ntypedef struct {\n    uint32_t count;\n    cod1ScriptPart_t part[COD1_DOBJ_MODELS_MAX-1];\n} cod1ScriptParts_t;\ntypedef struct {\n    cod1ScriptModelRequest_t base;\n    cod1ScriptParts_t parts;\n} cod1ScriptComposition_t;"))
edit('src/game/g_cod1_actor.h',
 ("const GscEntityMethodHost *G_Cod1ActorConstructorMethodHost(void);",
  "const GscEntityMethodHost *G_Cod1ActorConstructorMethodHost(void);\nint G_Cod1CampaignEntityMethod(const GscEntityRef *input,uint32_t method,\n        const GscStringCastValue *args,int argc,char *error,size_t size,\n        int (*current)(void *),void *map);"))
edit(h+'g_cod1_actor_bootstrap_host.inc',
 ("static GscEntityFieldHost Cod1CampaignFields(void){",
  "static int Cod1CampaignMethod(void *user,const GscEntityRef *ref,uint32_t method,\n    const GscStringCastValue *args,int argc,char *error,size_t size){\n    GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;\n    (void)user;\n    return G_Cod1CampaignEntityMethod(ref,method,args,argc,error,size,Cod1CampaignFieldCurrent,&map);\n}\nstatic GscEntityFieldHost Cod1CampaignFields(void){"),
 ("host.fields=Cod1CampaignFields();host.methods=*G_Cod1ActorConstructorMethodHost();",
  "host.fields=Cod1CampaignFields();host.methods.invoke=Cod1CampaignMethod;"))
edit('src/game/gsc_host/g_cod1_entity_host.c',
 ("#include \"g_cod1_actor_script_fields.inc\"",
  "#include \"g_cod1_actor_script_fields.inc\"\n#include \"g_cod1_script_model_parts.inc\""),
 ("if (!model || !ScriptSetModelReady(&ref,r))",
  "if (!model || r->editing || !ScriptSetModelReady(&ref,r))"))
edit('src/game/gsc_host/g_cod1_script_model_thread.inc',
 ("int loading,releasing;GscTreeModel tree;",
  "int loading,releasing,editing;cod1ScriptParts_t parts;GscTreeModel tree;"),
 ("    memset(&r->playback,0,sizeof(r->playback));",
  "    memset(&r->playback,0,sizeof(r->playback));\n    memset(&r->parts,0,sizeof(r->parts));"),
 ("static int ScriptTreeRefresh(const GscEntityRef *ref,ScriptModelThreadOwner *r) {\n    cod1ScriptModelRequest_t q={0};\n    cod1ScriptModelResult_t out={0};\n    GscTreeModel previous=r->tree;\n    gentity_t *ent;\n    int status,frame=level.framenum;\n    if (r->loading || r->releasing || !r->tree.key.lease || !G_Cod1ScriptFrameEntered() ||\n        !ScriptModelThreadCurrent(ref,ref->generation) || r->kind!=1) return 0;\n    ent=g_entities+ref->slot;\n    q.version=COD1_TREE_API;q.bytes=sizeof(q);q.key=r->tree.key;\n    q.gameTime=level.time;q.topology=r->tree.topology;q.expected=r->tree.revision;\n    q.modelIndex=ent->s.modelindex;\n    if (q.modelIndex) {\n        if (!ent->model || strlen(ent->model)>=sizeof(q.path)) return 0;\n        strcpy(q.path,ent->model);\n    } else if (ent->model && ent->model[0]) return 0;\n    r->loading=1;\n    scriptModelScene=ref->epoch;\n    status=trap_Cod1DObjScriptModel(&q,&out);\n    if (!r->loading || r->tree.key.lease!=q.key.lease ||\n        memcmp(&r->owner,ref,sizeof(*ref))) return 0;\n    r->loading=0;\n    if (status!=COD1_DOBJ_OK || !G_Cod1ScriptFrameEntered() ||\n        level.time!=q.gameTime || level.framenum!=frame ||\n        !ScriptModelThreadCurrent(ref,ref->generation) ||\n        (unsigned)ent->s.modelindex!=q.modelIndex ||\n        strcmp(ent->model ? ent->model : \"\",q.path) ||\n        out.version!=COD1_TREE_API || out.bytes!=sizeof(out) ||\n        !out.frame || out.revision<=q.expected || (!!q.modelIndex != !!out.topology)) {\n        if (status!=COD1_DOBJ_OK && !q.expected) memset(&r->tree,0,sizeof(r->tree));\n        r->broken=1;\n        return 0;\n    }\n    r->tree.topology=out.topology;r->tree.revision=out.revision;\n    return G_Cod1ScriptRelink(ref,&previous);\n}\n",
  "static int ScriptTreeRefresh(const GscEntityRef *ref,ScriptModelThreadOwner *r) {\n    cod1ScriptComposition_t request={0};\n    cod1ScriptModelRequest_t *q=&request.base;\n    cod1ScriptModelResult_t out={0};\n    GscTreeModel previous=r->tree;\n    gentity_t *ent;\n    int status,frame=level.framenum;\n    if (r->loading || r->releasing || !r->tree.key.lease || !G_Cod1ScriptFrameEntered() ||\n        !ScriptModelThreadCurrent(ref,ref->generation) || r->kind!=1) return 0;\n    ent=g_entities+ref->slot;\n    q->version=COD1_TREE_API;q->bytes=sizeof(*q);q->key=r->tree.key;\n    q->gameTime=level.time;q->topology=r->tree.topology;q->expected=r->tree.revision;\n    q->modelIndex=ent->s.modelindex;\n    if (q->modelIndex) {\n        if (!ent->model || strlen(ent->model)>=sizeof(q->path)) return 0;\n        strcpy(q->path,ent->model);\n    } else if (ent->model && ent->model[0]) return 0;\n    if (r->parts.count) {\n        if (r->parts.count>=COD1_DOBJ_MODELS_MAX) return 0;\n        q->version=COD1_SCRIPT_COMPOSITION_API;q->bytes=sizeof(request);\n        request.parts=r->parts;\n    }\n    r->loading=1;\n    scriptModelScene=ref->epoch;\n    status=trap_Cod1DObjScriptModel(q,&out);\n    if (!r->loading || r->tree.key.lease!=q->key.lease ||\n        memcmp(&r->owner,ref,sizeof(*ref))) return 0;\n    r->loading=0;\n    if (status!=COD1_DOBJ_OK || !G_Cod1ScriptFrameEntered() ||\n        level.time!=q->gameTime || level.framenum!=frame ||\n        !ScriptModelThreadCurrent(ref,ref->generation) ||\n        memcmp(&r->parts,&request.parts,sizeof(r->parts)) ||\n        (unsigned)ent->s.modelindex!=q->modelIndex ||\n        strcmp(ent->model ? ent->model : \"\",q->path) ||\n        out.version!=COD1_TREE_API || out.bytes!=sizeof(out) ||\n        !out.frame || out.revision<=q->expected || (!!q->modelIndex != !!out.topology)) {\n        if (status!=COD1_DOBJ_OK && !q->expected) memset(&r->tree,0,sizeof(r->tree));\n        r->broken=1;\n        return 0;\n    }\n    r->tree.topology=out.topology;r->tree.revision=out.revision;\n    return G_Cod1ScriptRelink(ref,&previous) && level.time==q->gameTime &&\n        level.framenum==frame && G_Cod1ScriptFrameEntered() &&\n        G_Cod1ScriptTreeCurrent(ref,&r->tree) && r->tree.key.lease==q->key.lease &&\n        r->tree.revision==out.revision && !memcmp(&r->parts,&request.parts,sizeof(r->parts));\n}\n"))
edit('src/server/sv_cod1_dobj.inc',
 ("static uint64_t cdScriptFrame;",
  "static uint64_t cdScriptFrame;\n\n/* Rechecked after resource callbacks. A v2 header here always belongs\n * to the private full snapshot made by SV_Cod1DObjScriptModel. */\nstatic int CD_ScriptParts(const cod1ScriptParts_t *list) {\n    unsigned i,j;\n    if (!list->count || list->count>=COD1_DOBJ_MODELS_MAX) return COD1_DOBJ_INVALID;\n    for (i=0;i<list->count;++i) {\n        const cod1ScriptPart_t *p=list->part+i;\n        const char *path;\n        if (!p->index || p->index>=MAX_MODELS || !CD_Path(p->path,sizeof(p->path)) ||\n            strncmp(p->path,\"xmodel/\",7) || !p->path[7] ||\n            !CD_String(p->tag,sizeof(p->tag))) return COD1_DOBJ_INVALID;\n        for (j=0;p->tag[j];++j) {\n            unsigned char c=(unsigned char)p->tag[j];\n            if (c<32 || c>126 || (c>='A' && c<='Z')) return COD1_DOBJ_INVALID;\n        }\n        path=sv.configstrings[CS_MODELS+p->index];\n        if (!path || strcmp(path,p->path)) return COD1_DOBJ_STALE;\n    }\n    return COD1_DOBJ_OK;\n}"),
 ("    } else if (q->path[0]) return COD1_DOBJ_INVALID;",
  "    } else if (q->path[0]) return COD1_DOBJ_INVALID;\n    if (q->version==COD1_SCRIPT_COMPOSITION_API) {\n        const cod1ScriptComposition_t *request=(const cod1ScriptComposition_t *)q;\n        int status=CD_ScriptParts(&request->parts);\n        if (status!=COD1_DOBJ_OK) return status;\n    }"),
 ("int SV_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *request,cod1ScriptModelResult_t *out) {\n    cod1ScriptModelRequest_t q;\n    cod1ScriptModelResult_t result={0};\n    cod1DObjBuild_t build={0};\n    cod1DObjSummary_t summary;\n    sharedEntity_t *entity;\n    cdTreeSlot_t *s;\n    int status;\n    if (!request || !out || CD_ExportOverlap(request,sizeof(q),out,sizeof(result))) return COD1_DOBJ_INVALID;\n    q=*request;\n    if (q.version!=COD1_TREE_API || q.bytes!=sizeof(q)) return COD1_DOBJ_INVALID;\n    if (cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;\n    if (cod1DObjMutation==UINT64_MAX) return COD1_DOBJ_OVERFLOW;\n    status=CD_ScriptEligible(&q,&entity);\n    if (status!=COD1_DOBJ_OK) return status;\n    s=&cdTrees[q.key.slot];\n    if (q.modelIndex) {\n        build.version=COD1_DOBJ_VERSION;build.bytes=sizeof(build);\n        build.key=q.key;build.modelCount=1;\n        strcpy(build.models[0].model,q.path);\n        status=CD_BuildModel(&build,&summary,&q);\n        if (status!=COD1_DOBJ_OK) return status;\n        result.topology=summary.topologySerial;\n    } else {\n        cod1DObjInstance_t *old=cod1DObjInstances[q.key.slot];\n        CD_Mutated();\n        cod1DObjInstances[q.key.slot]=NULL;\n        if (old) CDT_Set(q.key.slot,s->owner,NULL);\n        if (old) {\n            CD_DisposeInstance(old);\n            unsigned i;\n            for (i=0;i<MAX_GENTITIES && !cod1DObjInstances[i];++i) {}\n            if (i==MAX_GENTITIES) cod1DObjEpoch=0;\n        }\n    }\n    if (!s->script) {\n        s->script=entity;s->scriptKey=q.key;\n        ++cdScriptCount;cdScriptEpoch=q.key.epoch;\n    }\n    s->scriptIndex=(int)q.modelIndex;\n    s->revision=cod1DObjMutation;\n    result.version=COD1_TREE_API;result.bytes=sizeof(result);\n    result.revision=s->revision;\n    result.frame=SV_Cod1DObjFrameWorkCurrent().generation;\n    *out=result;\n    return COD1_DOBJ_OK;\n}\n",
  "int SV_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *request,cod1ScriptModelResult_t *out) {\n    cod1ScriptComposition_t snapshot;\n    cod1ScriptModelRequest_t *q=&snapshot.base;\n    cod1ScriptModelResult_t result={0};\n    cod1DObjBuild_t build={0};\n    cod1DObjSummary_t summary;\n    sharedEntity_t *entity;\n    cdTreeSlot_t *s;\n    int status;\n    if (!request || !out || CD_ExportOverlap(request,sizeof(*q),out,sizeof(result))) return COD1_DOBJ_INVALID;\n    *q=*request;\n    if (q->version==COD1_SCRIPT_COMPOSITION_API) {\n        if (q->bytes!=sizeof(snapshot) ||\n            CD_ExportOverlap(request,sizeof(snapshot),out,sizeof(result))) return COD1_DOBJ_INVALID;\n        snapshot.parts=((const cod1ScriptComposition_t *)request)->parts;\n    } else if (q->version!=COD1_TREE_API || q->bytes!=sizeof(*q)) return COD1_DOBJ_INVALID;\n    if (cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;\n    if (cod1DObjMutation==UINT64_MAX) return COD1_DOBJ_OVERFLOW;\n    status=CD_ScriptEligible(q,&entity);\n    if (status!=COD1_DOBJ_OK) return status;\n    s=&cdTrees[q->key.slot];\n    if (q->modelIndex) {\n        build.version=COD1_DOBJ_VERSION;build.bytes=sizeof(build);\n        build.key=q->key;build.modelCount=1;\n        strcpy(build.models[0].model,q->path);\n        if (q->version==COD1_SCRIPT_COMPOSITION_API) {\n            unsigned i;\n            for (i=0;i<snapshot.parts.count;++i) {\n                const cod1ScriptPart_t *p=snapshot.parts.part+i;\n                cod1DObjModel_t *dest=build.models+build.modelCount++;\n                strcpy(dest->model,p->path);\n                strcpy(dest->tag,p->tag);\n            }\n        }\n        status=CD_BuildModel(&build,&summary,q);\n        if (status!=COD1_DOBJ_OK) return status;\n        result.topology=summary.topologySerial;\n    } else {\n        cod1DObjInstance_t *old=cod1DObjInstances[q->key.slot];\n        CD_Mutated();\n        cod1DObjInstances[q->key.slot]=NULL;\n        if (old) CDT_Set(q->key.slot,s->owner,NULL);\n        if (old) {\n            CD_DisposeInstance(old);\n            unsigned i;\n            for (i=0;i<MAX_GENTITIES && !cod1DObjInstances[i];++i) {}\n            if (i==MAX_GENTITIES) cod1DObjEpoch=0;\n        }\n    }\n    if (!s->script) {\n        s->script=entity;s->scriptKey=q->key;\n        ++cdScriptCount;cdScriptEpoch=q->key.epoch;\n    }\n    s->scriptIndex=(int)q->modelIndex;\n    s->revision=cod1DObjMutation;\n    result.version=COD1_TREE_API;result.bytes=sizeof(result);\n    result.revision=s->revision;\n    result.frame=SV_Cod1DObjFrameWorkCurrent().generation;\n    *out=result;\n    return COD1_DOBJ_OK;\n}\n"))
name=h+'g_cod1_script_model_parts.inc'
assert name not in before
put(root/name,inc('parts.inc').encode())
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
