from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0531')
prev=w.parent/'iteration-0530'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0530/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1938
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
edit(v+'animtime-profile.h',before_line('int gsc_session_select_r243_animtime(',inc('time_header.inc')))
edit(v+'animtime-descriptor.inc',('if(argc!=1||!args)','if(argc<1||argc>MAX_PARAMS||!args)'))
edit(v+'gsc_fixture.c',
 ('if(descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD)return argc>=1',
  'if(descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD||descriptor==R243_ANIMTIME_METHOD)return argc>=1'),
 ('!r->animtime_enabled||e->module[0]||e->argc!=1||','!r->animtime_enabled||e->module[0]||!entity_method_argc_valid(R243_ANIMTIME_METHOD,e->argc)||'),
 ('if(!eval(r,f,e->a,depth+1,&a,line)||!eval(r,f,e->args[0],depth+1,args,line))return 0;return r243_animtime_call(r,&a,args,1,line,out);',
  '''if(!eval(r,f,e->a,depth+1,&a,line))return 0;
        for(int k=0;k<e->argc;k++)if(!eval(r,f,e->args[k],depth+1,args+k,line))return 0;
        return r243_animtime_call(r,&a,args,e->argc,line,out);'''),
 ('entity_method_descriptor(g,e->name)==R243_ANIMTIME_METHOD&&e->argc==1)',
  'entity_method_descriptor(g,e->name)==R243_ANIMTIME_METHOD&&entity_method_argc_valid(R243_ANIMTIME_METHOD,e->argc))'),
 ('getAnimTime requires one typed animation",i->line','getAnimTime requires a typed animation first",i->line'),
 ('getAnimTime requires one typed animation",e->line','getAnimTime requires a typed animation first",e->line'))
edit(v+'animtime-vm.inc',
 ('int now,depth,fn,pc;', 'int now,depth,fn,pc,slot,mapped;'),
 ('char error[384];int checking,cancelled;', 'char error[384];int checking,cancelled,closed;uint32_t answer;'),
 ('found=task_member(r,t);',
  '''/* Task directories are stable during a synchronous call. Recheck
  * the exact slot and serial instead of walking the roster per fence. */
 found=i->slot>=0&&i->slot<r->task_count&&task_at(r,i->slot)==t&&r->map_actor_animations_enabled==i->mapped;'''),
 ('if(!c||(uintptr_t)opaque!=c->seal.call','if(!c||c->closed||(uintptr_t)opaque!=c->seal.call'),
 before_line('int R243AnimTimeExactCallCurrent(',inc('time_vm.inc')),
 ('!args||argc!=1||receiver->kind','!args||!entity_method_argc_valid(R243_ANIMTIME_METHOD,argc)||receiver->kind'),
 ('c.id.serial=c.id.t->serial;', '''c.id.mapped=r->map_actor_animations_enabled;
 for(c.id.slot=0;c.id.slot<r->task_count;c.id.slot++)if(task_at(r,c.id.slot)==c.id.t)break;
 if(c.id.slot==r->task_count)return rfail(r,line,"getAnimTime lost Task membership");
 c.id.serial=c.id.t->serial;'''),
 (' if(!r243_animtime_current((void*)(uintptr_t)c.id.call))goto done;\n if(accepted!=1)',
  ''' if(c.seal.mapped){
  if(!r243_animtime_scope(&c)||(accepted==1&&(!c.closed||c.answer!=c.reply.bits)))goto done;
 }else if(!r243_animtime_current((void*)(uintptr_t)c.id.call))goto done;
 if(accepted!=1)'''),
 ('if(c.reply.bits>0x3f800000u)','if(!Cod1ValidPhase(c.reply.bits))'))
edit(v+'animtime-session.inc',
 ('uint64_t id;', 'uint64_t id;int mapped;'),
 ('char error[384];} R243AnimTimeSessionFrame;', 'char error[384];int phase;uint64_t serial;uintptr_t read;uint32_t answer;} R243AnimTimeSessionFrame;'),
 ('s&&s->animtime_query_enabled&&s->busy', 's&&s->animtime_query_enabled&&s->map_actor_animations_enabled==i->mapped&&s->busy'),
 before_line('int R243AnimTimeSessionBuffersCurrent(',inc('time_session.inc')),
 ('f.id.source=input;', 'f.id.source=input;f.id.mapped=s->map_actor_animations_enabled;'),
 (' if(!r243_animtime_session_current(&f))goto done;',
  ''' if(f.seal.mapped){
  if(!r243_animtime_session_scope(&f)||!session_animation_resources_current(s)||
     !r243_animtime_session_scope(&f))goto done;
 }else if(!r243_animtime_session_current(&f))goto done;'''),
 (' if(!r243_animtime_session_current(&f)||accepted!=1||f.reply.bits>0x3f800000u)goto done;ok=1;',
  ''' if(f.seal.mapped){
  if(f.phase!=3||f.answer!=f.reply.bits||!r243_animtime_session_scope(&f))goto done;
 }else if(!r243_animtime_session_current(&f))goto done;
 if(accepted!=1||!Cod1ValidPhase(f.reply.bits))goto done;ok=1;'''),
 ('puts("R243 ANIMTIME_SESSION_BOUND selectedTypedActorPredicate1 nativePathOwnerNotInferred1 liveCourseProfile1");',
  '''if(s->map_actor_animations_enabled)puts("R243 ANIMTIME_SESSION_BOUND mapActorRead1 clockGrant0");
 else puts("R243 ANIMTIME_SESSION_BOUND selectedTypedActorPredicate1 nativePathOwnerNotInferred1 liveCourseProfile1");'''))
host=h+'g_cod1_gsc_test.c'
edit(host,
 before_line('extern GscActorCatalogView MapSessionValidationView(',inc('time_bridge.inc')),
 (block(host,' if(!b||!r||!b->program||!b->id||b->epoch!=map.receipt||!gscTestSession||',' v=MapSessionValidationView('),
  ' if(!r||!GscMapReceiverScope(b,map))return none;\n'),
 before_line('            if(mapActors&&!gsc_session_select_r243_critical(',
  '            if(mapActors&&!gsc_session_select_r243_animtime(gscTestSession,Cod1GameMapTimeHost(),error,sizeof(error))){G_Printf("[Campaign] Actor phase selection refused: %s\\n",error);GscTestDrop();GscTestLeave();return;}\n'))
edit(h+'g_cod1_r243_animtime.inc',before_line('const R243AnimTimeHost*R243GameAnimTimeHost(',inc('time_game.inc')))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
