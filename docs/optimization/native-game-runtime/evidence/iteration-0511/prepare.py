from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0511')
prev=w.parent/'iteration-0510'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0510/BUILD_INPUTS.json').read_bytes())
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
 ('int gsc_program_select_r233_actor_drop(GscProgram*);',
 '''int gsc_program_select_map_actor_drop(GscProgram*);
int gsc_runtime_select_map_actor_drop(GscRuntime*,const GscActorDropHost*);
int gsc_program_select_r233_actor_drop(GscProgram*);'''))
edit(v+'gsc_fixture.c',
 ('int actor_drop_selected,native_animation_roots_selected','int actor_drop_selected,map_actor_drop_selected,native_animation_roots_selected'),
 ('static int entity_runtime_preflight(const GscProgram *g,const Func *selected,\n                                    const GscEntityAccessHost *access,\n                                    const GscEntityControlHost *controls,\n                                    char *error,size_t size) {', inc('diagnostic.inc')+'''static int entity_runtime_preflight(const GscProgram *g,const Func *selected,
                                    const GscEntityAccessHost *access,
                                    const GscEntityControlHost *controls,
                                    char *error,size_t size) {'''),
 ('"%s line %d: unsupported receiver method/thread %s",g->modules[i->owner_module],i->line,i->name);',
  '''"%s line %d: unsupported receiver method/thread %s",g->modules[i->owner_module],i->line,i->name);
            receiver_missing_names(g,n,code_end,error,size);'''))
edit(v+'gsc_vm_r233_actor_drop.inc',
 ('int gsc_program_select_r233_actor_drop(',inc('vm-drop.inc')+'int gsc_program_select_r233_actor_drop('),
 ('!r->program->actor_drop_selected||!r->turret_animations_enabled',
  '!r->program->actor_drop_selected||r->program->map_actor_drop_selected||!r->turret_animations_enabled'))
edit(v+'gsc_session.h',
 ('int gsc_session_select_r233_actor_drop(','''int gsc_session_select_map_actor_drop(GscSession*,const GscActorDropHost*,char*,size_t);
int gsc_session_map_drop_take(GscSession*,uint64_t,const GscActorDropRequest*,int(*)(void*),void*);
int gsc_session_select_r233_actor_drop('''))
edit(v+'gsc_session.c',
 ('GscActorDropHost actor_drop;int actor_drop_enabled;',
  'GscActorDropHost actor_drop;int actor_drop_enabled,map_actor_drop_enabled;void*map_actor_drop_call;'),
 ('GscActorDropHost host={s,session_actor_drop_invoke};if(!session_animation_resources_current(s)||!gsc_runtime_select_r233_actor_drop(s->runtime,&host)||!session_animation_resources_current(s))',
  '''GscActorDropHost host={s,s->map_actor_drop_enabled?session_map_drop_invoke:session_actor_drop_invoke};
        if(!session_animation_resources_current(s)||
           !(s->map_actor_drop_enabled?gsc_runtime_select_map_actor_drop(s->runtime,&host):
             gsc_runtime_select_r233_actor_drop(s->runtime,&host))||!session_animation_resources_current(s))'''))
edit(v+'gsc_session_modules.inc',
 ('s->actor_drop_enabled&&!gsc_program_select_r233_actor_drop(s->program)',
  '''s->actor_drop_enabled&&!(s->map_actor_drop_enabled?gsc_program_select_map_actor_drop(s->program):
       gsc_program_select_r233_actor_drop(s->program))'''))
edit(v+'gsc_session_r233_actor_drop.inc',
 ('int gsc_session_select_r233_actor_drop(',inc('session-drop.inc')+'int gsc_session_select_r233_actor_drop('))
edit(h+'g_cod1_gsc_test.c',
 ('#include "g_cod1_training_turret_host.inc"','#include "g_cod1_training_turret_host.inc"\n'+inc('game-drop.inc')),
 ('    if(gscTestTurret.dropSelected){if(!G_Cod1DroppedItemsStop(gscTestId))',
  '''    if(!GscMapDropStop()){G_Printf("[Campaign] map item cleanup refused\\n");gscTestStopRequested=1;return;}
    if(gscTestTurret.dropSelected){if(!G_Cod1DroppedItemsStop(gscTestId))'''),
 ('            if(mapActors&&!gsc_session_select_map_actor_look(',
  '''            if(mapActors&&!GscMapSelectActorDrop(gscTestSession,error,sizeof(error))){G_Printf("[Campaign] Actor drop selection refused: %s\\n",error);GscTestDrop();GscTestLeave();return;}
            if(mapActors&&!gsc_session_select_map_actor_look('''))
edit(h+'g_cod1_actor_drop_factory.inc',
 ('DropActorString(const char*input,char copy[64]', 'DropActorString(const char*input,int allowEmpty,char copy[64]'),
 ('if(n==64||!n||!DropBuffers(input,n+1', 'if(n==64||(!n&&!allowEmpty)||!DropBuffers(input,n+1'),
 ('DropActorString(name,cod1ActorDrop.name,','DropActorString(name,0,cod1ActorDrop.name,'),
 ('DropActorString(hand,cod1ActorDrop.hand,','DropActorString(hand,1,cod1ActorDrop.hand,'))
edit(h+'g_cod1_dropped_item.inc',
 ('if(!key||!current||!LiveItemMap())return 0;',
  'if(!key||!current||!LiveItemMap()||cod1Drops.key)return 0;'))
edit('src/game/bg_cod1_drop_queue.h',
 ('float delta[3],sum,d;', 'float delta[3],d;double sum;'),
 ('sum=(float)((double)delta[2]*delta[2]+(double)delta[1]*delta[1]+(double)delta[0]*delta[0]);',
  '''sum=(double)delta[2]*delta[2]+(double)delta[1]*delta[1]+(double)delta[0]*delta[0];'''),
 ('d=(float)sqrt((double)sum);','d=(float)sqrt(sum);'),
 ('evaluates z²+y²+x², rounds sqrt','keeps z²+y²+x² in PC53, rounds sqrt'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==11,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
