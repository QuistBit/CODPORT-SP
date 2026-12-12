"""Repeat only the changed dependency, using the installed v14 clip."""
import hashlib,sys,zipfile
from pathlib import Path
w=Path("build/native-game-runtime/iteration-0394")
with zipfile.ZipFile(sys.argv[1]) as z:
    data=z.read("xanim/crouch2prone_gunsupport")
assert len(data)==6039 and hashlib.sha256(data).hexdigest()=="19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704"
(w/"input.local").write_bytes(data)
f=(w/"frame_probe.c").read_text()
s=(w/"session_probe.c").read_text()
assert s.count("test_marker")==1
s=s.replace("test_marker",r'anim_pose = \\\"prone\\\"')
f=f.replace('control<=4','control==0')
i=f.index('static c1ar14Root_t root;')
j=f.index('    notify.flags[1].token=2;',i)
f=f[:i]+r'''static c1ar14Root_t *root;
static c1ab14Clip_t *body;
static c1anm14Metadata_t meta;
static void Resources(void) {
    cod1DObjSummary_t *model=&cod1Actors[0].dobj.summary;
    unsigned char data[6039];
    FILE *p=fopen("input.local","rb");
    CHECK(p && fread(data,1,sizeof(data),p)==sizeof(data) && !fclose(p));
    CHECK(C1AB14_DecodePair(data,sizeof(data),&root,&body));
    CHECK(root->frames==26 && root->bones==54 && root->fps==30 && body->bones==root->bones);
    CHECK(C1AGM14_Build(root,&meta) && meta.authoredCount==1 && meta.notes[0].phase==.56f);
    model->version=COD1_DOBJ_VERSION;
    model->bytes=sizeof(*model);
    model->modelCount=1;
    model->boneCount=body->bones;
    model->topologySerial=7;
    cod1LocoResources.epoch=77;
    cod1LocoResources.revision=41;
    cod1LocoResources.leaf[1].root=root;
    cod1LocoResources.leaf[1].body=body;
    cod1LocoResources.metadata[1]=cod1LocoResources.leaf[1].metadata=&meta;
    cod1LocoResources.frequency[1]=meta.frequency;
''' + f[j:]
for token in ('nodes','notify.flags','notify.generation','cod1LocoResources.leaf','cod1LocoResources.metadata','cod1LocoResources.frequency'):
    f=f.replace(token+'[1]',token+'[273]')
f=f.replace('ActorGenericNameSet(r,1,','ActorGenericNameSet(r,273,').replace('C1XAnimGet(&o->tree,1)','C1XAnimGet(&o->tree,273)').replace('token=2;','token=274;')
f=f.replace('.125f','.53f').replace('.1925f','.5612f').replace('.375f','.59f')
f=f.replace('row->server.phase==phase','fabsf(row->server.phase-phase)<1e-6f').replace('nodes[273].phase==phase','fabsf(nodes[273].phase-phase)<1e-6f')
f=f.replace('    CHECK(row && row->server.oldPhase',r'''    CHECK(row);
    printf("ordinal=273 old=%.9g phase=%.9g cursor=%d\n",row->server.oldPhase,row->server.phase,row->flag.cursor);
    CHECK(row && row->server.oldPhase''')
f=f.replace('        StopProbe(gscTestSession);','        StopProbe(gscTestSession);\n        C1AR14_Free(root); C1AB14_Free(body); root=NULL; body=NULL;')
f=f.replace(r'cursor=%d\\n',r'cursor=%d\n')
for stem,content in [('frame',f),('session',s)]:
    (w/(stem+'_clip.c')).write_bytes(content.encode())
