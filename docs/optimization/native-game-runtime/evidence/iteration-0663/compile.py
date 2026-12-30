from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0663'
previous_run=w.parent/'iteration-0658'
base=previous_run/'baseline'
pristine=base/'profile-src'
stage=w/'compile-game'
gfields=w/'game-fields'
client=w/'x71-fields'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='6927cfd6169014ab6d7ad53c81a262b08c1dcc2c'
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

def baseline():
    meta=previous(658,'baseline/profile-source.json')
    assert read(base/'profile-source.json')==meta and meta['after']['sha256']=='7d0147ce7e2e3d82a6985e30930aa7138eae6034c14489edf645600e80ff2d4b'
    pair=previous(658,'baseline/PAIR.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0660' and pair['side']=='baseline'
    assert pair['game']==previous(658,'baseline/GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair
import shutil,struct
from collections import Counter
def rsp(p,a):
    assert p.read_text('utf-16').strip()==subprocess.list2cmdline(a),p
def local(p,tree):
    d=read(p)['Data']
    names=set()
    for path in [d['Source']]+d['Includes']:
        f=Path(path).resolve()
        if f.is_relative_to(tree):names.add(f.relative_to(tree).as_posix().lower())
        else:assert 'microsoft visual studio' in path.lower() or 'windows kits' in path.lower(),path
    return Path(d['Source']).relative_to(tree).as_posix().lower(),names

def toolchain():
    cl=Path(shutil.which('cl.exe'))
    binaries=[cl,Path(shutil.which('link.exe')),cl.parent/'c1.dll',cl.parent/'c2.dll',cl.parent/'mspdbcore.dll']
    libpaths=[Path(p)for p in os.environ['LIB'].split(';') if p]
    libs=['winmm.lib','libcmt.lib','libvcruntime.lib','libucrt.lib','kernel32.lib','oldnames.lib']
    for lib in libs:binaries.append(next(p/lib for p in libpaths if (p/lib).is_file()))
    return dict(vctools=os.environ['VCToolsVersion'],sdk=os.environ['WindowsSDKVersion'].strip('\\'),files={f.name:seal(f)for f in binaries})
chain=toolchain()
def step(directory,label,tool,args,stamp,extra):
    directory.mkdir(parents=True,exist_ok=True)
    rp=directory/(label+'.rsp')
    log=directory/(label+'.log')
    leaf=directory/(label+'.receipt.json')
    expected=[rp,log]+extra
    expected_map=lambda:{p.name:seal(p)for p in expected if p.is_file()}
    pre=dict(argv=aggregate(args),tool=tool,toolchain=aggregate(chain),data=stamp)
    if leaf.exists():
        r=read(leaf)
        assert r['inputs']==pre and r['exit_code']==0 and r['outputs']==expected_map()
        assert len(expected_map())==len(expected)
        rsp(rp,args)
        print('reused',label,flush=True)
        return r
    assert not any(p.exists()for p in expected)
    write(directory/(label+'.request.json'),pre)
    put(rp,b'\xff\xfe'+subprocess.list2cmdline(args).encode('utf-16-le'))
    with log.open('xb') as f:
        print(tool,label,flush=True)
        result=subprocess.run([tool,'@'+str(rp)],cwd=directory,stdout=f,stderr=subprocess.STDOUT)
    receipt=dict(inputs=pre,exit_code=result.returncode,outputs=expected_map())
    write(leaf,receipt)
    assert result.returncode==0 and len(receipt['outputs'])==len(expected),receipt
    rsp(rp,args)
    return receipt
def warnings(data):
    return Counter((Path(a.decode()).name,code.decode())for line in data.splitlines()
         for a,code in re.findall(rb'^(.+?)\([0-9]+\): warning (C\d+):',line))
def exports(b):
    def u(p):return struct.unpack_from('<I',b,p)[0]
    def h(p):return struct.unpack_from('<H',b,p)[0]
    pe=u(0x3c)
    assert b[pe:pe+4]==b'PE\0\0' and h(pe+4)==0x14c and h(pe+24)==0x10b
    start=pe+24+h(pe+20)
    def off(v):
        q,=[p for p in range(start,start+h(pe+6)*40,40)if u(p+12)<=v<u(p+12)+u(p+16)]
        return v-u(q+12)+u(q+20)
    d=off(u(pe+24+96))
    n=u(d+24)
    assert n==u(d+20)==2
    table=off(u(d+32))
    return sorted(b[off(u(table+i*4)):].split(b'\0',1)[0].decode()for i in range(n))
check_base()
meta,pair=baseline()
assert aggregate(chain)==previous(661,'BUILD_INPUTS.json')['toolchain']
assert os.environ.get('VSCMD_ARG_TGT_ARCH')=='x86'
info=read(w/'profile-source.json')
plan=read(w/'BASE.json')
aux=read(w/'WORKERS.json')
assert seal(w/'BASE.json')==aux['base'] and seal(w/'WORKERS.json')==info['workers']
assert info['after']['sha256']=='fc5334b39f0eba02b424d407ffb34632417530b249e82291213b15dd67da06cb' and info['before']==plan['base']==meta['after']
assert info['parent']==plan['parent']==parent
def healthy(raw):
    for k in (b'C4013',b'C4098',b'C4477',b'C4312',b'C4047',b'error C',b'error LNK',b'error D',b'warning LNK',b'warning D',b'fatal error'):
        assert k not in raw,k
def changed(product):
    assert seal(product)!=pair['artifacts'][product.name]
    data=product.read_bytes()
    assert exports(data)==['dllEntry','vmMain']
    return data
def game():
    material=read(w/'base-local.json')
    graph=read(w/'affected.json')
    merged=read(w/'game-inputs.json')
    assert aggregate(merged)==info['game']['inputs'] and len(merged)==1118
    touched=set().union(*(set(x)for x in graph.values()))
    before=scan(stage)
    assert before=={k:merged[k]for k in touched} and aggregate(before)==info['short_set']
    assert len(before)==515
    peers=material['objects']
    old={k:root/f['path']for k,f in peers.items()}
    stamps={k:seal(f)for k,f in old.items()}
    assert aggregate(stamps)==plan['objects'] and set(old)==set(plan['order'])
    flags=material['compiler']
    assert flags[-2:]==['/MP2','/sourceDependencies'] and '/GL' in flags
    assert '/I'+str(stage/'src/game') in flags
    directory=gfields/'obj/game'
    deps=directory/'dependencies'
    deps.mkdir(parents=True,exist_ok=True)
    product=gfields/'bin/qagamex86.dll'
    product.parent.mkdir(exist_ok=True)
    selected={}
    rebuilt={}
    total=Counter()
    for label,key in plan['targets'].items():
        obj=Path(key).stem+'.obj'
        prior=old[obj].parent
        assert (prior/(label+'.rsp')).read_text('utf16').split('/I')[0]==subprocess.list2cmdline(flags).split('/I')[0]
        args=flags+[str(deps),str(stage/key)]
        dep=deps/(Path(key).name+'.json')
        destination=directory/obj
        stamp=aggregate({k:merged[k]for k in graph[key]})
        r=step(directory,label,'cl.exe',args,stamp,[destination,dep])
        q,attached=local(dep,stage)
        assert q==key and sorted(attached)==graph[key],(key,sorted(attached^set(graph[key])))
        raw=(directory/(label+'.log')).read_bytes()
        healthy(raw)
        sites=warnings(raw)
        oldlog=(prior/(label+'.log')).read_bytes()
        assert sites==warnings(oldlog),(sites,warnings(oldlog))
        assert raw.count(b'warning C')==sum(sites.values())
        counts=Counter()
        for (_,code),n in sites.items():counts[code]+=n
        total.update(counts)
        rebuilt[obj]=destination
        selected[key]=dict(step=r,files=len(attached),warnings=dict(counts),changed=sorted(attached&info['changes'].keys()))
        assert selected[key]['changed']
        print('accepted',label,len(attached),'warnings',dict(counts),flush=True)
    assert scan(stage)==before and len(rebuilt)==3
    assert {q.name for q in deps.glob('*.json')}=={Path(k).name+'.json'for k in graph}
    assert set(selected)==set(info['compiled'])
    defpath=pristine/'src/game/game.def'
    flags=[]
    for f in material['link']:
        if f.endswith('.obj'):flags.append(str(rebuilt.get(Path(f).name,Path(f))))
        elif f.startswith('/OUT:'):flags.append('/OUT:'+str(product))
        else:flags.append(f)
    assert '/DEF:'+str(defpath) in flags and flags[-1]=='/OUT:'+str(product)
    assert [Path(f).name for f in flags if f.endswith('.obj')]==plan['order']
    assert sum(a!=b for a,b in zip(flags,material['link'],strict=True))==4
    keep={k:v for k,v in stamps.items() if k not in rebuilt}
    assert len(keep)==57
    assert {k:seal(old[k])for k in keep}==keep
    stamp=dict(objects=aggregate({k:seal(f)for k,f in (old|rebuilt).items()}),definition=seal(defpath))
    r=step(directory,'link','link.exe',flags,stamp,[product,product.with_suffix('.exp'),product.with_suffix('.lib')])
    healthy((directory/'link.log').read_bytes())
    raw=changed(product)
    for k in ('A27','A28S','A29','A30G','A34','A38S','A40','A42','A43','A46','A52','A54','A64','A76'):
        assert ('['+k+']').encode() in raw,k
    assert b'[A06 G]' not in raw
    report=dict(experiment='E0665',source=info,compiled=selected,rebuilt={k:seal(p)for k,p in rebuilt.items()},
        abi=[86,61],protocol=61,local_inputs=len(merged),revision_aware_inputs=aggregate(merged),
        compiled_warnings=dict(total),toolchain=aggregate(chain),link=r,dll=seal(product),exports=exports(raw),
        linked_old_objects=len(keep),reused=aggregate(keep),prior=pair['artifacts'][product.name],defines={})
    write(w/'GAME.json',report)
    write(w/'reused.json',keep)
    print(product.name,seal(product),dict(total),flush=True)
def cgame(kit):
    kit=kit.resolve()
    data=read(client/'manifest.json')
    assert data==read(w/'x79/manifest.json')
    assert scan(client/'inputs')==data['inputs'] and aggregate(data['inputs'])==info['client']
    assert info['client']['sha256']=='3f980dbf955f7cdf8ca0d170d74c9cefc65f40512ab5abc4a4aa5f25b4ad725a'
    rm=client/'obj'
    args={k:(client/(k+'.rsp')).read_text('utf16').split()for k in ('cl','link')}
    for k,v in args.items():
        rsp(client/(k+'.rsp'),v)
        assert v==[s.replace(str(kit),str(client))for s in (kit/(k+'.rsp')).read_text('utf16').split()]
    before={Path(f).name:Path(f)for f in args['link'] if f.endswith('.obj')}
    assert list(before)==aux['order']==data['objects']
    old={k:seal(f)for k,f in before.items()if k!='cg_ents.obj'}
    assert len(old)==32
    for k,h in old.items():assert dict(origin=aux['reuse'][k]['origin'],**h)==aux['reuse'][k]
    defpath,=[Path(s[5:])for s in args['link']if s.startswith('/DEF:')]
    assert seal(defpath)==aux['cgame_def']
    target=rm/'cg_ents.obj'
    assert before[target.name]==target
    result=step(rm,'compile','cl.exe',args['cl'],info['client'],[target,rm/'cg_ents.json'])
    raw=(rm/'compile.log').read_bytes()
    healthy(raw)
    assert not warnings(raw) and b'warning C' not in raw
    subprocess.run([sys.executable,'-I','-B',w/'x79/stage.py',previous_run,kit,w.parent/'iteration-0656',client,'--check-deps'],check=True)
    lib=client/'bin/cgame.lib'
    product=client/'bin/cgamex86.dll'
    stamp=dict(objects=aggregate({k:seal(f)for k,f in before.items()}),definition=seal(defpath))
    link=step(rm,'link','link.exe',args['link'],stamp,[product,lib,lib.with_suffix('.exp')])
    healthy((rm/'link.log').read_bytes())
    raw=changed(product)
    for k in ('A28C','A38C','X71'):assert ('['+k+']').encode()in raw,k
    write(w/'CGAME.json',dict(experiment='E0665',source=info['client'],changes=info['client_delta'],prior=pair['artifacts'][product.name],
        local=100,foreign=145,foreign_digest=data['source']['foreign_sha'],unit='src/cgame/cg_ents.c',step=result,
        reused=aggregate(old),linked_old_objects=len(old),compiled_warnings={},toolchain=aggregate(chain),link=link,
        protocol=61,abi=[86,61],dll=seal(product),exports=exports(raw)))
    print(product.name,seal(product))
if sys.argv[1:] == ['game']:game()
elif len(sys.argv)==3 and sys.argv[1]=='cgame':cgame(Path(sys.argv[2]))
else:raise ValueError('game or cgame with A38 set')