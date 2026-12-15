from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0517')
prev=w.parent/'iteration-0516'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0516/BUILD_INPUTS.json').read_bytes())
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
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
fp=v+'gsc_fixture.c'
session=v+'gsc_session.c'
vm=v+'gsc_vm_r232_turrets.inc'
sctrl=v+'gsc_session_r232_turrets.inc'
t=h+'g_cod1_turret_host.inc'
mount=h+'g_cod1_turret_mount_host.inc'
edit(v+'gsc_fixture.h',before_line('int gsc_program_select_r232_turrets(', 'int gsc_program_select_map_turret_commands(GscProgram *);\n'))
edit(v+'gsc_session.h',before_line('int gsc_session_select_r232_turrets(',inc('session-api.inc')))
edit('src/game/g_cod1_turret.h',before_line('const GscTurretHost *G_Cod1TurretControlHost(void);','int G_Cod1MapTurretCommand(void*,const GscTurretRequest*,GscTurretReply*,char*,size_t,int(*)(void*),void*);\n'))
edit(fp,
 ('int turrets_selected;int turret_animations_selected,', 'int turrets_selected,map_turret_commands;int turret_animations_selected,'),
 before_line('static int turret_method_descriptor(', inc('methods.inc')),
 ('for(n=0;n<sizeof(names)/sizeof(names[0]);++n)if(callable_name_equal(g,name,names[n]))return ENTITY_METHOD_TURRET_BASE+n+1;',
  'for(n=0;n<sizeof(names)/sizeof(names[0]);++n)if(callable_name_equal(g,name,names[n])){\\n        if(g->map_turret_commands&&!map_turret_command(n+1))return -1;\\n        return ENTITY_METHOD_TURRET_BASE+n+1;\\n    }'.replace('\\n','\n')),
 before_line('    if(descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD)return argc>=1',
             '    if(map_turret_command(turret_method_kind(descriptor)))return argc>=entity_method_arity(descriptor)&&argc<=MAX_PARAMS;\n'),
 ('(descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD||entity_normal_method(descriptor)||',
  '(map_turret_command(turret_method_kind(descriptor))||descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD||entity_normal_method(descriptor)||'),
 ('if(!e->module[0]&&turret_method_kind(entity_method_descriptor(g,e->name))&&',
  'if(!e->module[0]&&turret_method_kind(entity_method_descriptor(g,e->name))&&entity_method_arity(entity_method_descriptor(g,e->name))==1&&'))
edit(vm,
 before_line('int gsc_runtime_select_r232_turrets(',inc('program.inc')),
 ('GscTurretHost host;GscEntityRef entity,argument;int has_argument;',
 'GscTurretHost host;GscEntityRef entity,argument;int has_argument;\n    const GscProgram*program;const GscTurretRequest*request,*seal;\n    uint64_t timeRoot,token;int slot,depth,fn,pc;'),
 before_line('    return r&&!r->error[0]&&r->turrets_enabled',inc('scope.inc')),
 ('argc!=entity_method_arity(descriptor)||(argc&&!args)','!entity_method_argc_valid(descriptor,argc)||(argc&&!args)'),
 before_line('static int turret_current(',inc('retire.inc')),
 ('return r->error[0]?0:rfail(r,line,"turret entity/task retired before invocation");','return r->error[0]||map_command_retired(&lease)?0:rfail(r,line,"turret entity/task retired before invocation");'),
 ('return r->error[0]?0:rfail(r,line,"turret entity/task retired during callback");','return r->error[0]||map_command_retired(&lease)?0:rfail(r,line,"turret entity/task retired during callback");'),
 ('return rfail(r,line,"turret host returned an invalid typed reply or retired entity");','return map_command_retired(&lease)?0:rfail(r,line,"turret host returned an invalid typed reply or retired entity");'),
 before_line('    r->entity_method_busy=1;\n    if(!turret_current(&lease))',inc('capture.inc')))
edit(session,('GscTurretHost turrets;int turrets_enabled,native_turret_events_enabled;','GscTurretHost turrets;int turrets_enabled,native_turret_events_enabled,map_turret_commands;'),
 ('GscTurretHost host={s,session_turret_invoke};','GscTurretHost host={s,s->map_turret_commands?session_map_turret_invoke:session_turret_invoke};'))
edit(v+'gsc_session_modules.inc',
 ('if(s->turrets_enabled&&!gsc_program_select_r232_turrets(s->program))','if(s->turrets_enabled&&!(s->map_turret_commands?gsc_program_select_map_turret_commands(s->program):gsc_program_select_r232_turrets(s->program)))'))
edit(sctrl, ('||!s->turrets_enabled||\n       !s->event_payloads_enabled', '||!s->turrets_enabled||s->map_turret_commands||\n       !s->event_payloads_enabled'),
 before_line('static int session_turret_invoke(',inc('session.inc')))
edit(t,
 (block(t,'static int TurretControlInvoke(', '/* Host capabilities are separately'),inc('control.inc')),
 ('   if(!G_Cod1EntitySameAllocation(&next.target)||\n      !C1TT_Aim','   '+inc('frame.inc').rstrip()))
edit(mount,
 ('cod1TurretMountBusyEpoch=epoch;accepted=!r->actor.epoch||ActorRefEqual(&r->actor,&a);',
  'cod1TurretMountBusyEpoch=epoch;\n accepted=!r->actor.epoch||(next.mounted&&ActorRefEqual(&next.requestedGun,&g)&&ActorRefEqual(&r->actor,&a));'),
 ('accepted!=(!r->actor.epoch||ActorRefEqual(&r->actor,&a))','accepted!=(!r->actor.epoch||(before.mounted&&ActorRefEqual(&before.requestedGun,&g)&&ActorRefEqual(&r->actor,&a)))'))
edit(h+'g_cod1_gsc_test.c',before_line('            if(mapActors&&!GscMapSelectActorDrop(', '            if(mapActors&&!gsc_session_select_map_turret_commands(gscTestSession,&(GscTurretHost){gscTestSession,G_Cod1MapTurretCommand},error,sizeof(error))){G_Printf("[Campaign] Actor command selection refused: %s\\n",error);GscTestDrop();GscTestLeave();return;}\n'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==11,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
