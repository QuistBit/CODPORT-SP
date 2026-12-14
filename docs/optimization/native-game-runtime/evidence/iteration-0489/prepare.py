from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0489')
prev=w.parent/'iteration-0488'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0488/BUILD_INPUTS.json').read_bytes())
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
source=Path(__file__).parent
marker='static int ActorProneRun('
edit(v+'gsc_session_map_actor_animations.inc',
 ('exact startup SetAnim at most once','exact startup SetAnim, SetProneAnimNodes or UpdateProne at most once'),
 ('q!=&l->q||q->method!=GSC_ACTOR_ANIMATION_SET||current!=session_map_validation_current||',
  'q!=&l->q||(q->method!=GSC_ACTOR_ANIMATION_SET&&q->method!=GSC_ACTOR_ANIMATION_UPDATE_PRONE&&\n    q->method!=GSC_ACTOR_ANIMATION_PRONE_NODES)||\n    current!=session_map_validation_current||'))
edit(h+'g_cod1_actor_active_prone.inc',
 (marker,read(source/'prone_set.inc')+marker),
 ('if(v.q.method!=GSC_ACTOR_ANIMATION_PRONE_NODES&&(frame||v.q.method==GSC_ACTOR_ANIMATION_ENTER_PRONE||v.state.start)){',
 '''if(mapCommand&&v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE){
  /* The inactive method does not consume stored node bindings. Evaluate
   * the signed deadline once, before reading any correction coefficients. */
  v.update=C1APR14_Active(&v.state,now);
 }
 if(v.q.method!=GSC_ACTOR_ANIMATION_PRONE_NODES&&
    (mapCommand&&v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE?v.update:(frame||v.q.method==GSC_ACTOR_ANIMATION_ENTER_PRONE||v.state.start))){'''),
 ('static __declspec(noinline) int ActorProneMath(C1ProneMutation*m,int frame,int*query){',
  'static __declspec(noinline) int ActorProneMath(C1ProneMutation*m,int frame,int*query,int checked){'),
 ('{m->update=C1APR14_Active(&m->state,m->q.now_ms);','{if(!checked)m->update=C1APR14_Active(&m->state,m->q.now_ms);'),
 ('ActorProneMath(&v,frame,&query)','ActorProneMath(&v,frame,&query,mapCommand!=NULL)'),
 ('  if(!ActorGenericTransactionCore(','''  if(mapCommand){
   if(!ActorMapInitialProne(mapCommand,m,&v))goto done;
  }else if(!ActorGenericTransactionCore('''),
 (' }else if(!ActorProneFence(m))goto done;', ''' }else if(mapCommand&&(v.q.method==GSC_ACTOR_ANIMATION_PRONE_NODES||v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE)){
  /* The immediately preceding fence also covers numeric-only commits. */
  C1MapSetReview check={0};
  if(!ActorMapInitialOwner(mapCommand,&check,0)||
     !MapSessionInitialSet(input,current,ctx,1))goto done;
 }else if(!ActorProneFence(m))goto done;'''),
 ('/* GenericCore closes','/* The tree owner closes'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
