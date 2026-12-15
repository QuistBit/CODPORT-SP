from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0521')
prev=w.parent/'iteration-0520'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0520/BUILD_INPUTS.json').read_bytes())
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
 ('GSC_VEHICLE_RESUME_SPEED};','''GSC_VEHICLE_RESUME_SPEED,
 GSC_VEHICLE_ENGINE_ON,GSC_VEHICLE_ENGINE_OFF,GSC_VEHICLE_TARGET_VECTOR,
 GSC_VEHICLE_TARGET_ENTITY,GSC_VEHICLE_TARGET_CLEAR};'''),
 ('typedef struct {GscEntityRef owner;GscVehicleNodeRef node;uint64_t program;int now_ms,kind;float values[2];} GscVehicleMethodRequest;',
 '''typedef struct {
 GscEntityRef owner;uint64_t program;int now_ms,kind;
 union {
  struct {GscVehicleNodeRef node;float values[2];};
  struct {GscEntityRef target;float point[3];int bad;};
 };
} GscVehicleMethodRequest;'''))
edit(v+'gsc_vehicle_methods_descriptor.inc',('descriptor<=2206','descriptor<=2200+GSC_VEHICLE_TARGET_CLEAR'),
 ('"resumeSpeed"}','"resumeSpeed",\n "startEngineSound","stopEngineSound","setTurretTargetVec","setTurretTargetEnt","clearTurretTarget"}'),
 ('i<6','i<GSC_VEHICLE_TARGET_CLEAR'))
edit(v+'gsc_fixture.c',('argc>=(k==2?0:k==5?2:1)','argc>=(k==2||k>=GSC_VEHICLE_ENGINE_ON?0:k==5?2:1)'))
edit(v+'gsc_vm_vehicle_methods.inc',(' if(kind==1||kind==3){',' '+inc('vm.inc').strip()+' if(kind==1||kind==3){'))
edit(v+'gsc_session.h',before_line('int gsc_session_select_vehicle_methods(','''int gsc_session_vehicle_claim(const GscVehicleMethodRequest*,int(*)(void*),void*);
'''))
edit(v+'gsc_session.c',('GscVehicleMethodHost vehicle_methods;int vehicle_methods_enabled;','GscVehicleMethodHost vehicle_methods;int vehicle_methods_enabled;void *vehicle_control;'))
edit(v+'gsc_session_vehicle_methods.inc',before_line('static int session_vehicle_method(',inc('lease.inc')),
 before_line(' q=expected=*input;', ' if(input->kind>=GSC_VEHICLE_ENGINE_ON)return session_vehicle_control(s,input,error,cap,current,ctx);\n'))
edit('src/game/bg_cod1_vehicle14.h',('stepFraction,unknown188;int32_t targetEntity;','stepFraction;int32_t targetActive,targetEntity;'))
edit('src/game/bg_cod1_vehicle_frame14.h',('r.unknown188','r.targetActive'))
edit(h+'g_cod1_vehicle_host.inc',
 ('GscEntityRef owner,children[2];','GscEntityRef owner,children[2],target;'),
 ('static int GscVehiclePrepared(GscVehicleRow*r){','static int GscVehiclePreparedAtHealth(GscVehicleRow*r,int health){'),
 ('||!e->takedamage||e->health||','||!e->takedamage||e->health!=health||'),
 before_line(' for(i=0;i<2;i++)if(r->record.soundEntities[i]!=2047){',
 ''' if(r->target.epoch){
  if(r->record.targetEntity!=(int)r->target.slot||!G_Cod1EntitySameAllocation(&r->target))return 0;
 }else if(r->record.targetEntity!=2047)return 0;
'''),
 before_line('static int GscVehicleCommitted(','''static int GscVehiclePrepared(GscVehicleRow*r){return GscVehiclePreparedAtHealth(r,0);}
'''),
 before_line('int G_Cod1VehicleBeforeFree(',inc('retire.inc')),
 ('r=GscVehicleFind(ref);return !r||GscVehicleDestroy(r,0);','if(!ref)return 0;\n r=GscVehicleRetireReferences(ref);return !r||GscVehicleDestroy(r,0);'))
edit(h+'g_cod1_vehicle_methods.inc',
 (' int time;uint64_t epoch;',' int time,health;uint64_t epoch;'),
 (' GscVehiclePrepared(l->row)&&',''' GscVehiclePreparedAtHealth(l->row,l->health)&&
 (l->q.kind<GSC_VEHICLE_ENGINE_ON||(l->epoch==gscVehicleBankEpoch&&l->epoch&&
  g_gametype.integer==GT_SINGLE_PLAYER&&G_Cod1MapEntities()&&
  l->row->record.entity==(int)l->q.owner.slot&&!l->row->deleteAttempted))&&'''),
 before_line('static int GscVehicleMethod(void*',inc('control.inc')),
 ('l.q.kind>6||!GscVehiclePrepared(r))return 0;',
 '''l.q.kind>GSC_VEHICLE_TARGET_CLEAR)return 0;
 if(l.q.kind>=GSC_VEHICLE_ENGINE_ON){
  if(!G_Cod1EntitySameAllocation(&l.q.owner)||!gsc_session_vehicle_claim(input,current,context))return 0;
  l.health=g_entities[l.q.owner.slot].health;
 }
 if(!GscVehiclePreparedAtHealth(r,l.health))return 0;'''),
 before_line(' if(l.q.kind==1||l.q.kind==3){',
 ''' if(l.q.kind>=GSC_VEHICLE_ENGINE_ON){
  ok=GscVehicleControl(&l,error,cap);
  gscVehicleBusy=0;return ok;
 }
'''))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==11,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
