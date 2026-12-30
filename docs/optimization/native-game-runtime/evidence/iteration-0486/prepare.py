from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0486')
prev=w.parent/'iteration-0485'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0485/BUILD_INPUTS.json').read_bytes())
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
edit(v+'gsc_session_map_actor_animations.inc',
 ('(finish!=0&&finish!=1)||l->taken!=finish','(finish!=0&&finish!=1&&!(finish==2&&l->borrowed))||l->taken!=finish'),
 (' ++l->taken;\n return v;', ''' /* A command may recheck its completed pair while still inside the
  * exact host invocation. A validation-only lease never has a request. */
 if(finish!=2)++l->taken;
 return v;'''))
edit(h+'g_cod1_actor_generic_host.inc',
 ('static int ActorMapReceiverValidate(const GscEntityRef*,uint64_t,int,int(*)(void*),void*,const GscActorAnimationRequest*);','''typedef struct C1ActorMapCommand C1ActorMapCommand;
static int ActorMapReceiverValidate(const GscEntityRef*,uint64_t,int,int(*)(void*),void*,const GscActorAnimationRequest*,C1ActorMapCommand*);'''),
 ('ActorMapReceiverValidate(input,runtime,now,current,ctx,NULL);','ActorMapReceiverValidate(input,runtime,now,current,ctx,NULL,NULL);'))
marker='/* Read-only receiver validation. No tree acquisition, advancing or publication.'
edit(h+'g_cod1_actor_placed_init.inc',
 (marker,'''/* Invocation-local. A completed receiver validation alone never supplies
 * this value. The Session and VM must still own the original request. */
struct C1ActorMapCommand {
 const GscActorAnimationRequest*q;
 int(*current)(void*);void*ctx;
 cod1ActorBankOwner_t bank;cod1ActorLease_t lease;GscActorCatalogView view;
 C1MapClipRead clips[6];
 uint64_t generation,revision,pose,peer,look,loco,face,scripted;
 uintptr_t slots;
 int now;
};
static int ActorMapSameView(const GscActorCatalogView*a,const GscActorCatalogView*b){
 return a->program==b->program&&a->source==b->source&&a->instance==b->instance&&a->space==b->space&&
  a->definition==b->definition&&a->declared==b->declared&&a->nodes==b->nodes&&
  a->rows_available==b->rows_available&&!memcmp(a->command,b->command,sizeof(a->command));
}
static int ActorMapCommandCurrent(C1ActorMapCommand*m,const GscActorAnimationRequest*q,
 const cod1ActorLease_t*l,int(*current)(void*),void*ctx){
 const c1XAnimTree_t*tree;
 GscActorCatalogView view;
 if(!m||!q||m->q!=q||m->current!=current||m->ctx!=ctx||!l||memcmp(&m->lease,l,sizeof(*l))||
    !cod1EntityReady||level.spawning||m->now!=level.time||cod1GenericOperation.cancelled||
    m->peer!=cod1GenericMapPeer||m->generation!=cod1MapTrees.generation||
    m->look!=cod1GenericLookRevision||m->loco!=cod1LocoResources.revision||
    m->face!=cod1FaceResources.revision||m->scripted!=cod1ScriptedResources.revision||
    !G_Cod1ActorPlacedMapDataCurrent(&m->bank,m->view.declared)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,m->bank.epoch,m->bank.program))return 0;
 tree=ActorMapTreeForLease(l);
 if(!tree||(uintptr_t)tree->slots!=m->slots||tree->revision!=m->revision||
    tree->serverPoseRevision!=m->pose)return 0;
 view=G_Cod1MapReceiverView(&m->bank,&q->entity,m->view.instance,m->now,current,ctx,2,l->serial);
 return ActorMapSameView(&m->view,&view)&&ActorMapReadOperands(q,&view,tree,m->bank.epoch,m->clips,1);
}
'''+marker),
 (' int(*current)(void*),void*ctx,const GscActorAnimationRequest*q){\n const cod1ActorBankOwner_t bank=', ' int(*current)(void*),void*ctx,const GscActorAnimationRequest*q,C1ActorMapCommand*out){\n const cod1ActorBankOwner_t bank='),
 (' C1MapClipRead before[6]={{0}};', ''' C1MapClipRead*before=out?out->clips:NULL;'''),
 (' if(!cod1EntityReady||level.spawning||owner.epoch!=bank.epoch||cod1GenericOperation.cancelled||',''' if(!!q!=!!out||(q&&input!=&q->entity))return 0;
 if(out)memset(out,0,sizeof(*out));
 if(!cod1EntityReady||level.spawning||owner.epoch!=bank.epoch||cod1GenericOperation.cancelled||'''),
 (''' return a.program==b.program&&a.source==b.source&&a.instance==b.instance&&a.space==b.space&&
  a.definition==b.definition&&a.declared==b.declared&&a.nodes==b.nodes&&
  !memcmp(a.command,b.command,sizeof(a.command))&&
  ActorMapReadOperands(q,&b,tree,bank.epoch,before,1);''',''' if(!ActorMapSameView(&a,&b)||!ActorMapReadOperands(q,&b,tree,bank.epoch,before,1))return 0;
 if(out){
  out->q=q;out->current=current;out->ctx=ctx;out->bank=bank;out->lease=lease;out->view=b;
  out->generation=generation;out->revision=revision;out->pose=pose;out->slots=(uintptr_t)slots;
  out->peer=peer;out->look=look;out->loco=loco;out->face=face;out->scripted=scripted;out->now=now;
 }
 return 1;'''))
sig='static int ActorLookBegin(C1ALCall*c,const GscEntityRef*entity,int now,const void*source,size_t bytes,const void*copy,int(*current)(void*),void*ctx){'
edit(h+'g_cod1_actor_look_host.inc',
 ('const C1ActorPoseRead*poseRead;} C1ALCall;', 'const C1ActorPoseRead*poseRead;C1ActorMapCommand*mapCommand;} C1ALCall;'),
 ('ActorMapAvailable()&&TurretAnimationMapCurrent(cod1TurretAnimationReceipt)&&','''ActorMapAvailable()&&
  (c->mapCommand?(!c->poseRead&&c->bytes==sizeof(GscActorAnimationRequest)&&
   ActorMapCommandCurrent(c->mapCommand,c->source,&c->lease,c->current,c->ctx)):
   TurretAnimationMapCurrent(cod1TurretAnimationReceipt))&&'''),
 (sig,sig.replace('ActorLookBegin(','ActorLookBeginSelected(').replace('void*ctx){','void*ctx,C1ActorMapCommand*mapCommand){')),
 ('memset(c,0,sizeof(*c));c->entity=*entity;c->source=source;', 'memset(c,0,sizeof(*c));c->mapCommand=mapCommand;c->entity=*entity;c->source=source;'),
 ('static int ActorLookValidate(void*user,', sig+'''
 return ActorLookBeginSelected(c,entity,now,source,bytes,copy,current,ctx,NULL);
}
static int ActorLookValidate(void*user,'''))
sig='static int ActorProneInvoke(const GscActorAnimationRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx){'
edit(h+'g_cod1_actor_active_prone.inc',
 ('const GscEntityRef*frameRef,int now,char*error,size_t cap,int(*current)(void*),void*ctx){', 'const GscEntityRef*frameRef,int now,char*error,size_t cap,int(*current)(void*),void*ctx,C1ActorMapCommand*mapCommand){'),
 ('!ActorLookBegin(&call,&ref,now,borrowed,bytes,frame?(const void*)&ref:(const void*)&v.q,current,ctx))return 0;', '''!ActorLookBeginSelected(&call,&ref,now,borrowed,bytes,frame?(const void*)&ref:(const void*)&v.q,current,ctx,mapCommand))return 0;
 /* Check the same graph prerequisite before allocating a full world copy. */
 if(!cod1GenericActors[lease.actorIndex].used)goto done;'''),
 (sig,sig.replace('ActorProneInvoke(','ActorProneInvokeSelected(').replace('void*ctx){','void*ctx,C1ActorMapCommand*mapCommand){')),
 (' ok=ActorProneRun(input,NULL,q.now_ms,error,cap,owned?ActorControllerGenericSourceCurrent:current,owned?ActorControllerGenericSourceContext():ctx);',' ok=ActorProneRun(input,NULL,q.now_ms,error,cap,owned?ActorControllerGenericSourceCurrent:current,owned?ActorControllerGenericSourceContext():ctx,mapCommand);'),
 ('static int ActorProneFrame(',sig+'''
 return ActorProneInvokeSelected(input,error,cap,current,ctx,NULL);
}
static int ActorProneFrame('''),
 ('ActorProneRun(NULL,input,now,NULL,0,current,ctx);','ActorProneRun(NULL,input,now,NULL,0,current,ctx,NULL);'))
edit(h+'g_cod1_actor_immediate_host.inc',
 (' GscActorAnimationRequest q;int owned,ok,kind=4;',' GscActorAnimationRequest q;int owned,ok,kind=4;C1ActorMapCommand scope,*mapCommand=NULL;'),
 ('!ActorMapReceiverValidate(&input->entity,input->runtime_identity,input->now_ms,current,ctx,input))return 0;', '''!ActorMapReceiverValidate(&input->entity,input->runtime_identity,input->now_ms,current,ctx,input,&scope))return 0;
  mapCommand=&scope;'''),
 ('return ActorProneInvoke(input,error,cap,current,ctx);\n if(q.method==GSC_ACTOR_ANIMATION_ORIENT_MODE||', 'return ActorProneInvokeSelected(input,error,cap,current,ctx,mapCommand);\n if(q.method==GSC_ACTOR_ANIMATION_ORIENT_MODE||'))
marker='static int ActorXAnimStageCommand(C1ActorXAnimCommand *edit, const c1XAnimCommand_t *cmd,'
edit(h+'g_cod1_actor_xanim.inc',
 (marker,'''/* This only prepares the private journal. The caller owns resource
 * admission, owner selection, discard and the separate commit fence. */
static int ActorXAnimStageJournal(c1XAnimTxn_t*tx,c1XAnimTree_t*tree,
 const c1XAnimCommand_t*cmd,const c1anm14Metadata_t*const*metadata){
    return C1XAnimStart(tx,tree)&&C1XAnimCommandStage(tx,cmd,metadata);
}
'''+marker),
 ('''    if (!edit->owner || !C1XAnimStart(&edit->tx,&edit->owner->tree)) return 0;
    edit->identity=edit->owner->identity;
    edit->revision=edit->source->revision;
    if (!C1XAnimCommandStage(&edit->tx,cmd,metadata)) return 0;''','''    if (!edit->owner) return 0;
    edit->identity=edit->owner->identity;
    edit->revision=edit->source->revision;
    if (!ActorXAnimStageJournal(&edit->tx,&edit->owner->tree,cmd,metadata)) return 0;'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
