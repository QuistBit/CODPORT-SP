from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0544')
prev=w.parent/'iteration-0543'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0543/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0545' and b['source']['after']['sha256']=='5c76e97e003357a91517b779d819b24bca7214cae02f7c653a745ee440578f07'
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
assert aggregate(before)==b['source']['after'] and len(before)==1939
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
edit(v+'gsc_fixture.h',('#define GSC_ENTITY_HOOK_BOOTSTRAP_MAX 64',
'''/* Independent of simultaneous Actor leases. One spawner root per
 * physical port slot and one shared root per selected resource at most.
 * The GAME adapter checks its slot and catalog bounds at compile time. */
#define GSC_ENTITY_HOOK_BOOTSTRAP_MAX (1024 + GSC_RESOURCE_BOOTSTRAP_MAX)'''))
edit('src/game/g_cod1_actor.h',('#define COD1_ACTOR_ENTITY_HOOKS_MAX 32',
'''#define COD1_ACTOR_ENTITY_HOOKS_MAX (ENTITYNUM_MAX_NORMAL - MAX_CLIENTS)
#if COD1_ACTOR_ENTITY_HOOKS_MAX + COD1_AITYPE_RESOURCES_MAX > GSC_ENTITY_HOOK_BOOTSTRAP_MAX
#error The map entity and resource cohort must fit a single VM bootstrap.
#endif'''))
name=h+'g_cod1_actor_bootstrap_host.inc'
ctor=block(name,'static int Cod1ActorPrefixConstruct(','static int Cod1ActorPrefixNodeTarget(')
assign=ctor[ctor.index('    memset(&entities,0,'):ctor.index('    cod1ActorPrefixBusy=1;')]
entry='static int Cod1ActorPrefixRun('
header=block(name,entry,'    Cod1LoadProfileBegin( &actorProfile );')
assert assign in header
c=sub(ctor,assign,'''    if(!Cod1ActorHookCountValid())
        return Cod1ActorPrefixFail(error,size,"actor prefix exceeds map entity slots");
''')
c=sub(c,'cod1AitypeResourceSelection_t selection;cod1ActorEntityHookPhaseRequest_t entities;','cod1AitypeResourceSelection_t selection;')
c=sub(c,'cod1ActorEntityHookPhaseResult_t hooks;cod1ActorPlacedAitypeEntryRequest_t request;','cod1ActorPlacedAitypeEntryRequest_t request;')
c=sub(c,'uint32_t i,j;int ok=0;','uint32_t i;int ok=0;')
removeStart=header.index('    cod1AitypeResourceSelection_t selection;')
removeEnd=header.index('    GscActorBootstrapServices api;')
r=header[:removeStart]+header[removeEnd:]
r=r[:r.index('    memset(&selection,0,sizeof(selection));')]
r=sub(r,'uint32_t i,j;int ok=0;','uint32_t i,hookCount=0;int ok=0;')
edit(name,(ctor,inc('collect.inc')+c),(header,r),
('''    if(!G_Cod1ActorRunEntityHookPhaseViaServices(&api,&entities,&hooks,error,size)){ok=0;goto done;}
    cod1ActorPrefix.hookCount=hooks.hookCount;
    if(!hooks.phaseInvoked||!hooks.allReturned){ok=0;Cod1ActorPrefixFail(error,size,"constructed-cohort hooks did not return");goto done;}''',
'''    if(!Cod1ActorHookStart(&api,&hookCount,error,size)||epoch!=cod1ActorPrefix.epoch||
       receipt!=cod1ActorPrefix.receipt||!Cod1ActorPrefixCurrent(receipt)||api.current(api.context)!=1)goto done;
    cod1ActorPrefix.hookCount=hookCount;'''))
vname=v+'gsc_vm_resource_bootstrap.inc'
vm=block(vname,'int gsc_start_entity_hooks(','int gsc_start_resource_hooks(')
job=sub(vm,'GscEntityHookBootstrapEntry entries[GSC_ENTITY_HOOK_BOOTSTRAP_MAX];GscEntityHookBootstrapResult result;',
    '''/* One immutable private row and resolved handle per supplied call.
     * Copy before preflight. No borrowed request address survives a yield. */
    typedef struct {GscEntityHookBootstrapEntry item;int handle;} HookJob;
    HookJob *jobs;GscEntityHookBootstrapResult result;''')
job=sub(job,'int fns[GSC_ENTITY_HOOK_BOOTSTRAP_MAX],module','int module')
job=sub(job,'memcpy(entries,input,count*sizeof(*input));','')
job=sub(job,'    time_root_required=r243_time_root_required(r);','''    jobs=malloc(count*sizeof(*jobs));
    if(!jobs)return inherited_entry_error(error,size,"entity hook request allocation refused");
    for(i=0;i<count;++i)jobs[i].item=input[i];
    time_root_required=r243_time_root_required(r);''')
job=job.replace('entries[i]','jobs[i].item').replace('fns[i]','jobs[i].handle')
job=sub(job,'!gsc_runtime_script_function_available(r,jobs[i].item.module,jobs[i].item.function))',
    '''!gsc_runtime_script_function_available(r,jobs[i].item.module,jobs[i].item.function)){
            free(jobs);''')
job=sub(job,'entity hook function or certificate is unavailable");','entity hook function or certificate is unavailable");\n        }')
job=sub(job,'    *out=result;return ok;','    free(jobs);*out=result;return ok;')
assert job.count('free(jobs)')==2 and not any(x in job for x in ('entries[','fns['))
edit(vname,(vm,job))
name=h+'g_cod1_actor_entity_hooks.inc'
old=block(name,'int G_Cod1ActorRunEntityHookPhaseViaServices(','int G_Cod1ActorRunEntityHookPhase(')
work=sub(old,'''    ActorEntityPhaseContext context;cod1ActorEntityHookPhaseResult_t result;
    GscEntityHookBootstrapEntry plan[GSC_ENTITY_HOOK_BOOTSTRAP_MAX];GscEntityHookBootstrapResult run;''',
'''    typedef struct {
        ActorEntityPhaseContext state;
        cod1ActorEntityHookPhaseResult_t result;
        GscEntityHookBootstrapResult run;
    } HookWork;
    HookWork *work;ActorEntityPhaseContext *context;
    GscEntityHookBootstrapEntry *plan=NULL;
    uint32_t needed;''')
work=sub(work,'    memset(&context,0,sizeof(context));context.request=*input;memset(&result,0,sizeof(result));*out=result;',
'''    memset(out,0,sizeof(*out));
    if(!input->count||input->count>COD1_ACTOR_ENTITY_HOOKS_MAX){
        EntityError(error,size,"entity hook count outside map slot range");return 0;
    }
    work=calloc(1,sizeof(*work));
    if(!work){EntityError(error,size,"entity hook phase allocation refused");return 0;}
    context=&work->state;context->request=*input;''')
work=sub(work,'cod1AitypePhaseInvoked||!context.request.count||context.request.count>COD1_ACTOR_ENTITY_HOOKS_MAX||',
    'cod1AitypePhaseInvoked||!cod1AitypeCount||cod1AitypeCount>COD1_AITYPE_RESOURCES_MAX||')
work=sub(work,'    memset(plan,0,sizeof(plan));memset(&run,0,sizeof(run));memset(seen,0,sizeof(seen));',
    '    needed=cod1AitypeCount;memset(seen,0,sizeof(seen));')
work=sub(work,'        context.resource[i]=resource;context.intake[i]=intake;',
'''        if(ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL)goto refused;
        context.resource[i]=resource;context.intake[i]=intake;
        if(intake)++needed;
        seen[resource]=1;
    }
    for(j=0;j<cod1AitypeCount;++j)if(!seen[j])goto refused;
    if(needed>GSC_ENTITY_HOOK_BOOTSTRAP_MAX)goto refused;
    plan=calloc(needed,sizeof(*plan));
    if(!plan){EntityError(error,size,"complete entity hook plan allocation refused");goto fail;}
    memset(seen,0,sizeof(seen));
    for(i=0;i<context.request.count;++i){
        GscEntityRef *ref=&context.request.entities[i];uint64_t intake=context.intake[i];
        resource=context.resource[i];''')
work=sub(work,'            if(!NativeStaticTextCapture(g_entities[ref->slot].classname,&classname)||!classname.present)goto refused;',
    '            if(n>=needed||!NativeStaticTextCapture(g_entities[ref->slot].classname,&classname)||!classname.present)goto refused;')
work=sub(work,'        if(!seen[resource]) {','        if(!seen[resource]) {\n            if(n>=needed)goto refused;')
work=sub(work,'    if(!ActorEntityPhaseCurrent(&context,0))goto refused;','    if(n!=needed||!ActorEntityPhaseCurrent(context,0))goto refused;')
work=work.replace('context.','context->').replace('host.user=&context;','host.user=context;')
work=work.replace('result.','work->result.').replace('run.','work->run.').replace(',&run,error,size)',',&work->run,error,size)')
work=sub(work,'    work->result.attempted=work->run.attempted;work->result.allReturned=ok;',
    '''    if(work->run.attempted>n){EntityError(error,size,"entity hook service returned an invalid prefix");goto fail;}
    if(ok&&work->run.attempted!=n){ok=0;EntityError(error,size,"incomplete entity hook service prefix");}
    work->result.attempted=work->run.attempted;work->result.allReturned=ok;''')
work=sub(work,'    *out=result;return ok;','    *out=work->result;free(plan);free(work);return ok;')
work=sub(work,'three-label catalog");return 0;','three-label catalog");\nfail:\n    free(plan);free(work);return 0;')
assert 'work->work' not in work and 'work->result.hooks[i].run=work->run.runs[i]' in work
edit(name,
('    int resource[COD1_ACTOR_ENTITY_HOOKS_MAX];','''    int resource[COD1_ACTOR_ENTITY_HOOKS_MAX];
    GscEntityRef collected[COD1_ACTOR_ENTITY_HOOKS_MAX];'''),
('    ActorEntityPhaseContext *context=user;GscEntityRef spawners[COD1_ACTOR_ENTITY_HOOKS_MAX];','    ActorEntityPhaseContext *context=user;'),
('    size_t count=0,total=0;uint32_t i;int slot;','    size_t count=0,total=0,spawner=0;uint32_t i;int slot;'),
('!G_Cod1SpawnerCollectAll(spawners,COD1_ACTOR_ENTITY_HOOKS_MAX,&count,NULL,0)','!G_Cod1SpawnerCollectAll(context->collected,context->request.count,&count,NULL,0)'),
('            if(placed||G_Cod1SpawnerIntakeIdentity(ref)!=context->intake[i]||','''            if(placed||spawner>=count||!ActorRefEqual(ref,&context->collected[spawner++])||
               G_Cod1SpawnerIntakeIdentity(ref)!=context->intake[i]||'''),
('    return 1;\n}\n'+old,'    return spawner==count;\n}\n'+work))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==5,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
