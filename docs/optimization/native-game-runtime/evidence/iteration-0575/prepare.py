from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0575')
prev=w.parent/'iteration-0574'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0574/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0576' and b['source']['after']['sha256']=='5abd5a4f8268fc77fd326088e3f65c3b29f045a7a4585eb52003f1ff60aa7aad'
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
assert aggregate(before)==b['source']['after'] and len(before)==1941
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
# Record only local stages in the disposable GAME candidate. No engine call.
place=h+'g_cod1_actor_placed_init.inc'
lines=read(base/place).splitlines(True)
marks=[145,153,156,200,202,204,208,313,316,323,325,332,416,418,424,426,445,446,449,
        483,484,488,490,492,494,500,515,523,526,535,536,542,544,548,572,575,578,580,584,586,588,596,598,603]
for k in marks:
    assert lines[k-1].lstrip().startswith(('if(','for(','tree=','view=','r=','return ','a=','b=','ok=','before=','saved=','live=')),(k,lines[k-1])
    lines[k-1]=' MARK577(%d);\n'%k+lines[k-1]
lines[58]=inc('diagnostic.inc')+lines[58]
state=''.join(lines)
state=sub(state,'||!ActorMapInitialClaim(m,0))return 0;','||!(MARK577(4170),ActorMapInitialClaim(m,0)))return 0;')
state=sub(state,'(m->lookNodes?!ActorMapLookModel(&m->lease,actor):actor->dobj.present)||',
    '(m->lookNodes?!ActorMapLookModel(&m->lease,actor):actor->dobj.present)||(MARK577(4210),0)||')
state=sub(state,'    !ActorDObjSummaryValid(&a->dobj.summary,count)||','    (MARK577(3290),0)||!ActorDObjSummaryValid(&a->dobj.summary,count)||')
if b'\r\n' in (base/place).read_bytes():state=state.replace('\n','\r\n')
put(root/place,state.encode())

name=h+'g_cod1_actor_look_host.inc'
tag=block(name,'  if(input->slot<MAX_GENTITIES&&scriptModelThreads',' }\n if(!ActorLookBegin(&c,&copy,now')
assert 'ActorMapReceiverValidate(' in tag and 'return ScriptTagReadMap' in tag
validate=tag.replace('   return ScriptTagReadMap(input,runtime,now,NULL,NULL,error,cap,current,ctx);',
    '''  {
   MARK577(101);
   ok=ScriptTagReadMap(input,runtime,now,NULL,NULL,error,cap,current,ctx);
   if(!ok)LookReport577('m',&copy,error,cap);
   return ok;
  }''').replace('  return current&&now==','  MARK577(102);\n  ok=current&&now==')
validate+='  if(!ok)LookReport577(\'v\',&copy,error,cap);\n  return ok;\n'
edit(name,
 before_line('static int ActorLookValidate(',inc('report.inc')),
 (tag,validate),
 ('   return ScriptTagReadMap(&input->entity,q.runtime_identity,q.now_ms,input,out,error,cap,current,ctx);',
 '''  {
   ok=ScriptTagReadMap(&input->entity,q.runtime_identity,q.now_ms,input,out,error,cap,current,ctx);
   if(ok){
    if(q.method==GSC_ACTOR_LOOK_TAG_ORIGIN)++lookTrace577.origins;
    else ++lookTrace577.angles;
    lookTrace577.tagSlot=q.entity.slot;
   }
   return ok;
  }'''),
 ('     !MapSessionBeginLook(input,current,ctx))return 0;',"""     !MapSessionBeginLook(input,current,ctx)){
   MARK577(238);
   LookReport577('b',&q.entity,error,cap);
   return 0;
  }
  MARK577(244);"""),
 ('  if(ok){memset(out,0,sizeof(*out));out->kind=GSC_ACTOR_LOOK_RESULT_VOID;}',
 """  if(ok){
   memset(out,0,sizeof(*out));out->kind=GSC_ACTOR_LOOK_RESULT_VOID;
   ++lookTrace577.accepts;lookTrace577.last=q.entity.slot;
  }else LookReport577('i',&q.entity,error,cap);"""))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1941 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
