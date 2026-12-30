from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0662'
base=w.parent/'iteration-0657'
pristine=base/'candidate-src'
stage=w/'candidate-src'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='f8d9b19797d97bb1bfe781534aa82006f28d86dc'
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def old(n,f):
    p=ev/f'iteration-{n:04d}'
    b=lf((p/f).read_bytes())
    assert pin(b)==read(p/'MANIFEST.json')['files'][f],f
    return b
def previous(n,f):return json.loads(old(n,f))
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def write(p,m):put(p,(json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():seal(p)for p in (folder/'src').rglob('*') if p.is_file()}
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def confirmed():
    meta=previous(657,'source.json')
    assert read(base/'source.json')==meta and meta['after']['sha256']=='d2d0c8b59b33f7e9411f63bffa87b0c249a6ef9cbf80b46ec490dd4b57b74741'
    pair=previous(657,'BUILD_INPUTS.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0659'
    assert pair['game']==previous(657,'GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair

# Both producers write the engine entity number to each M67 event.
case=read(w/'TRANSFER.json')
assert seal(w/'TRANSFER.json')==read(w/'PAIR.json')['transfer']
gm=read(w/'game-inputs.json')
assert aggregate(gm)==read(w/'GAME.json')['revision_aware_inputs']
for unit,group in [('bg_pmove.c',0),('gsc_host/g_cod1_entity_host.c',1)]:
    path=w/f'compile-{group}/src/game'
    deps=read(w/'game-fields/obj/game/dependencies'/(Path(unit).name+'.json'))['Data']
    assert Path(deps['Source']).resolve()==(path/unit).resolve()
    assert (path/'q_shared.h').resolve() in [Path(x).resolve() for x in deps['Includes']]
    assert seal(path/'q_shared.h')==gm['src/game/q_shared.h']
    q=(path/'q_shared.h').read_text(encoding='latin1')
    for key,p in [('GENTITYNUM_BITS','10'),('MAX_GENTITIES','( 1 << GENTITYNUM_BITS )'),
                  ('ENTITYNUM_WORLD','( MAX_GENTITIES - 2 )'),('ENTITYNUM_NONE','( MAX_GENTITIES - 1 )')]:
        assert re.findall('^#define +'+key+' +(.+)$',q,re.M)[0].split('//')[0].strip()==p,key
def unit(key):
    b=(w/'overlay'/key).read_bytes()
    assert pin(b)['sha256']==case['game_overlay'][key]
    return b.decode()
assert 'if ( entityNum == ENTITYNUM_WORLD )' in unit('bg_pmove.c')
assert 'if(entity==2046 || m->touch_count>=32) return;' in unit('cod_step.c')
bridge=unit('bg_cod1_step.h')
assert 'n == 2046 ? ENTITYNUM_WORLD : n == 2047 ? ENTITYNUM_NONE : n' in bridge
assert 'n == ENTITYNUM_WORLD ? 2046 : n == ENTITYNUM_NONE ? 2047 : n' in bridge
assert 'M67New(21,entity==2046?ENTITYNUM_WORLD:(entity==2047?ENTITYNUM_NONE:entity),old)' in unit('gsc_host/g_cod1_actor_registry.inc')
decoder=w/'pm-reader'
inputs={}
for name in ['motion-m67/'+s for s in ('stage.py','observe.inc','receipt.json','check.py')]+[
        'motion-m70/geometry.py','motion-m72/contacts.py','motion-m76/visit.py','motion-m77/touch.py','motion-m81/verify.py']:
    b=lf((work/name).read_bytes())
    assert pin(b)==case['worker_inputs'][name],name
    s=b.decode()
    if name.startswith('motion-m67/') and not name.endswith('check.py'):
        put(decoder/name,b)
        continue
    if inputs:
        assert s.count(old_sha)==1
        s=s.replace(old_sha,new_sha)
    count={67:2,72:1,77:1,81:2}.get(int(name[8:10]),0)
    assert s.count('2046')==count and s.count('2047')==int('verify.py' in name)
    # Touch lists filter only WORLD. NONE cannot be silently ignored.
    s=s.replace('2046','1022').replace('2047','1023')
    if name.endswith('check.py'):
        key="        require(0<=n<=32"
        assert s.count(key)==1
        s=s.replace(key,"        require(-1<=slot<=1023,'PM id')\n        require(slot not in (-1,1022,1023) or d['e'][1:]==[0]*4,'PM sentinel')\n"+key)
    old_sha=pin(b)['sha256']
    new_sha=pin(s.encode())['sha256']
    inputs[name]=dict(old=old_sha,new=new_sha,world_constants=count)
    put(decoder/name,s.encode())
write(w/'NUMBERING.json',dict(before='cod_move',internal=[2046,2047],printed=[1022,1023],
    game_header=gm['src/game/q_shared.h'],pinned_readers=inputs,production_change=False))
print('PM readers',len(inputs),new_sha)
