from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0523')
prev=w.parent/'iteration-0522'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0522/BUILD_INPUTS.json').read_bytes())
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
 ('GSC_TURRET_CLEAR_TARGET,GSC_TURRET_STOP_USE};','GSC_TURRET_CLEAR_TARGET,GSC_TURRET_STOP_USE,\n      GSC_TURRET_MAKE_UNUSABLE,GSC_TURRET_MAKE_USABLE};'))
edit(v+'gsc_fixture.c',
 ('ENTITY_METHOD_TURRET_LAST=ENTITY_METHOD_TURRET_BASE+GSC_TURRET_STOP_USE','ENTITY_METHOD_TURRET_LAST=ENTITY_METHOD_TURRET_BASE+GSC_TURRET_MAKE_USABLE'),
 ('kind==GSC_TURRET_GET||kind==GSC_TURRET_STOP_USE;','''kind==GSC_TURRET_GET||kind==GSC_TURRET_STOP_USE||
        kind==GSC_TURRET_START_FIRING||kind==GSC_TURRET_STOP_FIRING||kind==GSC_TURRET_IS_FIRING||
        kind==GSC_TURRET_MAKE_UNUSABLE||kind==GSC_TURRET_MAKE_USABLE;'''),
 ('"cleartargetentity","stopuseturret"};','"cleartargetentity","stopuseturret","maketurretunusable","maketurretusable"};'),
 before_line('        if(g->map_turret_commands&&!map_turret_command(n+1))','        if(!g->map_turret_commands&&n+1>GSC_TURRET_STOP_USE)return -1;\n'))
declaration='int gsc_session_map_turret_take(GscSession*,const GscTurretRequest*,const GscTurretReply*,const char*,size_t,int(*)(void*),void*);'
edit(v+'gsc_session.h',before_line(declaration,'/* Program identity of the still unclaimed physical request, no permission to mutate. */\n'+declaration.replace('int gsc_session_map_turret_take','uint64_t gsc_session_map_turret_pending')+'\n'))
name=v+'gsc_session_r232_turrets.inc'
signature=block(name,'int gsc_session_map_turret_take(', '    SessionMapTurretCommand*l=activeMapTurretCommand;')
edit(name,(signature,signature.replace('int gsc_session_map_turret_take','uint64_t gsc_session_map_turret_pending')),
 ('    l->taken=1;return 1;\n}', '''    return gsc_program_identity(l->g);
}
'''+signature+'''    if(!gsc_session_map_turret_pending(s,q,out,error,cap,current,key))return 0;
    activeMapTurretCommand->taken=1;return 1;
}'''))
edit('src/game/g_cod1_turret_factory.h',before_line('#endif','''/* Pure calculation. A committed allocation is required to store the word. */
int G_Cod1TurretScriptWord(const GscTurretRequest*,uint32_t,int,uint32_t*,GscTurretReply*);
int G_Cod1TurretPlacedOwner(const GscEntityRef*);
int G_Cod1TurretFactoryOwns(const GscEntityRef*);
/* -1 only for an absent factory allocation, 0 on refusal, 1 on commit. */
int G_Cod1TurretFactoryScript(void*,const GscTurretRequest*,GscTurretReply*,char*,size_t,int(*)(void*),void*);
'''))
edit(h+'g_cod1_turret_factory.inc',before_line('#include "g_cod1_turret_factory_model.inc"',inc('factory.inc')))
name=h+'g_cod1_turret_host.inc'
edit(name,
 ('int used,modelIndex,poseTick,firingRequested,pendingStateNotify;unsigned mode;','int used,modelIndex,poseTick,pendingStateNotify;'),
 ('record.mode=3;','record.tracking.flags=0x1003u;'),
 (block(name,'/* Script setters update just','typedef struct {\n const GscTurretRequest*q;\n uint64_t epoch;'),inc('word.inc')),
 before_line(' if(!gsc_session_map_turret_take(u,q,out,error,size,current,ctx)', ''' int factory=G_Cod1TurretFactoryScript(u,q,out,error,size,current,ctx);
 if(factory>=0)return factory;
'''),
 before_line(' case GSC_TURRET_SET_MODE:case GSC_TURRET_SET_TARGET_ENTITY:case GSC_TURRET_CLEAR_TARGET:', ''' case GSC_TURRET_START_FIRING:case GSC_TURRET_STOP_FIRING:case GSC_TURRET_IS_FIRING:
 case GSC_TURRET_MAKE_UNUSABLE:case GSC_TURRET_MAKE_USABLE:
'''),
 ('if(next.mode!=0)','if((next.tracking.flags&3u)!=0)'),
 ('next.firingRequested,now,&transition','!!(next.tracking.flags&4u),now,&transition'),
 ('now,r->firingRequested,r->tracking.trackingState','now,!!(r->tracking.flags&4u),r->tracking.trackingState'))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
