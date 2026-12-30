from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0516')
prev=w.parent/'iteration-0515'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0515/BUILD_INPUTS.json').read_bytes())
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
vmp=v+'stance-vm.inc'
sp=v+'stance-session.inc'
gp=h+'g_cod1_r243_stance.inc'
edit(v+'stance-profile.h',
 ('WORK-only exact1string receiver predicate.','Actor stance query consumes argument zero.'),
 ('int now;uint32_t bit,writeMask;char stance[8];','int now;uint32_t bit;uint8_t writeCount,codes[16];'),
 ('int R243StanceSessionHostTimeCurrent(const R243StanceRequest*,int);',inc('api.inc').strip()))
edit(vmp,
 (block(vmp,' uint32_t mask=0;',' if(r243StanceActive||r->stance_busy'),inc('params.inc')),
 (block(vmp,' if(args[0].kind',' if(r243StanceCallNonce'), ''),
 ('memset(&c,0,sizeof(c));c.id.r=r;', 'c.id.r=r;'),
 ('c.q.now=c.id.now;c.q.bit=bit;c.q.writeMask=mask;memcpy(c.q.stance,args[0].str,(size_t)(end-args[0].str));','c.q.now=c.id.now;'),
 ('"isStanceAllowed native provider refused: %s",','"%s native provider refused: %s",write?"allowedStances":"isStanceAllowed",'))
edit(sp,
 ('char error[384];} R243StanceSessionFrame;', 'char error[384];int delivering,taken,checking;} R243StanceSessionFrame;'),
 (block(sp,' /* Preserve the genuine VM',' accepted=f.seal.provider.query'), ' f.delivering=1;\n'),
 ('current,context);f.error[sizeof(f.error)-1]=0;', 'current,context);f.delivering=0;f.error[sizeof(f.error)-1]=0;'),
 (block(sp,'int R243StanceSessionHostTimeCurrent','static int r243_stance_runtime_bind'),inc('session.inc')),
 ('puts("R243 STANCE_SESSION_BOUND selectedTypedActorPredicate1 nativePathOwnerNotInferred1 liveCourseProfile1");return 1;', 'return 1;'))
edit(v+'stance-descriptor.inc', ('argc!=1||!args','argc<1||argc>MAX_PARAMS||!args'))
fc=v+'gsc_fixture.c'
edit(fc,
 ('    if(descriptor==R243_STANCE_METHOD||descriptor==R243_ANIMTIME_METHOD)return 1;\n    if(entity_normal_method(descriptor))return descriptor==GSC_ENTITY_NORMAL_STOP?', '    if(descriptor==R243_ANIMTIME_METHOD)return 1;\n    if(entity_normal_method(descriptor))return descriptor==GSC_ENTITY_NORMAL_STOP?'),
 ('if(descriptor==COD1_ALLOWED_STANCES_METHOD)return argc>=1', 'if(descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD)return argc>=1'),
 (before_line('    if(actor_method_kind(descriptor))return -1;', '    if(descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD)return -1;\n')),
 ('if(!r->stance_enabled||e->module[0]||e->argc!=1||','int k;if(!r->stance_enabled||e->module[0]||!entity_method_argc_valid(R243_STANCE_METHOD,e->argc)||'),
 ('if(!eval(r,f,e->a,depth+1,&a,line)||!eval(r,f,e->args[0],depth+1,args,line))return 0;return r243_stance_call(r,&a,args,1,line,out);',
  'if(!eval(r,f,e->a,depth+1,&a,line))return 0;\n        for(k=0;k<e->argc;k++)if(!eval(r,f,e->args[k],depth+1,args+k,line))return 0;\n        return r243_stance_call(r,&a,args,e->argc,line,out);'),
 ('(entity_normal_method(descriptor)||descriptor==502 ||','(descriptor==COD1_ALLOWED_STANCES_METHOD||descriptor==R243_STANCE_METHOD||entity_normal_method(descriptor)||descriptor==502 ||'),
 ('entity_method_descriptor(g,e->name)==R243_STANCE_METHOD&&e->argc==1)', 'entity_method_descriptor(g,e->name)==R243_STANCE_METHOD&&entity_method_argc_valid(R243_STANCE_METHOD,e->argc))'),
 ('isStanceAllowed requires one stance string",e->line','isStanceAllowed requires a stance string at index zero",e->line'),
 ('isStanceAllowed requires one stance string",i->line','isStanceAllowed requires a stance string at index zero",i->line'))
edit(h+'g_cod1_gsc_test.c',before_line('            if(mapActors&&!GscMapSelectActorDrop(', '            if(mapActors&&!gsc_session_select_r243_stance(gscTestSession,R243GameStanceHost(),error,sizeof(error))){G_Printf("[Campaign] Actor stance selection refused: %s\\n",error);GscTestDrop();GscTestLeave();return;}\n'))
edit(gp, (block(gp,'typedef struct {','static R243StanceGameFrame*'),inc('frame.inc')),
 (read(base/gp)[read(base/gp).index('static int r243_stance_game_scope'):], inc('actor.inc')))
edit('src/game/g_cod1_node_graph_stage.inc',before_line('/* Consume an authored class-2 reference',inc('graph.inc')))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==8,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
