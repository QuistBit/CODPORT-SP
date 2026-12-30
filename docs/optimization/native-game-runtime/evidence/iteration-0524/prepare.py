from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0524')
prev=w.parent/'iteration-0523'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0523/BUILD_INPUTS.json').read_bytes())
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
edit(v+'gsc_fixture.h',
 before_line('int gsc_program_select_map_turret_commands(GscProgram *);','int gsc_program_select_map_turret_events(GscProgram *);\n'))
edit(v+'gsc_fixture.c',
 ('int turrets_selected,map_turret_commands;','int turrets_selected,map_turret_commands,map_turret_events;'),
 ('if(g->map_turret_commands&&!map_turret_command(n+1))return -1;',
  'if(g->map_turret_commands&&!map_turret_command(n+1)&&!(n+1==GSC_TURRET_SHOOT&&g->map_turret_events))return -1;'),
 ('if(map_turret_command(turret_method_kind(descriptor)))return argc>=','if(map_turret_command(turret_method_kind(descriptor))||turret_method_kind(descriptor)==GSC_TURRET_SHOOT)return argc>='),
 (':(map_turret_command(turret_method_kind(descriptor))||descriptor==COD1_ALLOWED_STANCES_METHOD',
  ':(map_turret_command(turret_method_kind(descriptor))||(r->program->map_turret_events&&turret_method_kind(descriptor)==GSC_TURRET_SHOOT)||descriptor==COD1_ALLOWED_STANCES_METHOD'),
 before_line('    if(r->program->turrets_selected&&!r->turrets_enabled)',
             '    if(r->program->map_turret_events&&!r->native_turret_events_enabled)return rfail(r,0,"selected map events require an operation host");\n'))
edit(v+'gsc_vm_r232_turrets.inc',
 before_line('int gsc_runtime_select_r232_turrets(','''int gsc_program_select_map_turret_events(GscProgram*g){
    if(!g||!g->map_turret_commands||g->invalid||g->linked||g->module_count||
       !g->function_program_token||g->map_turret_events)return 0;
    g->map_turret_events=1;return 1;
}
'''))
edit(v+'gsc_vm_native_turret_events.inc',
 (' int now,line,active,checking,emitting,hit,damage,death,own_cancelled;', ''' int now,line,active,checking,emitting,hit,damage,death,own_cancelled;
 uint64_t map_program;int slot,depth,fn,pc;'''),
 before_line('static int native_turret_shape(',inc('frame.inc')),
 ('l->task&&l->task->serial==l->serial&&','l->task&&l->task->serial==l->serial&&native_turret_invocation(l)&&'),
 ('!r->turrets_enabled||!r->event_payloads_enabled||','!r->turrets_enabled||!r->program||(r->program->map_turret_commands&&!r->program->map_turret_events)||!r->event_payloads_enabled||'),
 ('receiver->kind!=V_ENTITY||argc||!r->executing_task',
  'receiver->kind!=V_ENTITY||argc<0||argc>MAX_PARAMS||(argc&&!r->program->map_turret_events)||!r->executing_task'),
 before_line(' l.map=l.task->map_certificate;',inc('scope.inc')))
edit(v+'gsc_session_modules.inc',
 before_line('    if(s->actor_animations_enabled&&!(s->map_actor_animations_enabled?', '''    if(s->map_turret_commands&&s->native_turret_events_enabled&&!gsc_program_select_map_turret_events(s->program)){
        session_message(error,cap,"map turret event program selection failed");return 0;
    }
'''))
edit(v+'gsc_session_r232_turrets.inc',
 ('GscNativeTurretEvents native;int kind;','GscNativeTurretEvents native;int kind,map,issued;'),
 before_line('static int session_turret_scope(', 'static int session_map_event_owner(const SessionR232TurretLease*,const void*,size_t);\n'),
 ('return !l->cancelled&&s&&s->busy', '''return !l->cancelled&&s&&l->map==s->map_turret_commands&&
        (!l->map||session_map_event_owner(l,NULL,0))&&s->busy'''),
 ('!s->turrets_enabled||s->map_turret_commands||','''!s->turrets_enabled||
       (s->map_turret_commands&&(!s->root_map_enabled||!s->map_actor_program_enabled||s->turrets.user!=s))||'''),
 ('''if(l->session!=s||l->id!=id||current!=session_native_turret_current_raw||
       !session_native_turret_find(context,l->native.token)||''',
  '''if(l->session!=s||l->id!=id||
       (l->map?(l->issued||current!=l->current||context!=l->context||!session_map_event_owner(l,out,sizeof(*out))):
        (current!=session_native_turret_current_raw||context!=l->native.context))||
       !session_native_turret_find(l->native.context,l->native.token)||'''),
 ('result.context=context;result.token=l->native.token;','result.context=l->native.context;result.token=l->native.token;'),
 ('result.emit=session_native_turret_emit;result.end=session_native_turret_end;*out=result;return 1;',
  'result.emit=session_native_turret_emit;result.end=session_native_turret_end;*out=result;l->issued=1;return 1;'),
 ('s->map_turret_commands&&s->turrets_enabled&&!s->native_turret_events_enabled&&',
  's->map_turret_commands&&s->turrets_enabled&&\n        (l->logical.kind!=GSC_TURRET_SHOOT||s->native_turret_events_enabled)&&'),
 before_line('static int session_map_turret_invoke(',inc('session.inc')),
 ('        ok=l.h.invoke(s,&l.physical,&l.reply,l.error,sizeof(l.error),session_command_current,key)==1;',
  '''        if(l.logical.kind==GSC_TURRET_SHOOT)ok=session_map_event_dispatch(&l,key);
        else ok=l.h.invoke(s,&l.physical,&l.reply,l.error,sizeof(l.error),session_command_current,key)==1;'''))
edit(h+'g_cod1_native_turret_events.inc',
 before_line(' const GscCombatEventTicket*ticket;', ' int frame,previous;int(*placed)(const GscEntityRef*,int,int);\n'),
 before_line('  !memcmp(&l->services,&l->expected,sizeof(l->services))&&l->request&&',
 '''  (!l->placed||l->placed(&l->original.entity,l->frame,l->previous)==1)&&
'''))
edit(h+'g_cod1_gsc_test.c',
 before_line('#include "g_cod1_native_turret_events.inc"','#include "../g_cod1_turret_factory.h"\n'),
 before_line('static int GscTestSelectScriptDamage(GscSession*);',inc('game.inc')),
 ('gsc_session_select_map_turret_commands(gscTestSession,&(GscTurretHost){gscTestSession,G_Cod1MapTurretCommand},error,sizeof(error))',
  'GscMapSelectTurretCommands(gscTestSession,error,sizeof(error))'))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==8,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
