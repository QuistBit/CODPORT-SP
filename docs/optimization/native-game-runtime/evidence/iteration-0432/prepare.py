"""E0434 isolated ENGINE proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0432/compact')
e=Path(__file__).resolve().parent
base=w.parent.parent/'iteration-0429/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='7d5b51400ad33eb4f3d46acd6e8586486573faf4e48969489a3c5cb8cb8e00aa'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path('src')/('qcommon' if name=='cod1_dobj_bone_query.h' else 'server')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
change('sv_cod1_dobj_pool.h',[
 ('#include "sv_cod1_model_collision.h"','#include "sv_cod1_model_collision.h"\n#include "../qcommon/cod1_actor_dobj_pose14.h"'),
 ('    c1mrResource_t *resource;', '''    c1mrResource_t *resource;
    float (*scriptBind)[4];
    int scriptDecoded;'''),
 ('if (entry->resource) Z_Free(entry->resource);','''if (entry->scriptBind) Z_Free(entry->scriptBind);
            if (entry->resource) Z_Free(entry->resource);''')])
change('sv_cod1_dobj.inc',[
 ('typedef struct cdAssets_s cdAssets_t;','typedef struct cdScriptPose_s cdScriptPose_t;\ntypedef struct cdAssets_s cdAssets_t;'),
 ('    cdTreeView_t server, client;', '    cdTreeView_t server, client;\n    cdScriptPose_t *pose;'),
 ('    cdTree_t *old = s->owner;', '''    cdTree_t *old = s->owner;
    /* Mutable server pose cannot follow an old client association. */
    if (s->pose) { Z_Free(s->pose); s->pose=NULL; }'''),
 ('    svC1ModelCollision_t *collision = NULL;', '    float (*bindQ)[4] = NULL;\n    svC1ModelCollision_t *collision = NULL;'),
 ('if (!entry->registeredBase.scene && !Q_stricmp(entry->path, path))', '''if (!entry->registeredBase.scene && (!cdScriptBuild || entry->scriptDecoded) &&
            !Q_stricmp(entry->path, path))'''),
 ('''    if (!C1MR_CompleteResource(path, resource->model.lodName[0], partsData,
        (size_t)partsSize, resource)) goto finished;''','''    if (!C1MR_CompleteResource(path, resource->model.lodName[0], partsData,
        (size_t)partsSize, resource)) goto finished;
    if (cdScriptBuild) {
        c1aw14Skeleton_t *raw=NULL;
        if (C1AW14_Decode(partsData,(size_t)partsSize,&raw)) {
            size_t bytes=raw->source.boneCount*sizeof(*bindQ);
            if (raw->source.boneCount==resource->skeleton.boneCount) {
                bindQ=Z_Malloc((int)bytes);
                if (bindQ) memcpy(bindQ,raw->bindQ,bytes);
            }
            C1AW14_Free(raw);
        }
    }'''),
 ('        Z_Free(resource);\n        return status;', '        if (bindQ) Z_Free(bindQ);\n        Z_Free(resource);\n        return status;'),
 ('        Z_Free(resource);\n        return COD1_DOBJ_OVERFLOW;', '        if (bindQ) Z_Free(bindQ);\n        Z_Free(resource);\n        return COD1_DOBJ_OVERFLOW;'),
 ('    entry->references = 1; entry->resource = resource;', '    entry->scriptBind=bindQ; entry->scriptDecoded=cdScriptBuild!=NULL;\n    entry->references = 1; entry->resource = resource;')])
change('sv_cod1_play_api.inc',[
 ('#include "../qcommon/cod1_actor_generic_clock14.h"','''#include "../qcommon/cod1_actor_generic_clock14.h"
#include "../qcommon/cod1_actor_sparse_tree14.h"
#include "../qcommon/cod1_dobj_bone_query.h"'''),
 ('    const c1ar14Root_t *clips[32];','    const c1ar14Root_t *clips[32];\n    const c1ab14Clip_t *body[32];'),
 ('        if (a->clips[i]) C1AR14_Free', '        C1AB14_Free((c1ab14Clip_t *)a->body[i]);\n        if (a->clips[i]) C1AR14_Free'),
 ('    c1ar14Root_t *clip=NULL;', '    c1ar14Root_t *clip=NULL;\n    c1ab14Clip_t *body=NULL;'),
 ('    if (bytes) FS_FreeFile(bytes);','''    /* Keep the same winning bytes. Absent channels deny a fresh pose,
     * without weakening or narrowing existing clock-only admission. */
    if (ok && C1AB14_DecodeBody(bytes,(size_t)n,clip,&body)) a->body[i]=body;
    if (bytes) FS_FreeFile(bytes);'''),
 ('    *out=result;\n    return COD1_DOBJ_OK;\n}', '    *out=result;\n    return COD1_DOBJ_OK;\n}\n\n'+(e/'rows.inc').read_text(encoding="utf-8-sig").rstrip())])
change('cod1_dobj_bone_query.h',[
 ('/* GAME borrows', '''/* Borrow one ENGINE model without constructing an eight-model assembly.
 * The immutable topology owns the local positions. The resource pool keeps
 * the unnormalised bind quaternions under the same resource identity. */
typedef struct {
    const c1dtTopology_t *top;
    const float (*bindQ)[4];
    unsigned count;
} c1DObjSingle_t;

 /* GAME borrows'''),
 ('    const c1ad14Resource_t *resource;', '    const c1ad14Resource_t *resource;\n    const c1DObjSingle_t *single;'),
 ('    cache->resource=NULL;', '    cache->resource=NULL;\n    cache->single=NULL;'),
 ('static int C1DObjBoneReady(','''static int C1DObjBonesResetSingle(c1DObjBones_t *cache,const c1DObjSingle_t *single,
                                    uint64_t generation){
    const c1dtTopology_t *top;
    if(!C1DObjBonesReset(cache,NULL,0) || !single || !generation || !single->bindQ ||
       !(top=single->top) || top->modelCount!=1 || !top->models[0].resource ||
       top->models[0].firstBone || !single->count || single->count>=128 ||
       single->count!=top->boneCount || single->count!=top->models[0].boneCount ||
       single->count!=top->models[0].resource->skeleton.boneCount)return 0;
    cache->single=single;
    cache->generation=generation;
    cache->pose.bones=single->count;
    return 1;
}

static int C1DObjBoneReady('''),
 ('return cache && cache->resource &&','return cache && (cache->resource || cache->single) &&'),
 ('if(!cache||!cache->resource||!out||','if(!cache||(!cache->resource&&!cache->single)||!out||'),
 ('top=&cache->resource->assembly->topology;', 'top=cache->resource?&cache->resource->assembly->topology:cache->single->top;'),
 ('const c1dtTopology_t *top=&resource->assembly->topology;', 'const c1dtTopology_t *top=resource?&resource->assembly->topology:cache->single->top;'),
 ('        const c1aw14Skeleton_t *s;', '        const c1mrSkeleton_t *source;\n        const float (*bindQ)[4];'),
 ('''        if(b->modelIndex>=resource->assembly->count ||
           !(s=resource->raw[b->modelIndex]) || s->magic!=C1AW14_MAGIC ||
           b->localBone>=s->source.boneCount || parent< -1 || parent>=(int)n)return 0;''','''        if(resource){
            const c1aw14Skeleton_t *s;
            if(b->modelIndex>=resource->assembly->count ||
               !(s=resource->raw[b->modelIndex]) || s->magic!=C1AW14_MAGIC)return 0;
            source=&s->source;
            bindQ=s->bindQ;
        }else{
            if(b->modelIndex || b->localBone>=cache->single->count)return 0;
            source=&top->models[0].resource->skeleton;
            bindQ=cache->single->bindQ;
        }
        if(b->localBone>=source->boneCount || parent< -1 || parent>=(int)n)return 0;'''),
 ('s->bindQ[b->localBone][k]','bindQ[b->localBone][k]'),
 ('s->source.local[b->localBone].p[k]','source->local[b->localBone].p[k]'),
 ('if(!cache||!cache->resource||!plan||','if(!cache||(!cache->resource&&!cache->single)||!plan||')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
