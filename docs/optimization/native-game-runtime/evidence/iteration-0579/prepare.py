from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0579')
prev=w.parent/'iteration-0578'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0578/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0580' and b['source']['after']['sha256']=='52d5976f936b9aa07ab9cd1b22013fec16434809eb86052c78f53672e78a7852'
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

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit('src/qcommon/cod1_dobj_bone_query.h',
 ("static int C1DObjBonesResetSingle(c1DObjBones_t *cache,const c1DObjSingle_t *single,\n                                    uint64_t generation){\n    const c1dtTopology_t *top;\n    if(!C1DObjBonesReset(cache,NULL,0) || !single || !generation || !single->bindQ ||\n       !(top=single->top) || top->modelCount!=1 || !top->models[0].resource ||\n       top->models[0].firstBone || !single->count || single->count>=128 ||\n       single->count!=top->boneCount || single->count!=top->models[0].boneCount ||\n       single->count!=top->models[0].resource->skeleton.boneCount)return 0;\n    cache->single=single;\n    cache->generation=generation;\n    cache->pose.bones=single->count;\n    return 1;\n}\n",
  "/* Borrow one immutable view per accepted model. A skipped attachment\n * has no row here. Every view is local to the same topology generation. */\nstatic int C1DObjBonesResetViews(c1DObjBones_t *cache,const c1DObjSingle_t *views,\n                                 unsigned count,uint64_t generation){\n    const c1dtTopology_t *top;\n    unsigned i,first=0;\n    if(!C1DObjBonesReset(cache,NULL,0) || !views || !generation || !count ||\n       count>C1DT_MAX_MODELS || !(top=views->top) || count!=top->modelCount ||\n       !top->boneCount || top->boneCount>=C1DT_MAX_BONES)return 0;\n    for(i=0;i<count;++i){\n        const c1dtModel_t *model=top->models+i;\n        const c1DObjSingle_t *v=views+i;\n        if(!model->resource || model->firstBone!=first || !v->bindQ ||\n           v->top!=top || !v->count || v->count!=model->boneCount ||\n           v->count!=model->resource->skeleton.boneCount || v->count>top->boneCount-first)return 0;\n        first+=v->count;\n    }\n    if(first!=top->boneCount)return 0;\n    cache->single=views;\n    cache->generation=generation;\n    cache->pose.bones=top->boneCount;\n    return 1;\n}\nstatic int C1DObjBonesResetSingle(c1DObjBones_t *cache,const c1DObjSingle_t *single,\n                                    uint64_t generation){\n    return C1DObjBonesResetViews(cache,single,1,generation);\n}\n"),
 ("            if(b->modelIndex || b->localBone>=cache->single->count)return 0;\n            source=&top->models[0].resource->skeleton;\n            bindQ=cache->single->bindQ;\n",
  "            const c1DObjSingle_t *view;\n            if(b->modelIndex>=top->modelCount || b->modelIndex>=C1DT_MAX_MODELS)return 0;\n            view=cache->single+b->modelIndex;\n            if(view->top!=top || b->localBone>=view->count || !view->bindQ ||\n               top->models[b->modelIndex].firstBone+b->localBone!=n)return 0;\n            source=&top->models[b->modelIndex].resource->skeleton;\n            bindQ=view->bindQ;\n"))
edit('src/server/sv_cod1_play_api.inc',
 ("    uint64_t topology, revision, resource;\n    c1DObjSingle_t single;\n",
  "    uint64_t topology, revision, resource[C1DT_MAX_MODELS];\n    unsigned count;\n    c1DObjSingle_t views[C1DT_MAX_MODELS];\n"),
 ("static int CDS_Index(const c1dtTopology_t *top,const char *name) {\n",
  "/* Check the accumulated ranges separately from a missing name. */\nstatic int CDS_NamesValid(const c1dtTopology_t *top) {\n    unsigned i,offset=0;\n    if (!top || !top->modelCount || top->modelCount>C1DT_MAX_MODELS ||\n        !top->boneCount || top->boneCount>=C1DT_MAX_BONES) return 0;\n    for (i=0;i<top->modelCount;++i) {\n        const c1dtModel_t *m=top->models+i;\n        if (m->firstBone!=offset || !C1DT_ResourceValid(m->resource) ||\n            m->boneCount!=m->resource->skeleton.boneCount ||\n            m->boneCount>top->boneCount-offset) return 0;\n        offset+=m->boneCount;\n    }\n    return offset==top->boneCount;\n}\nstatic int CDS_Index(const c1dtTopology_t *top,const char *name) {\n"),
 ("            if (index<0 && top && top->modelCount==1 && top->models[0].resource &&\n                !top->models[0].firstBone && top->models[0].boneCount==top->boneCount &&\n                top->boneCount<128 && top->boneCount==top->models[0].resource->skeleton.boneCount &&\n                C1DT_ResourceValid(top->models[0].resource)) return COD1_DOBJ_TAG_ABSENT;\n",
  "            if (index<0 && CDS_NamesValid(top)) return COD1_DOBJ_TAG_ABSENT;\n"),
 ("/* ENGINE 478FC0 binds the last channel of a name to its first physical\n * occurrence. A missing channel does not contribute to any physical bone.\n * This differs from a tag lookup. Here the script DObj owns one model. */\nstatic int CDS_Map(const c1dtTopology_t *top,const c1ab14Clip_t *body,unsigned char *map) {\n    unsigned i,j;\n    unsigned char staged[128],used[128]={0};\n    const c1dtModel_t *model;\n    const c1mrSkeleton_t *s;\n    if (!map || !top || top->modelCount!=1 || !top->boneCount || top->boneCount>=128 ||\n        !body || body->magic!=C1AB14_MAGIC || !body->bones || body->bones>=128) return 0;\n    model=top->models;\n    if (!model->resource || model->firstBone || model->boneCount!=top->boneCount ||\n        !C1DT_ResourceValid(model->resource)) return 0;\n    s=&model->resource->skeleton;\n    if (s->boneCount!=top->boneCount) return 0;\n    memset(staged,127,body->bones);\n    for (i=body->bones;i>0;--i) {\n        char lower[C1MR_NAME_MAX];\n        const char *name=body->bone[i-1].name;\n        for (j=0;j<sizeof(body->bone[0].name) && j<sizeof(lower);++j) {\n            unsigned c=(unsigned char)name[j];\n            if (c>=128) return 0;\n            lower[j]=(char)(c>='A' && c<='Z'?c+32:c);\n            if (!c) break;\n        }\n        if (!j || j==sizeof(body->bone[0].name) || j==sizeof(lower)) return 0;\n        for (j=0;j<s->boneCount;++j) {\n            if (strcmp(s->boneName[j],lower)) continue;\n            if (!used[j]) {\n                used[j]=1;\n                staged[i-1]=(unsigned char)j;\n            }\n            break;\n        }\n    }\n    memcpy(map,staged,body->bones);\n    return 1;\n}\n",
  "/* ENGINE 478FC0: the last channel of a name maps to its first\n * physical occurrence, scanning accepted models in order. Other\n * channels keep the native sentinel. Tag lookup uses 476190 instead. */\nstatic int CDS_Map(const c1dtTopology_t *top,const c1ab14Clip_t *body,unsigned char *map) {\n    unsigned i,j,k;\n    unsigned char staged[128],used[128]={0};\n    if (!map || !CDS_NamesValid(top) ||\n        !body || body->magic!=C1AB14_MAGIC || !body->bones || body->bones>=128) return 0;\n    memset(staged,127,body->bones);\n    for (i=body->bones;i>0;--i) {\n        char lower[C1MR_NAME_MAX];\n        const char *name=body->bone[i-1].name;\n        for (j=0;j<sizeof(body->bone[0].name) && j<sizeof(lower);++j) {\n            unsigned c=(unsigned char)name[j];\n            if (c>=128) return 0;\n            lower[j]=(char)(c>='A' && c<='Z'?c+32:c);\n            if (!c) break;\n        }\n        if (!j || j==sizeof(body->bone[0].name) || j==sizeof(lower)) return 0;\n        for (k=0;k<top->modelCount;++k) {\n            const c1dtModel_t *model=top->models+k;\n            const c1mrSkeleton_t *s=&model->resource->skeleton;\n            for (j=0;j<model->boneCount;++j) {\n                unsigned bone;\n                if (strcmp(s->boneName[j],lower)) continue;\n                bone=model->firstBone+j;\n                if (!used[bone]) {\n                    used[bone]=1;\n                    staged[i-1]=(unsigned char)bone;\n                }\n                break;\n            }\n            if (j<model->boneCount) break;\n        }\n    }\n    memcpy(map,staged,body->bones);\n    return 1;\n}\n"),
 ("CDS_Map(pose->single.top,",
  "CDS_Map(pose->views[0].top,"),
 ("    int index;\n    if (!model || cod1DObjBuildBusy",
  "    int index;\n    unsigned i;\n    if (!model || cod1DObjBuildBusy"),
 ("    if (object->entity!=ent || object->topology.modelCount!=1) return -1;\n",
  "    if (object->entity!=ent || !object->topology.modelCount ||\n        object->topology.modelCount>C1DT_MAX_MODELS) return -1;\n"),
 ("    if (want!=index || !entry->scriptBind || !row) return -1;\n    pose=slot->pose;\n    if (!pose) {\n        pose=Z_Malloc(sizeof(*pose));\n        if (!pose) return -1;\n        memset(pose,0,sizeof(*pose));\n        pose->topology=model->topology;\n        pose->revision=model->expected;\n        pose->resource=entry->identity;\n        pose->single.top=&object->topology;\n        pose->single.bindQ=entry->scriptBind;\n        pose->single.count=pose->bank.bones=object->topology.boneCount;\n        slot->pose=pose;\n    }\n    if (pose->topology!=model->topology || pose->revision!=model->expected ||\n        pose->resource!=entry->identity ||\n        pose->single.top!=&object->topology || pose->single.bindQ!=entry->scriptBind) return -1;\n    if (frame!=pose->bones.generation &&\n        !C1DObjBonesResetSingle(&pose->bones,&pose->single,frame)) return -1;\n",
  "    if (want!=index || !row) return -1;\n    pose=slot->pose;\n    if (pose && (pose->topology!=model->topology || pose->revision!=model->expected ||\n                 pose->bank.bones!=object->topology.boneCount || pose->count!=object->topology.modelCount)) return -1;\n    /* CD_QueryResourcesValid already checked all references and offsets.\n     * Also seal the raw bind arrays, even on a hit in the pose cache. */\n    for (i=0;i<object->topology.modelCount;++i) {\n        const cod1DObjResourceEntry_t *part=cod1DObjResources+object->resources[i].slot;\n        if (!part->scriptBind || !part->scriptDecoded) return -1;\n        if (pose && (pose->resource[i]!=part->identity ||\n            pose->views[i].top!=&object->topology || pose->views[i].bindQ!=part->scriptBind ||\n            pose->views[i].count!=object->topology.models[i].boneCount)) return -1;\n    }\n    if (!pose) {\n        pose=Z_Malloc(sizeof(*pose));\n        if (!pose) return -1;\n        memset(pose,0,sizeof(*pose));\n        pose->topology=model->topology;\n        pose->revision=model->expected;\n        pose->count=object->topology.modelCount;\n        pose->bank.bones=object->topology.boneCount;\n        for (i=0;i<pose->count;++i) {\n            const cod1DObjResourceEntry_t *part=cod1DObjResources+object->resources[i].slot;\n            pose->resource[i]=part->identity;\n            pose->views[i].top=&object->topology;\n            pose->views[i].bindQ=part->scriptBind;\n            pose->views[i].count=object->topology.models[i].boneCount;\n        }\n        slot->pose=pose;\n    }\n    if (frame!=pose->bones.generation &&\n        !C1DObjBonesResetViews(&pose->bones,pose->views,pose->count,frame)) return -1;\n"))
edit('src/game/g_cod1_entity_host.h',
 ("void G_Cod1EntityLinkOriginBorn(const GscEntityRef*);",
  "void G_Cod1EntityLinkOriginBorn(const GscEntityRef*);\nvoid G_Cod1EntityLinkBrushBorn(const GscEntityRef*);\nint G_Cod1EntityLinkBrushFrame(gentity_t*);"))
edit('src/game/g_cod1_mapspawn.h',
 ("    if(!Cod1PathEntityBrushBorn(ent,&pathEntity,pathSpawnFlags)){\n        G_Error(\"CoD1 brush path metadata registration refused\");return;\n    }\n",
  "    if(!Cod1PathEntityBrushBorn(ent,&pathEntity,pathSpawnFlags)){\n        G_Error(\"CoD1 brush path metadata registration refused\");return;\n    }\n    G_Cod1EntityLinkBrushBorn(&pathEntity);\n"))
edit('src/game/gsc_host/g_cod1_entity_links.inc',
 ("float local[12];int named;} C1EntityLink;",
  "float local[12];int named,brushIndex;} C1EntityLink;"),
 ("static int EntityLinkCapable(const GscEntityRef*r){const gentity_t*e;",
  "/* GAME 397B0 installs an inline solid and shares the 39640 mover\n * eligibility bit with the other script mover constructors. Only the\n * real brush constructor may record the allocation and inline index. */\nvoid G_Cod1EntityLinkBrushBorn(const GscEntityRef *r){\n    const gentity_t *e;\n    C1EntityLink *edge;\n    if(!r || r->slot<MAX_CLIENTS || r->slot>=ENTITYNUM_WORLD ||\n       !G_Cod1EntitySameAllocation(r) || EntityLinkOwner(r))return;\n    e=g_entities+r->slot;\n    if(!e->classname || strcmp(e->classname,\"script_brushmodel\") || e->client ||\n       e->s.eType!=ET_MOVER || !e->r.bmodel || !e->r.linked ||\n       e->r.contents!=CONTENTS_SOLID || !EntityControlInlineModel(e))return;\n    edge=cod1EntityLinks+r->slot;\n    memset(edge,0,sizeof(*edge));\n    edge->owner=*r;edge->brushIndex=e->s.modelindex;\n}\nstatic int EntityLinkBrushCurrent(const GscEntityRef *r,const gentity_t *e){\n    const C1EntityLink *edge=cod1EntityLinks+r->slot;\n    if(e->s.modelindex!=edge->brushIndex || !ScriptBrushThreadCurrent(r,r->generation) ||\n       e->tagParent || e->tagName || e->neverFree || e->teamchain || e->teammaster ||\n       (e->flags&FL_TEAMSLAVE) || e->client || (e->r.svFlags&(SVF_BOT|SVF_CASTAI)))return 0;\n    return e->s.solid==SOLID_BMODEL ||\n        (!e->r.contents && !e->s.solid && !e->clipmask && G_Cod1ScriptBrushNonsolidOwned(r));\n}\nstatic int EntityLinkCapable(const GscEntityRef*r){const gentity_t*e;"),
 (" if(r->slot<MAX_CLIENTS)return G_Cod1PlayerLinkReady(r);\n",
  " if(r->slot<MAX_CLIENTS)return G_Cod1PlayerLinkReady(r);\n if(cod1EntityLinks[r->slot].brushIndex)return EntityLinkBrushCurrent(r,e);\n"),
 ("linkto requires current own script_origin constructor/parent/clock and supported parent transform",
  "linkto requires a current child constructor, parent and clock with a supported transform"),
 ("int G_Cod1PlayerLinkOccupied(int slot){",
  "/* 26720 -> 26808. A live link owns the mover transform. In particular\n * TR_INTERPOLATE here is not a request for a second platform move. */\nint G_Cod1EntityLinkBrushFrame(gentity_t *e){\n    GscEntityRef ref;\n    const C1EntityLink *edge;\n    int slot,contents,clipmask,solid;\n    vec3_t mins,maxs;\n    if(!e || (slot=e->s.number)<MAX_CLIENTS || slot>=ENTITYNUM_WORLD)return 0;\n    edge=cod1EntityLinks+slot;\n    if(!edge->brushIndex || !edge->parent.epoch)return 0;\n    if(e!=g_entities+slot || !G_Cod1EntityCapture(e,&ref) ||\n       !EntityLinkCapable(&ref))return -1;\n    contents=e->r.contents;clipmask=e->clipmask;solid=e->s.solid;\n    memcpy(mins,e->r.mins,sizeof(mins));memcpy(maxs,e->r.maxs,sizeof(maxs));\n    if(!G_Cod1EntityLinkRunEntity(e) || !EntityLinkCapable(&ref) ||\n       !e->r.linked || e->r.contents!=contents || e->clipmask!=clipmask ||\n       e->s.solid!=solid || memcmp(e->r.mins,mins,sizeof(mins)) ||\n       memcmp(e->r.maxs,maxs,sizeof(maxs)))return -1;\n    return 1;\n}\nint G_Cod1PlayerLinkOccupied(int slot){"))
edit('src/game/g_mover.c',
 ("\t// if stationary at one of the positions, don't move anything\n\tif ( ent->s.pos.trType != TR_STATIONARY || ent->s.apos.trType != TR_STATIONARY ) {\n\t\tG_MoverTeam( ent );\n\t}\n",
  "#if defined(COD1_GSC_R216_GAMEPLAY_WIP) && COD1_GSC_R216_GAMEPLAY_WIP\n\t{\n\t\tint linked=G_Cod1EntityLinkBrushFrame(ent);\n\t\tif(linked<0){G_Error(\"CoD linked brush lost its current owner\");return;}\n\t\tif(linked){\n\t\t\t/* Retire displaced axis receipts, then run the ordinary think. */\n\t\t\tif(G_Cod1ScriptMotionFrame(ent)==2)return;\n\t\t\tG_Cod1YawMotionFinish(ent);\n\t\t\tG_RunThink(ent);\n\t\t\treturn;\n\t\t}\n\t}\n#endif\n\t// if stationary at one of the positions, don't move anything\n\tif ( ent->s.pos.trType != TR_STATIONARY || ent->s.apos.trType != TR_STATIONARY ) {\n\t\tG_MoverTeam( ent );\n\t}\n"))
revision_headers=json.loads(prior(578,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
