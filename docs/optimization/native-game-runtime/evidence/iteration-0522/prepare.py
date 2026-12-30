from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0522')
prev=w.parent/'iteration-0521'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0521/BUILD_INPUTS.json').read_bytes())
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
 ('GSC_VEHICLE_TARGET_ENTITY,GSC_VEHICLE_TARGET_CLEAR};','GSC_VEHICLE_TARGET_ENTITY,GSC_VEHICLE_TARGET_CLEAR,GSC_VEHICLE_CONVERT};'),
 ('typedef struct { GscEntityRef entity;int now_ms; } GscDeleteTransactionRequest;',
 '''/* Nonzero vehicle_program requests a script-object handoff. Physical
 * disposal is still required for every ordinary delete operation. */
typedef struct { GscEntityRef entity;int now_ms;uint64_t vehicle_program; } GscDeleteTransactionRequest;'''),
 ('} GscDeleteTransactionServices;', '''    int (*handoff)(void*,const GscEntityExecutionCertificate*);
} GscDeleteTransactionServices;'''))
edit(v+'gsc_vehicle_methods_descriptor.inc',('descriptor<=2200+GSC_VEHICLE_TARGET_CLEAR','descriptor<=2200+GSC_VEHICLE_CONVERT'),
 ('"clearTurretTarget"}','"clearTurretTarget","freeVehicle"}'),
 ('i<GSC_VEHICLE_TARGET_CLEAR','i<(g->delete_transactions_selected?GSC_VEHICLE_CONVERT:GSC_VEHICLE_TARGET_CLEAR)'))
edit(v+'gsc_vm_vehicle_methods.inc',
 before_line('static int vehicle_method_invoke(','''static int delete_transaction_call(GscRuntime*,const Value*,int,Value*,int);
'''),
 before_line(' if(r->entity_method_busy||', ''' if(kind==GSC_VEHICLE_CONVERT){
  if(r->vehicle_spawn_busy)return rfail(r,line,"vehicle conversion during construction");
  return delete_transaction_call(r,receiver,line,NULL,1);
 }
'''))
edit(v+'gsc_session.h',before_line('int gsc_session_vehicle_claim(','''int gsc_session_vehicle_transfer_begin(const GscDeleteTransactionRequest*,const GscDeleteTransactionServices*);
'''))
edit(v+'gsc_session_delete_transactions.inc',
 ('    GscDeleteTransactionServices backend;','    GscDeleteTransactionServices backend;int claimed;\n    const GscDeleteTransactionRequest *expected;'),
 before_line('static int session_delete_transaction(',inc('session.inc')),
 ('lease.request=&request;lease.facade=&facade;',
  'lease.request=&request;lease.facade=&facade;lease.expected=&expected;'),
 ('facade.notify_death=session_delete_death;original=facade;',
 '''facade.notify_death=session_delete_death;
    if(request.vehicle_program){
        if(!s->vehicle_methods_enabled||!services->handoff)return 0;
        facade.handoff=session_delete_handoff;
    }
    original=facade;'''),
 ('if(!session_delete_current(&lease))ok=0;','if(!session_delete_current(&lease)||(expected.vehicle_program&&!lease.claimed))ok=0;'))
edit(v+'gsc_fixture.c',
 ('                 GscEntityExecutionCertificate certificate;\n                 GscMapExecutionCertificate map_certificate;',
  '''                 GscEntityExecutionCertificate certificate,returned_body;
                 uint64_t returned_serial;
                 GscMapExecutionCertificate map_certificate;'''),
 ('''    if (r->stack_program.words) return run_task_stack(r, task, budget);
    return r->results_enabled ? run_task_results(r, task, budget) : run_task(r, task, budget);''',
  '''    int ok=r->stack_program.words?run_task_stack(r,task,budget):
        r->results_enabled?run_task_results(r,task,budget):run_task(r,task,budget);
    if(task->returned_body.serial){
        memset(&task->returned_body,0,sizeof(task->returned_body));task->returned_serial=0;
    }
    return ok;'''))
edit(v+'gsc_vm_state.inc',
 before_line('static int entity_certificate_current(',inc('post.inc')),
 before_line('    if(!task->certificate.serial)return 1;', '''    if(task->returned_body.serial){
        if(!returning_body_current(r,task,time_root))return 0;
        if(returning_self(r,task,&task->certificate.owner))return 1;
    }
'''),
 ('    if (readonly_context_selected(r,task)) {','    if (!task->returned_body.serial&&readonly_context_selected(r,task)) {'),
 ('    if(task->initial_self.kind==V_ENTITY) {','    if(task->initial_self.kind==V_ENTITY&&!returning_self(r,task,&task->initial_self.entity)) {'),
 ('    for(n=0;n<task->depth;n++)if(task->frames[n].self.kind==V_ENTITY) {','    for(n=0;n<task->depth;n++)if(task->frames[n].self.kind==V_ENTITY&&!returning_self(r,task,&task->frames[n].self.entity)) {'))
edit(v+'gsc_vm_delete_transactions.inc',
 ('    GscEntityRef owner;GscMapExecutionCertificate map;','    GscEntityRef owner;GscMapExecutionCertificate map;GscEntityExecutionCertificate body;'),
 ('static int delete_transaction_invoke(GscRuntime *r,const Value *receiver,int line,Value *out) {',
  inc('discharge.inc')+'static int delete_transaction_call(GscRuntime *r,const Value *receiver,int line,Value *out,int vehicle) {'),
 ('request.now_ms=r->now_ms;expected=request;','''request.now_ms=r->now_ms;
    if(vehicle){
        if(!r->vehicle_methods_enabled||!(request.vehicle_program=gsc_runtime_program_identity(r)))
            return rfail(r,line,"vehicle conversion requires a current program");
        services.handoff=delete_transaction_handoff;
    }
    expected=request;'''),
 ('    ok=delete_transaction_release_main(r,&lease.owner,line);',
  '''    if(vehicle){
        ok=delete_transaction_returning(&lease);
        if(!ok){rfail(r,line,"vehicle script object handoff missing");goto done;}
    }else ok=delete_transaction_release_main(r,&lease.owner,line);'''),
 ('    if(ok&&out)memset(out,0,sizeof(*out));return ok;\n}', '''    if(ok&&out)memset(out,0,sizeof(*out));return ok;
}
static int delete_transaction_invoke(GscRuntime *r,const Value *receiver,int line,Value *out){
    return delete_transaction_call(r,receiver,line,out,0);
}'''))
edit('src/game/g_cod1_vehicle.h',
 before_line('int G_Cod1VehicleThreadCurrent(','''int G_Cod1VehicleHandoffCurrent(const GscEntityRef*);
int G_Cod1VehicleEntityHandoff(const GscEntityRef*);
int G_Cod1VehicleBodyPublished(const GscEntityRef*);
'''))
edit(h+'g_cod1_entity_host.c',
 before_line('static uint32_t cod1EntityGeneration[MAX_GENTITIES];','static uint32_t cod1ScriptReservation[MAX_GENTITIES];\n'),
 before_line('    memset( cod1EntityGeneration, 0, sizeof( cod1EntityGeneration ) );',
  '    memset(cod1ScriptReservation,0,sizeof(cod1ScriptReservation));\n'),
 before_line('    if ( cod1EntityGeneration[slot] == UINT32_MAX ) {',
 '''    if(cod1ScriptReservation[slot]){
        cod1EntityGeneration[slot]=cod1ScriptReservation[slot];
        cod1ScriptReservation[slot]=0;
    }
'''),
 (block(h+'g_cod1_entity_host.c','static int EntityValidate( void *user,','static int EntityLookup( void *user,'),inc('script.inc')+'\n'),
 ('ref.generation = cod1EntityGeneration[match];','ref.generation = EntityScriptGeneration((unsigned)match);'),
 ('snapshot[matches].generation = cod1EntityGeneration[i];','snapshot[matches].generation = EntityScriptGeneration((unsigned)i);'))
edit(h+'g_cod1_entity_delete_transaction.inc',
 ('if(!input||!services||DeleteTransactionPrivate(input,sizeof(*input))||','if(!input||!services||input->vehicle_program||DeleteTransactionPrivate(input,sizeof(*input))||'))
edit(h+'g_cod1_loop_fx_host.inc',
 ('(void)u;if(!input||!api)return 0;r=GscTestLoopRow(&input->entity);',
 '''(void)u;if(!input||!api)return 0;
 if(input->vehicle_program)return GscVehicleDelete(NULL,input,api,error,cap);
 r=GscTestLoopRow(&input->entity);'''))
edit(h+'g_cod1_vehicle_host.inc',
 before_line('static int GscVehicleDeleteStoragePrivate(','''static int GscVehicleRef(const GscEntityRef*,const GscEntityRef*);
'''+inc('residue.inc')),
 ('return GscVehicleDeleteStoragePrivate(p,n)||','return C1V14_Overlap(p,n,gscVehicleBodies,sizeof(gscVehicleBodies))||GscVehicleDeleteStoragePrivate(p,n)||'),
 (' if(!GscVehicleCommitted(r,ref,serial))return 0;',' if(!GscVehicleCommitted(r,ref,serial))return ref&&GscVehicleNotifyOwner(ref,serial);'),
 (' if(!ref)return 0;\n r=GscVehicleRetireReferences(ref);return !r||GscVehicleDestroy(r,0);',
  ''' if(!ref||ref->slot>=MAX_GENTITIES)return 0;
 r=GscVehicleRetireReferences(ref);
 if(r)return GscVehicleDestroy(r,0);
 return GscVehicleReleaseBody(ref);'''),
 before_line(' if(ok){memset(&gscVehicleBank,0,sizeof(gscVehicleBank));',' if(!GscVehicleReleaseMapBodies())ok=0;\n'))
vehicle=h+'g_cod1_vehicle_delete.inc'
helpers=block(vehicle,' /* Original3D4F0',' l->resources=1;return GscVehicleDeleteCurrent();')
moved=helpers.replace('  G_FreeEntity(g_entities+l->refs[i].slot);','  l->helper=i;G_FreeEntity(g_entities+l->refs[i].slot);l->helper=0;').replace('  l->row->record.soundEntities[i-1]=2047;', '''  if(l->request.vehicle_program)GscVehicleRetireReferences(l->refs+i);
  l->row->record.soundEntities[i-1]=2047;''')
edit(vehicle,
 (' int active,checking,time,phase[3],resources;', ' GscVehicleBodyReceipt detached;int notifying,handoff,helper;\n int active,checking,time,phase[3],resources;'),
 ('n<0||phase<0||phase>3||l->checking','n<0||phase<0||phase>3||l->checking||(l->request.vehicle_program&&(!n||l->helper!=n))'),
 before_line(' for(i=0;i<3;i++)if(l->refs[i].epoch){', ''' if(l->detached.serial&&memcmp(&l->detached,gscVehicleBodies+l->refs[0].slot,sizeof(l->detached)))return 0;
'''),
 (helpers,' if(!GscVehicleDeleteHelpers(l))return 0;\n'),
 ('static int GscVehicleDeleteBeforeFree(const GscEntityRef*ref){GscVehicleDeleteLease*l=&gscVehicleDelete;cod1DObjFree_t q,seal;int n,i,k,status;',
  '''static int GscVehicleDeleteHelpers(GscVehicleDeleteLease *l){int i,k;
'''+moved+''' return GscVehicleDeleteCurrent();
}
static int GscVehicleDeleteBeforeFree(const GscEntityRef*ref){GscVehicleDeleteLease*l=&gscVehicleDelete;cod1DObjFree_t q,seal;int n,status;'''),
 ('static int GscVehicleDeleteTopology(const GscVehicleRow*r){',
  inc('transfer.inc')+'static int GscVehicleDeleteTopology(const GscVehicleRow*r,int conversion){'),
 ('!GscVehiclePrepared((GscVehicleRow*)r)', '''!G_Cod1EntitySameAllocation(&r->owner)||
  !GscVehiclePreparedAtHealth((GscVehicleRow*)r,conversion?g_entities[r->owner.slot].health:0)'''),
 (' for(i=0;i<32;i++)if(gscVehicles[i].present&&gscVehicles[i].record.targetEntity!=2047)return 0;',
 ' if(!conversion)for(i=0;i<32;i++)if(gscVehicles[i].present&&gscVehicles[i].record.targetEntity!=2047)return 0;'),
 (' if(!r)return G_Cod1EntityDeleteTransactionHost()->invoke(', ' if(!r)return !input->vehicle_program&&G_Cod1EntityDeleteTransactionHost()->invoke('),
 ('!GscVehicleDeleteTopology(r))return 0;', '''!GscVehicleDeleteTopology(r,input->vehicle_program!=0))return 0;
 if(input->vehicle_program&&(!gsc_session_vehicle_transfer_begin(input,api)||
   r->program!=input->vehicle_program||r->owner.generation==UINT32_MAX||gscVehicleBodies[r->owner.slot].serial))return 0;'''),
 before_line(' if(services.notify_death(services.context,error,cap)!=1||!GscVehicleDeleteCurrent())goto done;',
  ' if(q.vehicle_program){ok=GscVehicleTransfer(l,error,cap);goto done;}\n'))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==14,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
