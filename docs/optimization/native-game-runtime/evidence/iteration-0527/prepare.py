from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0527')
prev=w.parent/'iteration-0526'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0526/BUILD_INPUTS.json').read_bytes())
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
('typedef struct {uint32_t bits;} R243ActorFloatReply;',
'''enum { COD1_FLOAT_VALUE=1, COD1_FLOAT_UNDEFINED=2 };
typedef struct {uint32_t bits,kind;} R243ActorFloatReply;'''),
('''static int ActorFloatReplyValid(unsigned method,uint32_t bits){
 uint32_t magnitude=bits&0x7fffffffu;''',
'''static int ActorFloatReplyValid(unsigned method,R243ActorFloatReply reply){
 uint32_t bits=reply.bits,magnitude=bits&0x7fffffffu;
 if(reply.kind==COD1_FLOAT_UNDEFINED)return method==R243_ACTOR_FLOAT_ENEMY&&!bits;
 if(reply.kind!=COD1_FLOAT_VALUE||!R243ActorFloatMask(method))return 0;
 if(method==R243_ACTOR_FLOAT_ENEMY)return bits<=UINT32_C(0x4cbebc20);'''),
('int R243ActorFloatValidationRefCurrent(const GscEntityRef*);',
'''int R243ActorFloatValidationRefCurrent(const GscEntityRef*);
int Cod1ActorFloatValidationEnemy(const GscEntityRef*);
int Cod1ActorFloatConsume(const R243ActorFloatRequest*,const R243ActorFloatReply*,const char*,size_t,int(*)(void*),void*);'''))
edit(v+'actor-float-session.inc',
('char error[384];} R243ActorFloatSessionFrame;', 'char error[384];int consumed;} R243ActorFloatSessionFrame;'),
before_line('static int r243_actor_float_session_validate(',
'''/* A value-equal copy grants no second physical query. Called just after
 * the ordinary VM/Session buffer checks. No external callbacks here. */
int Cod1ActorFloatConsume(const R243ActorFloatRequest*q,const R243ActorFloatReply*out,const char*error,
 size_t cap,int(*current)(void*),void*context){
 R243ActorFloatSessionFrame*f=r243ActorFloatSessionActive;
 if(!f || f->consumed || q!=&f->id.q || out!=&f->reply || error!=f->error ||
    cap!=sizeof(f->error) || current!=f->seal.current || context!=f->seal.context ||
    !r243_actor_float_session_scope(f))return 0;
 f->consumed=1;
 return 1;
}
'''),
('ActorFloatReplyValid(f.seal.q.method,f.reply.bits)','ActorFloatReplyValid(f.seal.q.method,f.reply)'),
('R243 ACTOR_FLOAT_SESSION_BOUND selectedZeroArgTypedFloatQueries1 nonemptyPathAndObservationMatrixStillHOLD1 noMAINSourceEntry1',
 'R243 ACTOR_FLOAT_SESSION_BOUND typedNumberOrUndefined1 nonemptyPathHOLD1 noMAINSourceEntry1'))
edit(v+'actor-float-vm.inc',
before_line('int R243ActorFloatNativeBuffersCurrent(',
'''int Cod1ActorFloatValidationEnemy(const GscEntityRef*ref){
 return R243ActorFloatValidationRefCurrent(ref)&&r243ActorFloatActive->expected.method==R243_ACTOR_FLOAT_ENEMY;
}
'''),
('if(!r||!receiver||argc!=0||!mask||receiver->kind!=V_ENTITY',
 'if(!r||!receiver||!mask||!entity_method_argc_valid(method,argc)||receiver->kind!=V_ENTITY'),
('ActorFloatReplyValid(method,c.reply.bits)','ActorFloatReplyValid(method,c.reply)'),
('memset(&value,0,sizeof(value));value.kind=V_NUMBER;memcpy(&value.number,&c.reply.bits,sizeof(c.reply.bits));ok=1;',
'''memset(&value,0,sizeof(value));
 if(c.reply.kind==COD1_FLOAT_UNDEFINED)value.kind=V_UNDEFINED;
 else {value.kind=V_NUMBER;memcpy(&value.number,&c.reply.bits,sizeof(c.reply.bits));}
 ok=1;'''))
edit(v+'gsc_fixture.c',
before_line('    if(descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD)return argc>=1&&argc<=MAX_PARAMS;',
 '    if(descriptor==R243_ACTOR_FLOAT_ENEMY)return argc>=0&&argc<=MAX_PARAMS;\n'),
('if(!r->actor_float_enabled||e->module[0]||e->argc!=0||','if(!r->actor_float_enabled||e->module[0]||!entity_method_argc_valid(e->receiver_native_target,e->argc)||'),
('if(!eval(r,f,e->a,depth+1,&a,line))return 0;return r243_actor_float_call(r,&a,e->receiver_native_target,0,line,out);',
'''if(!eval(r,f,e->a,depth+1,&a,line))return 0;
        for(int k=0;k<e->argc;k++)if(!eval(r,f,e->args[k],depth+1,args+k,line))return 0;
        return r243_actor_float_call(r,&a,e->receiver_native_target,e->argc,line,out);'''),
('entity_method_descriptor(g,e->name)==e->receiver_native_target&&e->argc==0)||\n             (g->stance_selected',
 'entity_method_descriptor(g,e->name)==e->receiver_native_target&&entity_method_argc_valid(e->receiver_native_target,e->argc))||\n             (g->stance_selected'))
edit(h+'g_cod1_gsc_test.c',before_line('            if(mapActors&&!gsc_session_select_r243_stance(',
'''            if(mapActors&&!gsc_session_select_r243_actor_float(gscTestSession,R243GameActorFloatHost(),error,sizeof(error))){G_Printf("[Campaign] Sentient distance selection refused: %s\\n",error);GscTestDrop();GscTestLeave();return;}
'''))
path=h+'g_cod1_actor_float.inc'
edit(path,
(block(path,'/* Pure bounded N0019','typedef struct {'),
'''/* Original distance reads a complete, current physical roster. The
 * constructor census remains an independent admission requirement. */
'''),
before_line('static int r243_actor_float_game_validate(',inc('distance.inc')),
('!ActorFloatPrivate(ref,sizeof(*ref))&&ActorFloatLease(ref,&lease);',
 '!ActorFloatPrivate(ref,sizeof(*ref))&&ActorFloatReceiver(ref,Cod1ActorFloatValidationEnemy(ref),&lease);'),
('cod1SentientByEntity[slot]!=i+1)return 0;', 'cod1SentientByEntity[slot]!=i+1||!G_Cod1PlayerLifetimeOwnsSentient(&s->owner,s->serial))return 0;'),
('ActorFloatLease(&f->seal.entity,&after)&&','ActorFloatReceiver(&f->seal.entity,f->seal.method==R243_ACTOR_FLOAT_ENEMY,&after)&&'),
('R242ExactATRBytesEqual(cod1Actors+f->lease.actorIndex,&f->actor,sizeof(f->actor))&&',
 '(after.kind==COD1_ACTOR_LEASE_PLAYER||R242ExactATRBytesEqual(cod1Actors+f->lease.actorIndex,&f->actor,sizeof(f->actor)))&&'),
('unsigned i,ownTeam,opposing,count=0,active=0;int ok=0;', 'int ok=0;'),
('!R243ActorFloatExactCallCurrent(&q,current,context)||!ActorFloatLease(&q.entity,&lease))return 0;',
'''!R243ActorFloatExactCallCurrent(&q,current,context)||
    !ActorFloatReceiver(&q.entity,q.method==R243_ACTOR_FLOAT_ENEMY,&lease)||
    !Cod1ActorFloatConsume(input,out,error,cap,current,context))return 0;'''),
('f->actor=cod1Actors[lease.actorIndex];f->body=g_entities[q.entity.slot];',
'''if(lease.kind==COD1_ACTOR_LEASE_ACTOR)f->actor=cod1Actors[lease.actorIndex];
 f->body=g_entities[q.entity.slot];'''),
('f->reply.bits=0x7fc00000u;', 'f->reply.kind=COD1_FLOAT_VALUE;f->reply.bits=0x7fc00000u;'),
(block(path,' /* No callback after this final whole36 scan.','done:r243ActorFloatGameActive='),
''' if(!ActorFloatDistance(f,&f->reply)){
  if(error&&cap)snprintf(error,cap,"GetClosestEnemySqDist requires current actor observations and entity state");
  goto done;
 }
 *out=f->reply;ok=1;
'''))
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
