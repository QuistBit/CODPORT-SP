from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0515')
prev=w.parent/'iteration-0514'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0514/BUILD_INPUTS.json').read_bytes())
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
edit(v+'gsc_fixture.h',before_line('int gsc_program_select_player_normal_health(GscProgram *);','int gsc_program_select_map_player_methods(GscProgram *);\n'))
edit(v+'gsc_session.h',before_line('int gsc_session_select_player_normal_health(GscSession *,char *,size_t);','int gsc_session_select_map_player_methods(GscSession *,char *,size_t);\n'))
edit(v+'gsc_fixture.c',
 ('player_natives_selected,player_normal_health_selected,','player_natives_selected,map_player_methods_selected,player_normal_health_selected,'),
 ('entity_method_argc_valid(descriptor,i->argc)&&\n              i->receiver_native_target==descriptor',
  '(player_method_kind(descriptor)?player_method_arguments(g,descriptor,i->argc):entity_method_argc_valid(descriptor,i->argc))&&\n              i->receiver_native_target==descriptor'),
 ('((entity_normal_method(descriptor)||descriptor==502 || descriptor==COD1_LAUNCH',
  '(player_method_kind(descriptor)?!player_method_arguments(r->program,descriptor,i->argc):(entity_normal_method(descriptor)||descriptor==502 || descriptor==COD1_LAUNCH'),
 ('GscPlayerNativeHost player_natives;int player_natives_enabled;','GscPlayerNativeHost player_natives;int player_natives_enabled;const GscPlayerNativeRequest*player_borrowed;'),
 ('''player_method_descriptor(g,e->name)==e->receiver_native_target&&
              entity_method_argc_valid(e->receiver_native_target,e->argc)''','''player_method_descriptor(g,e->name)==e->receiver_native_target&&
              player_method_arguments(g,e->receiver_native_target,e->argc)'''))
edit(v+'gsc_player_descriptor.inc',
 ('if(g->training_opening_selected && g->shellshock_mode){','if((g->training_opening_selected||g->map_player_methods_selected)&&g->shellshock_mode){'),
 before_line('static int player_method_result(',inc('args.inc')))
edit(v+'gsc_receiver_bind.inc',('r.issues=entity_method_argc_valid(r.native_index,argc)?','r.issues=(player_method_kind(r.native_index)?player_method_arguments(g,r.native_index,argc):entity_method_argc_valid(r.native_index,argc))?'))
vm=v+'gsc_vm_player_natives.inc'
edit(vm,before_line('static int player_native_invoke(',inc('vm.inc')),
 ('argc!=player_method_arity(descriptor)','!player_method_arguments(r->program,descriptor,argc)'),
 ('''if(args[0].kind!=V_NUMBER||!isfinite(args[0].number)||args[0].number<=0.0f)
                return rfail(r,line,"setnormalhealth requires a finite positive number");
            request.number=args[0].number;''','''if(!scalar_float(r,args,line,&request.number))return 0;
            if(request.number<=0.0f)return rfail(r,line,"setnormalhealth requires a finite positive number");'''),
 before_line('    ok=r->player_natives.invoke(','''    if(r->program->map_player_methods_selected)r->player_borrowed=&request;
'''),
 ('error,sizeof(error),player_native_current,r);','error,sizeof(error),player_native_current,r);\n    r->player_borrowed=NULL;'))
edit(v+'gsc_session_modules.inc',before_line('    if(s->player_stance_permissions_enabled&&', '''    if(s->map_player_methods_enabled&&!gsc_program_select_map_player_methods(s->program)){
        session_message(error,cap,"map player methods selection failed");return 0;
    }
'''))
edit(v+'gsc_session.c',
 ('int execution_extensions,player_normal_health_enabled,','int execution_extensions,map_player_methods_enabled,player_normal_health_enabled,'),
 before_line('static int session_player_native(void *user,const GscPlayerNativeRequest *request,',inc('session.inc')),
 ('return session_reject(error,cap,"player native outside selected session");',
  '''return session_reject(error,cap,"player native outside selected session");
 if(s->map_player_methods_enabled&&(request->kind==GSC_PLAYER_SET_NORMAL_HEALTH||request->kind==GSC_PLAYER_GET_NORMAL_HEALTH||
    request->kind==GSC_PLAYER_SHELLSHOCK||request->kind==GSC_PLAYER_STOP_SHELLSHOCK))
    return session_map_player_invoke(s,request,out,error,cap,current,context);'''))
edit(h+'g_cod1_gsc_test.c',before_line('         if(!gsc_session_select_map_moveto(','''         if(!gsc_session_select_map_player_methods(gscTestSession,error,sizeof(error))){G_Printf("[Campaign] map player methods refused: %s\\n",error);GscTestDrop();GscTestLeave();return;}
'''))
f=v+'cod1_normal_health14.h'
edit(f,(block(f,'/* Retail GAME 20032D90','static int Cod1NormalHealth14Get('),inc('round.inc')),
 ('if(!out||maximum<=0)return 0;','if(!out||!maximum)return 0;'))
f=h+'g_cod1_player_normal_health.inc'
t=read(base/f)
edit(f,(t[:t.index('#include')],'''/* GAME 32CE0/32D90. Client and non-client use different maxima.
 * Health lives on the entity until ClientEndFrame publishes it. */
'''),
 (t[t.index('static int PlayerNormalHealthInvoke('):],inc('health.inc')))
f=h+'g_cod1_player_natives.inc'
edit(f,before_line('static int PlayerNativeInvoke(',inc('gate.inc')),
 (block(f,'    if(input->kind==GSC_PLAYER_SHELLSHOCK','    if(input->kind==GSC_PLAYER_GIVE_MAX_AMMO'),'    '+inc('dispatch.inc')),
 ('''    if(input->kind==GSC_PLAYER_SET_NORMAL_HEALTH||input->kind==GSC_PLAYER_GET_NORMAL_HEALTH)
        return PlayerNormalHealthInvoke(input,output,error,size,current,lease);
''',''))
g='src/game/'
edit(g+'g_cod1_player_lifetime.h',before_line('int G_Cod1PlayerLifetimeSameCompleted(','''typedef struct {int index,start,duration;} cod1PlayerShock_t;
int G_Cod1PlayerShockCommit(const cod1PlayerLifetime_t*,int,int,int,cod1PlayerShock_t*);
'''))
edit(g+'g_cod1_player_lifetime.inc',before_line(' cod1PlayerLifetime_t receipt;\n GscEntityRef born;',' cod1PlayerShock_t shock;\n'),
 before_line('static void Cod1BeginEventComplete(',inc('life.inc')))
f=h+'g_cod1_shellshock_host.inc'
a=block(f,'static int GscTestShellshockCurrent(','static int GscTestShellshockAdmission(')
b1=a[:a.index('static int GscTestShellshockTime(')]
b1=sub(b1,'GscTestShellshockCurrent(const GscTestShellshockScene *lease) {\n    GscSessionSnapshot snapshot;', 'GscTestShellshockView(const GscTestShellshockScene *lease,GscSessionTiming*snapshot) {')
b1=sub(b1,'gsc_session_snapshot(lease->session,&snapshot)','gsc_session_timing(lease->session,snapshot)')
b1=sub(b1,'snapshot.error[0]','snapshot.has_error').replace('snapshot.','snapshot->')
b1+='''static int GscTestShellshockCurrent(const GscTestShellshockScene*lease){
    GscSessionTiming t;
    return GscTestShellshockView(lease,&t);
}
static int GscTestShellshockTime(const GscTestShellshockScene*lease,int ms){
    GscSessionTiming t;
    return GscTestShellshockView(lease,&t)&&gscTestShellshockInitialization&&
        ms>=0&&t.state==GSC_SESSION_RUNNING&&t.logical_ms==ms;
}
'''
edit(f,(a,b1),(block(f,'/* GAME 37DE0','static int GscTestShellshockPublish('),inc('shock.inc')))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==15,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
