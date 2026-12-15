from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0548')
prev=w.parent/'iteration-0547'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0547/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0549' and b['source']['after']['sha256']=='f0a3c0ea309054db6fa47f87d5e8ad6238b8ecf2169929fb3f16d1c5c5cee002'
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
name=h+'g_cod1_spatial_natives.inc'
entry='static int SpatialNativeInvoke(void *user,const GscSpatialNativeRequest *input,'
edit(name,('static int SpatialNativeBrush(const GscEntityRef *ref) {',
 'static int SpatialNativeBrushOwner(const GscEntityRef *ref,int allowTrigger) {'),
 ('        EntityTriggerOriginEligible(ent);','''        EntityTriggerOriginEligible(ent) ||
        (allowTrigger && EntityControlInlineModel(ent) &&
         G_Cod1DamageTriggerThreadCurrent(ref,ref->generation));
}
static int SpatialNativeBrush(const GscEntityRef *ref) {
    return SpatialNativeBrushOwner(ref,0);'''),
 before_line(entry,inc('point.inc')),
 ('        } else goto refuse;\n        hasBrush=1;', '''        } else {
            if(SpatialNativePointContact(input,&request,output,current,lease))return 1;
            EntityError(error,size,"isTouching requires current point or player and a linked inline brush");return 0;
        }
        hasBrush=1;'''))
edit("src/qcommon/cm_trace.c",
 ("void CM_TestInLeaf( traceWork_t *tw, cLeaf_t *leaf ) {",
  "static void CM_TestInLeaf( traceWork_t *tw, cLeaf_t *leaf, qboolean v59Point ) {"),
 ("void CM_TestBoxInBrush( traceWork_t *tw, cbrush_t *brush ) {",
  "static void CM_TestBoxInBrush( traceWork_t *tw, cbrush_t *brush, qboolean v59Point ) {"),
 ("\t} else {\n\t\t// the first six planes are the axial planes, so we only\n\t\t// need to test the remainder\n\t\tfor ( i = 6 ; i < brush->numsides ; i++ ) {\n\t\t\tside = brush->sides + i;\n\t\t\tplane = side->plane;\n\n\t\t\t// adjust the plane distance apropriately for mins/maxs\n",
  "\t} else if ( v59Point ) {\n\t\t// ENGINE keeps the plane sum in x87 registers until the sign test.\n\t\t// A stationary point has no support offset on any side.\n\t\tfor ( i = 6 ; i < brush->numsides ; i++ ) {\n\t\t\tdouble dot;\n\t\t\tplane = brush->sides[i].plane;\n\t\t\tdot = (double)tw->start[0] * plane->normal[0]\n\t\t\t\t+ (double)tw->start[1] * plane->normal[1]\n\t\t\t\t+ (double)tw->start[2] * plane->normal[2];\n\t\t\tif ( dot > plane->dist ) {\n\t\t\t\treturn;\n\t\t\t}\n\t\t}\n\t} else {\n\t\t// the first six planes are the axial planes, so we only\n\t\t// need to test the remainder\n\t\tfor ( i = 6 ; i < brush->numsides ; i++ ) {\n\t\t\tside = brush->sides + i;\n\t\t\tplane = side->plane;\n\n\t\t\t// adjust the plane distance apropriately for mins/maxs\n"),
 ("\n\t\tCM_TestBoxInBrush( tw, b );\n",
  "\n\t\tCM_TestBoxInBrush( tw, b, v59Point );\n"),
 ("\tcmod = CM_ClipHandleToModel( h );\n\tCM_TestInLeaf( tw, &cmod->leaf );\n",
  "\tcmod = CM_ClipHandleToModel( h );\n\tCM_TestInLeaf( tw, &cmod->leaf, qfalse );\n"),
 ("\tfor ( i = 0 ; i < ll.count ; i++ ) {\n\t\tCM_TestInLeaf( tw, &cm.leafs[leafs[i]] );\n",
  "\tfor ( i = 0 ; i < ll.count ; i++ ) {\n\t\tCM_TestInLeaf( tw, &cm.leafs[leafs[i]], qfalse );\n"),
 ("\t\t\t} else if ( nativeRaw && model == BOX_MODEL_HANDLE ) {\n\t\t\t\tCM_TestInLeaf( &tw, &cmod->leaf );\n",
  "\t\t\t} else if ( nativeRaw && model == BOX_MODEL_HANDLE ) {\n\t\t\t\tCM_TestInLeaf( &tw, &cmod->leaf, qfalse );\n"),
 ("\t\t\t\ttw.sphere.use = qfalse;\n\t\t\t\tCM_TestInLeaf( &tw, &cmod->leaf );\n",
  "\t\t\t\ttw.sphere.use = qfalse;\n\t\t\t\tCM_TestInLeaf( &tw, &cmod->leaf, qfalse );\n"),
 ("\t\t\t{\n\t\t\t\tCM_TestInLeaf( &tw, &cmod->leaf );\n",
  "\t\t\t{\n\t\t\t\tqboolean v59Point = !geometryOnly && !nativeRaw && !tw.sphere.use &&\n\t\t\t\t\tmodel > 0 && model < cm.numSubModels &&\n\t\t\t\t\ttw.size[0][0] == 0 && tw.size[0][1] == 0 && tw.size[0][2] == 0 &&\n\t\t\t\t\ttw.size[1][0] == 0 && tw.size[1][1] == 0 && tw.size[1][2] == 0 &&\n\t\t\t\t\tCM_HasV59();\n\t\t\t\tCM_TestInLeaf( &tw, &cmod->leaf, v59Point );\n"))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
