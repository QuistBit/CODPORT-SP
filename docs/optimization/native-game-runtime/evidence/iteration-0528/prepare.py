from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0528')
prev=w.parent/'iteration-0527'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0527/BUILD_INPUTS.json').read_bytes())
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
vhead=v+'actor-float-profile.h'
edit(vhead,
('int Cod1ActorFloatConsume(const R243ActorFloatRequest*,const R243ActorFloatReply*,const char*,size_t,int(*)(void*),void*);',
'''int Cod1ActorFloatVMReadIdentity(const R243ActorFloatRequest*,int(*)(void*),void*);
int Cod1ActorFloatConsume(const R243ActorFloatRequest*,const R243ActorFloatReply*,const char*,size_t,int(*)(void*),void*,int);
int Cod1ActorFloatReadClose(const R243ActorFloatRequest*,int(*)(void*),void*);'''))
edit(v+'actor-float-vm.inc',
before_line('int R243ActorFloatExactCallCurrent(',
'''/* Address of the actual outgoing VM call. The Session copy by itself
 * is not a request. No host calls are made until GAME owns its snapshot. */
int Cod1ActorFloatVMReadIdentity(const R243ActorFloatRequest*source,int(*current)(void*),void*ctx){
 const R243ActorFloatCall*c=r243ActorFloatActive;
 return c&&!c->checking&&source==&c->q&&current==r243_actor_float_current&&
        (uintptr_t)ctx==c->seal.call&&r243_actor_float_scope(r243ActorFloatActive);
}
'''))
a=v+'actor-float-session.inc'
edit(a,
('uint64_t id;unsigned profile_mask;', 'uint64_t id;unsigned profile_mask;int64_t origin;'),
('uint64_t id;int logical,origin;unsigned mask;', 'uint64_t id;int logical;int64_t origin;unsigned mask;'),
('s->view.logical_ms==i->q.now&&','s->view.logical_ms==i->q.now&&s->view.origin_host_ms==i->origin&&'),
('f.id.profile_mask=s->actor_float_profile_mask;f.id.q=*input;', 'f.id.profile_mask=s->actor_float_profile_mask;f.id.origin=s->view.origin_host_ms;f.id.q=*input;'),
(block(a,'/* A value-equal copy grants','static int r243_actor_float_session_validate('),
'''/* Caller and buffers are already under the VM and Session scopes.
 * Claim the exact tuple once before any host callback. Only immutable
 * clock inputs are used. Revalidate both scopes and resources at close. */
int Cod1ActorFloatConsume(const R243ActorFloatRequest*q,const R243ActorFloatReply*out,const char*error,
 size_t cap,int(*current)(void*),void*context,int hostNow){
 R243ActorFloatSessionFrame*f=r243ActorFloatSessionActive;
 if(!f || f->consumed || q!=&f->id.q || out!=&f->reply || error!=f->error ||
    cap!=sizeof(f->error) || current!=f->seal.current || context!=f->seal.context ||
    !Cod1ActorFloatVMReadIdentity(f->seal.source,current,context)||
    !r243_actor_float_session_scope(f)||f->seal.origin<0||q->now<0||
    f->seal.origin>INT_MAX-q->now||hostNow!=f->seal.origin+q->now)return 0;
 f->consumed=1;
 return 1;
}
int Cod1ActorFloatReadClose(const R243ActorFloatRequest*q,int(*current)(void*),void*context){
 R243ActorFloatSessionFrame*f=r243ActorFloatSessionActive;
 if(!f||f->consumed!=1||q!=&f->id.q||q->method!=R243_ACTOR_FLOAT_ENEMY||
    current!=f->seal.current||context!=f->seal.context)return 0;
 f->consumed=2;
 return r243_actor_float_session_current(f)&&f->consumed==2&&
        Cod1ActorFloatVMReadIdentity(f->seal.source,current,context);
}
'''))
edit('src/game/g_cod1_entity_host.h',before_line('const GscAiArrayHost *G_Cod1AiArrayHost( void );',
'''/* One synchronous read, with the same exclusive constructor check as
 * GetAIArray. Grants no array and no authority to alter the roster. */
int G_Cod1AiDomainFenceRead(const cod1AiDomainSnapshot_t*,int,int(*)(void*),void*);
'''))
a=h+'g_cod1_ai_array_host.inc'
edit(a,before_line('static int Cod1AiCollect(',
'''int G_Cod1AiDomainFenceRead(const cod1AiDomainSnapshot_t*captured,int hostTime,
    int(*current)(void*),void*lease){
    cod1AiDomainSnapshot_t expected;
    int ok;
    if(cod1AiArrayBusy){cod1AiArrayCancelled=1;return 0;}
    if(!captured||!current||Cod1AiPrivate(captured,sizeof(*captured))||
       !Cod1AiOwner()||!cod1AiDomain.sealed||!cod1AiDomain.complete||
       cod1AiDomain.invalid||cod1AiDomain.unaccountedRows||
       memcmp(captured,&cod1AiDomain,sizeof(*captured))||
       level.time!=hostTime||level.spawning||level.restarted)return 0;
    expected=*captured;
    cod1AiArrayBusy=1;cod1AiArrayCancelled=0;
    ok=Cod1AiLease(&expected,hostTime,current,lease)&&!cod1AiArrayCancelled&&
       !memcmp(captured,&expected,sizeof(expected));
    cod1AiArrayBusy=0;
    return ok;
}
'''))
a=h+'g_cod1_actor_float.inc'
edit(a,
('typedef struct {\n R243ActorFloatRequest q,seal;',
'''typedef struct {
 int32_t activation;
 int alive,initialized,dataInitialized,nativeDataInitialized;
} Cod1ActorFloatReservation;
typedef struct {
 R243ActorFloatRequest q,seal;'''),
('cod1AiDomainSnapshot_t domain;GscAiArrayRequest censusRequest;GscAiArraySnapshot census;',
'''cod1AiDomainSnapshot_t domain;
 Cod1ActorFloatReservation reservation[COD1_ACTOR_CAPACITY];
 unsigned char enemy[COD1_SENTIENT_CAPACITY];unsigned enemyCount;'''),
before_line('static R243ActorFloatGameFrame*r243ActorFloatGameActive;',
'''/* Single threaded GAME. Every use is exclusive, bound to the active
 * request and nonce. Clear the entire frame on acquisition. */
static R243ActorFloatGameFrame cod1ActorFloatDistanceRead;
'''),
('return ActorOverlap(p,n,&r243ActorFloatGameActive,',
'''return ActorOverlap(p,n,&cod1ActorFloatDistanceRead,sizeof(cod1ActorFloatDistanceRead))||
  ActorOverlap(p,n,&r243ActorFloatGameActive,'''),
('unsigned i;\n float best=', 'unsigned j;\n float best='),
(''' for(i=0;i<COD1_SENTIENT_CAPACITY;i++){
  const cod1SentientRecord_t*s=f->sentients+i;
  const Cod1ObservationTarget*binding;''',
''' for(j=0;j<f->enemyCount;j++){
  unsigned i=f->enemy[j];
  const cod1SentientRecord_t*s=f->sentients+i;
  const Cod1ObservationTarget*binding;'''),
('  if(s->activation<0||s->defaults.team!=3u-own)continue;\n',''),
before_line('static int ActorFloatRosterCurrent(',inc('occupants.inc')),
('unsigned i;cod1ActorLease_t lease;cod1AiDomainSnapshot_t domain;', 'unsigned i,team=f->sentients[f->lease.sentientIndex].defaults.team;cod1ActorLease_t lease;'),
('''    !G_Cod1AiDomainRead(&domain,NULL,0)||memcmp(&domain,&f->domain,sizeof(domain))||
    !domain.sealed||!domain.complete||domain.invalid||domain.unaccountedRows||!ActorFloatPlayers(f,0))return 0;''',
'''    !ActorFloatOccupants(f,0)||!ActorFloatPlayers(f,0))return 0;
 f->enemyCount=0;'''),
('''  if(!ActorLeaseValid(&lease))return 0;
  /* Every physical PLAYER''',
'''  if(!ActorLeaseValid(&lease))return 0;
  if((team==1||team==2)&&s->defaults.team==3u-team)f->enemy[f->enemyCount++]=(unsigned char)i;
  /* Every physical PLAYER'''),
('const GscAiArrayHost*census=NULL;int ok=0;', 'int distance,ok=0;'),
(block(a,'    !R243ActorFloatNativeBuffersCurrent(input,out,error,cap,current,context)||\n    ActorFloatPrivate',' if(lease.kind==COD1_ACTOR_LEASE_ACTOR)f->actor='),
'''    ActorFloatPrivate(input,sizeof(*input))||ActorFloatPrivate(out,sizeof(*out))||ActorFloatPrivate(error,cap)||
    !Cod1ActorFloatConsume(input,out,error,cap,current,context,level.time))return 0;
 q=*input;distance=q.method==R243_ACTOR_FLOAT_ENEMY;
 if(!R243ActorFloatMask(q.method)||!q.program||!q.runtime||!q.catalog||!q.call||
    (!distance&&(!R243ActorFloatNativeBuffersCurrent(input,out,error,cap,current,context)||
     !R243ActorFloatSessionHostTimeCurrent(&q,level.time)||
     !R243ActorFloatExactCallCurrent(&q,current,context)))||
    !ActorFloatReceiver(&q.entity,distance,&lease))return 0;
 f=distance?&cod1ActorFloatDistanceRead:malloc(sizeof(*f));if(!f)return 0;
 memset(f,0,sizeof(*f));f->q=f->seal=q;f->source=input;f->lease=lease;
'''),
('f->reply.bits=0x7fc00000u;f->censusRequest.now_ms=q.now;f->censusRequest.team_mask=14;',
 'f->reply.bits=0x7fc00000u;'),
('if(q.method==R243_ACTOR_FLOAT_ENEMY&&(!G_Cod1AiDomainRead(&f->domain,NULL,0)||!ActorFloatPlayers(f,1)))goto done;',
'''if(distance&&(!G_Cod1AiDomainRead(&f->domain,NULL,0)||!ActorFloatPlayers(f,1)||
    !ActorFloatOccupants(f,1)))goto done;'''),
(block(a,' if(!r243_actor_float_game_fence(f)||\n    !census->query',' if(!ActorFloatDistance(f,&f->reply))'),
''' /* The VM and Session callbacks run under the constructor read guard.
  * The census, paired reservations and all subsequent reads are pure. */
 if(!distance||!G_Cod1AiDomainFenceRead(&f->domain,f->hostNow,ActorFloatReadCurrent,f)||
    !r243_actor_float_game_scope(f))goto done;
'''),
('done:r243ActorFloatGameActive=NULL;free(f);return ok;',
'''done:
 r243ActorFloatGameActive=NULL;
 if(distance){f->source=NULL;f->current=NULL;f->context=NULL;}
 else free(f);
 return ok;'''))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
