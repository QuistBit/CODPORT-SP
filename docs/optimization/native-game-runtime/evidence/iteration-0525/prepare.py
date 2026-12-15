from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0525')
prev=w.parent/'iteration-0524'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0524/BUILD_INPUTS.json').read_bytes())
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
 ('GSC_TURRET_MAKE_UNUSABLE,GSC_TURRET_MAKE_USABLE};',
  'GSC_TURRET_MAKE_UNUSABLE,GSC_TURRET_MAKE_USABLE,GSC_TURRET_SET_TEAM};'),
 ('GscEntityRef entity,argument;char mode[32];} GscTurretRequest;',
  '''GscEntityRef entity,argument;
      /* Discriminated by kind. Zero is an unknown label, never a team store. */
      union {char mode[32];int team;};} GscTurretRequest;'''))
edit(v+'gsc_fixture.c',
 ('ENTITY_METHOD_TURRET_LAST=ENTITY_METHOD_TURRET_BASE+GSC_TURRET_MAKE_USABLE',
  'ENTITY_METHOD_TURRET_LAST=ENTITY_METHOD_TURRET_BASE+GSC_TURRET_SET_TEAM'),
 ('kind==GSC_TURRET_MAKE_UNUSABLE||kind==GSC_TURRET_MAKE_USABLE;',
  'kind==GSC_TURRET_MAKE_UNUSABLE||kind==GSC_TURRET_MAKE_USABLE||kind==GSC_TURRET_SET_TEAM;'),
 ('"maketurretunusable","maketurretusable"};', '"maketurretunusable","maketurretusable","setturretteam"};'),
 ('int turret=turret_method_kind(descriptor);if(turret)return turret==GSC_TURRET_SET_MODE',
  '''int turret=turret_method_kind(descriptor);
    /* GAME 33680 asks for parameter 0 only when this instruction runs. */
    if(turret==GSC_TURRET_SET_TEAM)return -1;
    if(turret)return turret==GSC_TURRET_SET_MODE'''),
 before_line('    if(map_turret_command(turret_method_kind(descriptor))||turret_method_kind(descriptor)==GSC_TURRET_SHOOT)return argc>=',
             '    if(turret_method_kind(descriptor)==GSC_TURRET_SET_TEAM)return argc>=0&&argc<=MAX_PARAMS;\n'))
edit(v+'gsc_vm_r232_turrets.inc',
 ('    if(kind==GSC_TURRET_SET_MODE) {',
  '''    if(kind==GSC_TURRET_SET_TEAM) {
        /* Native GetString(0) precedes +114. Digits and formatted vectors
         * cannot equal either accepted label. Unknown text is rejected by
         * the owner after it has validated the receiver. */
        if(!argc||(args[0].kind!=V_STRING&&args[0].kind!=V_NUMBER&&args[0].kind!=V_VECTOR)||
           (args[0].kind==V_STRING&&!memchr(args[0].str,0,sizeof(args[0].str))))
            return rfail(r,line,"setTurretTeam requires a string argument");
        if(args[0].kind==V_STRING)
            request.team=control_field_equal(args[0].str,"axis")?1:control_field_equal(args[0].str,"allies")?2:0;
    } else if(kind==GSC_TURRET_SET_MODE) {'''))
edit('src/game/g_cod1_turret_factory.h',
 ('uint32_t,int,uint32_t*,GscTurretReply*);', 'uint32_t,int,uint32_t*,GscTurretReply*,char*,size_t);'))
edit(h+'g_cod1_turret_host.inc',
 ('c1tpWorldFlash_t flash;unsigned nativeContents;\n} C1TRecord;', 'c1tpWorldFlash_t flash;unsigned nativeContents;int team;\n} C1TRecord;'),
 ('uint32_t*next,GscTurretReply*out){', 'uint32_t*next,GscTurretReply*out,char*error,size_t cap){'),
 ('record.tracking.flags=0x1003u;record.nativeContents=', 'record.tracking.flags=0x1003u;record.team=3;record.nativeContents='),
 before_line(' case GSC_TURRET_START_FIRING:flags|=4u;break;', ''' case GSC_TURRET_SET_TEAM:
  /* The selected word is +7C in this case. It never replaces +8 or
   * the occupant's Sentient team. The reader advances +78 separately. */
  if(q->team!=1&&q->team!=2){
   if(error&&cap)snprintf(error,cap,"unknown team, should be 'axis' or 'allies'");
   return 0;
  }
  *next=(uint32_t)q->team;*out=reply;return 1;
'''),
 ('int state,model;\n} C1TScriptView;', 'int state,model,team;\n} C1TScriptView;'),
 ('v->state=r->tracking.trackingState;v->flags=r->tracking.flags;', 'v->state=r->tracking.trackingState;v->flags=r->tracking.flags;v->team=r->team;'),
 ('GscEntityRef cleared={0};uint32_t flags=0;', 'GscEntityRef cleared={0};uint32_t word=0;'),
 ('G_Cod1TurretScriptWord(&q,before.flags,before.state,&flags,&reply)', 'G_Cod1TurretScriptWord(&q,before.flags,before.state,&word,&reply,error,size)'),
 (' else if(q.kind!=GSC_TURRET_IS_FIRING)r->tracking.flags=flags;',
  ''' else if(q.kind==GSC_TURRET_SET_TEAM)r->team=(int)word;
 else if(q.kind!=GSC_TURRET_IS_FIRING)r->tracking.flags=word;'''),
 (' case GSC_TURRET_MAKE_UNUSABLE:case GSC_TURRET_MAKE_USABLE:', ' case GSC_TURRET_MAKE_UNUSABLE:case GSC_TURRET_MAKE_USABLE:case GSC_TURRET_SET_TEAM:'))
edit(h+'g_cod1_turret_factory.inc',
 ('ok=0,state;\n uint32_t before,flags;', 'ok=0,state,team;\n uint32_t before,word;'),
 ('state=r->record.state;before=(uint32_t)r->record.flags;', 'state=r->record.state;team=r->record.team;before=(uint32_t)r->record.flags;'),
 ('G_Cod1TurretScriptWord(&q,before,state,&flags,&reply)', 'G_Cod1TurretScriptWord(&q,before,state,&word,&reply,error,size)'),
 ('r->record.state!=state||(uint32_t)r->record.flags!=before)goto done;', 'r->record.state!=state||r->record.team!=team||(uint32_t)r->record.flags!=before)goto done;'),
 (' if(q.kind!=GSC_TURRET_IS_FIRING)r->record.flags=(int32_t)flags;', ''' if(q.kind==GSC_TURRET_SET_TEAM)r->record.team=(int32_t)word;
 else if(q.kind!=GSC_TURRET_IS_FIRING)r->record.flags=(int32_t)word;'''))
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
