from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0485')
prev=w.parent/'iteration-0484'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0484/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1936
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
marker='/* Validate every activated leaf against its source and loop contract.'
edit(h+'g_cod1_actor_generic_host.inc',
 (marker,'''/* Sync is a property of the prepared hierarchy, independent of which
 * subsystem advances the leaf. The topology has already passed Build. */
static int ActorGenericClipMode(unsigned n,const c1ar14Root_t*root){
 unsigned p,mode=0;
 for(p=cod1GenericDefinitions[n].parent;p;p=cod1GenericDefinitions[p].parent)
  if(cod1GenericDefinitions[p].flags&3){mode=cod1GenericDefinitions[p].flags&3;break;}
 return !mode||((root->flags&1)==((mode==1)?1u:0u));
}
'''+marker),
 ('  unsigned p,mode=0;\n  if(generalClock<0)','  if(generalClock<0)'),
 ('''  for(p=cod1GenericDefinitions[i].parent;p;p=cod1GenericDefinitions[p].parent)if(cod1GenericDefinitions[p].flags&3){mode=cod1GenericDefinitions[p].flags&3;break;}
  if(mode&&((root->flags&1)!=((mode==1)?1u:0u)))return 0;''','''  if(!ActorGenericClipMode(i,root))return 0;'''))
marker='/* Read-only receiver validation. No tree acquisition, advancing or publication.'
edit(h+'g_cod1_actor_placed_init.inc',
 (marker,'''/* Borrow metadata inside the two synchronous map views only. Keep integer
 * identities across current(), never dereference a pre-callback pointer. */
typedef struct {
 uintptr_t root,body,metadata;
 unsigned flags,frames,bones,fps,notes,frequencyBits,borrowed;
} C1MapClipRead;
static int ActorMapClipRead(unsigned n,uint64_t epoch,C1MapClipRead*out){
 const C1LocoResources*r=&cod1LocoResources;
 const C1LocoLeaf*l;
 const c1ar14Root_t*root;
 const c1ab14Clip_t*body;
 const c1anm14Metadata_t*m;
 unsigned i;
 if(!n||n>=C1GA_COUNT||cod1GenericDefinitions[n].children||!epoch||r->epoch!=epoch||
    cod1EntityEpoch!=epoch||cod1GenericMapOwner.epoch!=epoch||!cod1GenericMapOwner.program||
    r->busy||r->revision==UINT64_MAX||cod1LocoStage||!r->count||!ActorFaceReady(epoch)||!ActorScriptedReady(epoch))return 0;
 l=r->leaf+n;root=l->root;body=l->body;m=l->metadata;
 if(!root||!body||!m||m!=r->metadata[n])return 0;
 if(l->borrowed){
  C1LocoLeaf owner={0};
  const char*name=cod1GenericNames[n].name;
  int look=C1AL14_Index(name),shuffle=look<0?ActorGenericShuffleIndex(name):-1;
  int face=look<0&&shuffle<0?ActorFaceLeafIndex(n):-1;
  int script=look<0&&shuffle<0&&face<0?ActorScriptedIndex(n):-1;
  if(!ActorLocomotionBorrow(&owner,name,look,shuffle,face,script,epoch)||
     root!=owner.root||body!=owner.body)return 0;
 }
 /* Decoding and C1AGM14_Build belong to the immutable load stage. Do
  * not rebuild a clip, impose named-clock limits or emit notifications. */
 if(root->magic!=C1AR14_MAGIC||body->magic!=C1AB14_MAGIC||!root->frames||root->frames>4095||
    !root->bones||root->bones>C1AB14_BONES||!root->fps||root->fps>120||(root->flags&~3u)||
    root->serializedFrames!=root->frames+(root->flags&1u)||root->intervals+1!=root->serializedFrames||
    root->frames!=body->frames||root->intervals!=body->intervals||root->serializedFrames!=body->serializedFrames||
    root->bones!=body->bones||root->flags!=body->flags||root->fps!=body->fps||
    !ActorGenericClipMode(n,root)||!C1AGM14_Valid(m)||root->noteCount>C1AR14_NOTES||
    m->authoredCount!=root->noteCount||m->loop!=(root->flags&1u)||
    memcmp(&r->frequency[n],&m->frequency,sizeof(float))||!!m->frequency!=!!root->intervals)return 0;
 for(i=0;i<root->noteCount;i++){
  const c1ar14Note_t*note=root->notes+i;
  if(note->frame>root->intervals||(i&&note->frame<root->notes[i-1].frame)||
     !memchr(note->name,0,sizeof(note->name))||strcmp(note->name,m->payload[i]))return 0;
 }
 out->root=(uintptr_t)root;out->body=(uintptr_t)body;out->metadata=(uintptr_t)m;
 out->flags=root->flags;out->frames=root->frames;out->bones=root->bones;
 out->fps=root->fps;out->notes=root->noteCount;out->borrowed=l->borrowed;
 memcpy(&out->frequencyBits,&m->frequency,sizeof(float));return 1;
}
static int ActorMapReadOperands(const GscActorAnimationRequest*q,const GscActorCatalogView*v,
 const c1XAnimTree_t*tree,uint64_t epoch,C1MapClipRead*before,int finish){
 unsigned i;
 for(i=0;i<6;i++){
  unsigned ordinal=q?q->animation[i].ordinal:0;
  C1MapClipRead item;
  if(!ordinal){if(v->command[i].index||v->command[i].parentOrdinal)return 0;continue;}
  if(q->runtime_identity!=v->instance||q->catalog_identity!=v->space||q->animation[i].runtime_identity!=v->instance||
     ordinal>=tree->count||!v->command[i].index||v->command[i].index>=v->nodes||
     v->command[i].parentOrdinal!=tree->defs[ordinal].parent||
     cod1GenericNames[ordinal].ordinal!=ordinal||q->animation[i].flags!=cod1GenericNames[ordinal].flags||
     strcmp(q->animation[i].name,cod1GenericNames[ordinal].name))return 0;
  if(tree->defs[ordinal].children)continue;
  memset(&item,0,sizeof(item));
  if(!ActorMapClipRead(ordinal,epoch,&item))return 0;
  if(finish){if(memcmp(&item,before+i,sizeof(item)))return 0;}
  else memcpy(before+i,&item,sizeof(item));
 }
 return 1;
}
'''+marker),
 (' GscActorCatalogView a,b;',' GscActorCatalogView a,b;\n C1MapClipRead before[6]={{0}};'),
 (''' for(unsigned i=0;i<6;i++){
  unsigned ordinal=q?q->animation[i].ordinal:0;
  if(!ordinal){if(a.command[i].index||a.command[i].parentOrdinal)return 0;continue;}
  if(ordinal>=tree->count||!a.command[i].index||a.command[i].index>=a.nodes||
     a.command[i].parentOrdinal!=tree->defs[ordinal].parent)return 0;
 }''',''' if(!ActorMapReadOperands(q,&a,tree,bank.epoch,before,0))return 0;'''),
 ('  !memcmp(a.command,b.command,sizeof(a.command));','''  !memcmp(a.command,b.command,sizeof(a.command))&&
  ActorMapReadOperands(q,&b,tree,bank.epoch,before,1);'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
