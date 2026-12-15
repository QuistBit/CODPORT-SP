from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0512')
prev=w.parent/'iteration-0511'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0511/BUILD_INPUTS.json').read_bytes())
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
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
edit(v+'gsc_fixture.h',
 ('GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART,GSC_ACTOR_ANIMATION_AIM_NODES};',
  'GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART,GSC_ACTOR_ANIMATION_AIM_NODES,GSC_ACTOR_ANIMATION_KNOB_RESTART};'))
edit(v+'gsc_fixture.c',
 ('static int actor_animation_kind(int d){if(d==',
  '''static int actor_animation_kind(int d){
 if(d==ENTITY_METHOD_ACTOR_ANIMATION_BASE+GSC_ACTOR_ANIMATION_KNOB_RESTART)return GSC_ACTOR_ANIMATION_KNOB_RESTART;
 if(d=='''),
 ('static int actor_animation_descriptor(const GscProgram *g,const char *name){',
  '''static int actor_animation_descriptor(const GscProgram *g,const char *name){
 if(g->map_actor_animations_selected&&g->actor_animations_selected&&!g->turret_animations_selected&&
    callable_name_equal(g,name,"setanimknobrestart"))
    return ENTITY_METHOD_ACTOR_ANIMATION_BASE+GSC_ACTOR_ANIMATION_KNOB_RESTART;'''),
 ('return k==GSC_ACTOR_ANIMATION_AIM_NODES?6:', 'return k==GSC_ACTOR_ANIMATION_KNOB_RESTART?-1:k==GSC_ACTOR_ANIMATION_AIM_NODES?6:'),
 ('k==GSC_ACTOR_ANIMATION_KNOB)?argc>=1&&argc<=4:',
  'k==GSC_ACTOR_ANIMATION_KNOB||k==GSC_ACTOR_ANIMATION_KNOB_RESTART)?argc>=1&&argc<=4:'),
 ('k==GSC_ACTOR_ANIMATION_KNOB)?a==0:', 'k==GSC_ACTOR_ANIMATION_KNOB||k==GSC_ACTOR_ANIMATION_KNOB_RESTART)?a==0:'))
edit(v+'gsc_vm_r232_actor_animations.inc',
 ('static int actor_animation_invoke(GscRuntime *r,',inc('knob.inc')+'static int actor_animation_invoke(GscRuntime *r,'),
 ('Value orientAngle;const char *end;R243SourceAnimationDispatch dispatch;',
  '''union {Value angle;R232MapKnobOperands knob;} saved;const char *end;R243SourceAnimationDispatch dispatch;
    int mapKnob=r->map_actor_animations_enabled&&!r->r243_source_step_active&&
        (kind==GSC_ACTOR_ANIMATION_KNOB_RESTART||kind==GSC_ACTOR_ANIMATION_KNOB);'''),
 ('    if(kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART||kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL){',
  '''    if(kind==GSC_ACTOR_ANIMATION_KNOB_RESTART&&!mapKnob)
        return rfail(r,line,"map knob receiver has no command owner");
    if(mapKnob)map_knob_save(&saved.knob,args,argc);
    else if(kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART||kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL){'''),
 ('memset(&orientAngle,0,sizeof(orientAngle));','memset(&saved.angle,0,sizeof(saved.angle));'),
 ('orientAngle=args[1];','saved.angle=args[1];'),
 ('if(!actor_animation_float(r,&orientAngle,line,1,q.scalar_bits)||','if(!actor_animation_float(r,&saved.angle,line,1,q.scalar_bits)||'),
 ('    if(ok!=1||memcmp(&borrowed,&q.entity,sizeof(borrowed)))goto refused;',
  '''    if(ok!=1||memcmp(&borrowed,&q.entity,sizeof(borrowed)))goto refused;
    if(mapKnob){
        if(!map_knob_get(r,&saved.knob,argc,line,&q)){r->entity_method_busy=0;return 0;}
        original=q;
    }'''))
edit(v+'gsc_session_map_actor_animations.inc',
 ('exact startup SetAnim, SetProneAnimNodes or UpdateProne','exact startup SetAnim, map knob, SetProneAnimNodes or UpdateProne'),
 ('q!=&l->q||(q->method!=GSC_ACTOR_ANIMATION_SET&&q->method!=GSC_ACTOR_ANIMATION_UPDATE_PRONE&&',
  '''q!=&l->q||(q->method!=GSC_ACTOR_ANIMATION_SET&&q->method!=GSC_ACTOR_ANIMATION_KNOB&&
    q->method!=GSC_ACTOR_ANIMATION_KNOB_RESTART&&q->method!=GSC_ACTOR_ANIMATION_UPDATE_PRONE&&'''))
edit(h+'g_cod1_actor_immediate_host.inc',
 ('if(input->method==GSC_ACTOR_ANIMATION_SET)return ActorMapInitialSet(mapCommand);',
  '''if(input->method==GSC_ACTOR_ANIMATION_SET||input->method==GSC_ACTOR_ANIMATION_KNOB_RESTART||
     input->method==GSC_ACTOR_ANIMATION_KNOB)return ActorMapInitialSet(mapCommand);'''))
edit(h+'g_cod1_actor_placed_init.inc',
 ('!(q=m->q)||q->method!=GSC_ACTOR_ANIMATION_SET||',
  '''!(q=m->q)||
    (q->method!=GSC_ACTOR_ANIMATION_SET&&q->method!=GSC_ACTOR_ANIMATION_KNOB&&
     q->method!=GSC_ACTOR_ANIMATION_KNOB_RESTART)||'''),
 ('cmd.kind=C1XANIM_SET;cmd.target=q->animation[0].ordinal;',
  '''cmd.kind=q->method==GSC_ACTOR_ANIMATION_SET?C1XANIM_SET:C1XANIM_KNOB;
 cmd.restart=q->method==GSC_ACTOR_ANIMATION_KNOB_RESTART;
 cmd.target=q->animation[0].ordinal;'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
