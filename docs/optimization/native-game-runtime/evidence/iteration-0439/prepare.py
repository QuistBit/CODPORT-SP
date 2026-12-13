"""E0441 isolated ENGINE/GAME proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0439')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0438/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='a42d22f094ce47ef40e9034cb80ffd57e17b4e015c49d72e4c3fead42bde4134'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path('src')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
def body(k):return (e/k).read_text(encoding="utf-8-sig").rstrip()
change('game/cod1_dobj.h',[('    COD1_DOBJ_STALE = -4','''    COD1_DOBJ_STALE = -4,
    /* Validated index-only lookup. Returns a sealed result with index -1. */
    COD1_DOBJ_TAG_ABSENT = -5''')])
p='server/sv_cod1_play_api.inc'
change(p,[
    ('if (!c) { lower[i]=0;return C1DT_FindBone(top,lower); }','''if (!c) {
            int index;
            lower[i]=0;
            index=C1DT_FindBone(top,lower);
            if (index<0 && top && top->modelCount==1 && top->models[0].resource &&
                !top->models[0].firstBone && top->models[0].boneCount==top->boneCount &&
                top->boneCount<128 && top->boneCount==top->models[0].resource->skeleton.boneCount &&
                C1DT_ResourceValid(top->models[0].resource)) return COD1_DOBJ_TAG_ABSENT;
            return index;
        }'''),
    ('    index=CDS_Index(&object->topology,name);','''    index=CDS_Index(&object->topology,name);
    if (index==COD1_DOBJ_TAG_ABSENT && want==-1) return index;'''),
    ('    if (index<0 || frame!=SV_Cod1DObjFrameWorkCurrent().generation)','''    if ((index<0 && index!=COD1_DOBJ_TAG_ABSENT) ||
        frame!=SV_Cod1DObjFrameWorkCurrent().generation)'''),
    ('result.revision=m->expected;result.index=index;', '''result.revision=m->expected;
    if (index==COD1_DOBJ_TAG_ABSENT) {
        result.index=-1;
        *out=result;
        return COD1_DOBJ_TAG_ABSENT;
    }
    result.index=index;''')])
mark='int G_Cod1ScriptTreeCurrent(const GscEntityRef *,const GscTreeModel *);'
change('game/g_cod1_entity_host.h',[(mark,mark+'\nint G_Cod1ScriptRelink(const GscEntityRef *,const GscTreeModel *);')])
p='game/gsc_host/g_cod1_script_model_thread.inc'
data=(base/'src'/p).read_text(encoding="utf-8")
sig=data[data.index('static int ScriptTagRead('):data.index('    cod1ScriptTagRequest_t in=')]
change(p,[
    ('    cod1ScriptModelResult_t out={0};','    cod1ScriptModelResult_t out={0};\n    GscTreeModel previous=r->tree;'),
    ('r->tree.revision=out.revision;\n    return 1;', 'r->tree.revision=out.revision;\n    return G_Cod1ScriptRelink(ref,&previous);'),
    (sig.rstrip(),sig.rstrip().replace('ScriptTagRead','ScriptTagQuery').replace('uint64_t turn)','uint64_t turn,int *missing)')+'\n    int status;'),
    ('    if (trap_Cod1DObjScriptTag(&in,&out)!=COD1_DOBJ_OK ||','''    status=trap_Cod1DObjScriptTag(&in,&out);
    if ((status!=COD1_DOBJ_OK && !(missing && expected==-1 && status==COD1_DOBJ_TAG_ABSENT)) ||'''),
    ('        out.index<0 || out.index>=128 || out.hasMatrix!=(unsigned)(expected>=0) ||','''        out.hasMatrix!=(unsigned)(expected>=0) ||'''),
    ('    *result=out;\n    return 1;\n}', '''    if (status==COD1_DOBJ_TAG_ABSENT) {
        if (out.index==-1)*missing=1;
        return 0;
    }
    if (out.index<0 || out.index>=128)return 0;
    *result=out;
    return 1;
}

'''+sig+'''    return ScriptTagQuery(ref,model,name,expected,result,child,turn,NULL);
}''')])
mark='static int EntityLinkContext('
change('game/gsc_host/g_cod1_entity_links.inc',[(mark,body('relink.inc')+'\n'+mark)])
change('game/gsc_host/g_cod1_gsc_test.c',[
    ('    cod1PlaySpace_t selected=GscTreeSpace(q);','    cod1PlaySpace_t selected=GscTreeSpace(q);\n    GscTreeModel previous=*model;'),
    ('    model->revision=revision;\n    return 1;', '    model->revision=revision;\n    return G_Cod1ScriptRelink(&q->entity,&previous);')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
