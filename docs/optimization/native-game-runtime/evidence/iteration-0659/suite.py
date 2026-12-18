"""E0661. Native build selection and bounded differential checks on the final headers."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0659'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='3783b4f67fa11f67f9269726a6442b6203378b70'
original='136ba3d3267c61b9bd5e00014de171c0ce730218'
host='src/game/gsc_host/g_cod1_entity_host.c'
aim,weight='src/game/gsc_host/g_cod1_actor_aim_at_pos.inc','src/qcommon/cod1_actor_aim_weight14.h'
test='tools/tests/xanim_commands_test.c'
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
def rsp(p,a):
    assert p.read_text('utf-16').strip()==subprocess.list2cmdline(a),p
def local(p,tree):
    d=read(p)['Data']
    names=set()
    sdk={}
    for path in [d['Source']]+d['Includes']:
        f=Path(path).resolve(strict=True)
        if f.is_relative_to(tree):names.add(f.relative_to(tree).as_posix().lower())
        else:
            assert 'microsoft visual studio' in path.lower() or 'windows kits' in path.lower(),path
            sdk[f.as_posix().lower()]=seal(f)
    return Path(d['Source']).relative_to(tree).as_posix().lower(),names,sdk
def recipe(group,tree,deps,names):
    flags=['/I'+str(tree/f[2:]) if f.startswith('/I') else f for f in group['flags']]
    return flags+['/MP2','/sourceDependencies',str(deps)]+[str(tree/k) for k in names]
target=read(root/'tools/windows-x86.json')['game']
aliases=read(root/'tools/windows-headers.json')
def toolchain():
    cl=Path(shutil.which('cl.exe'))
    binaries=[cl,Path(shutil.which('link.exe')),cl.parent/'c1.dll',cl.parent/'c2.dll',cl.parent/'mspdbcore.dll']
    libpaths=[Path(p)for p in os.environ['LIB'].split(';') if p]
    libs=['winmm.lib','libcmt.lib','libvcruntime.lib','libucrt.lib','kernel32.lib','oldnames.lib']
    for lib in libs:binaries.append(next(p/lib for p in libpaths if (p/lib).is_file()))
    return dict(vctools=os.environ['VCToolsVersion'],sdk=os.environ['WindowsSDKVersion'].strip('\\'),files={f.name:seal(f)for f in binaries})
tools=toolchain()
def step(directory,label,tool,args,stamp,extra):
    directory.mkdir(parents=True,exist_ok=True)
    rp=directory/(label+'.rsp')
    log=directory/(label+'.log')
    leaf=directory/(label+'.receipt.json')
    expected=[rp,log]+extra
    expected_map=lambda:{p.name:seal(p)for p in expected if p.is_file()}
    pre=dict(argv=aggregate(args),tool=tool,toolchain=aggregate(tools),data=stamp)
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

assert os.environ.get('VSCMD_ARG_TGT_ARCH')=='x86'
assert not any(os.environ.get(k) for k in ('CL','_CL_','LINK','_LINK_'))
assert read(w/'CONTROL.json')['toolchain']==tools
src=w/'ordinary-src'
cfg=read(w/'CHANGE.json')
testsrc=src/'tools/tests'
fixtures=w/'fixtures'
assert {p.name:seal(p)for p in fixtures.iterdir()}==cfg['fixtures']
assert aggregate({p.relative_to(src).as_posix():seal(p)for p in src.rglob('*')if p.is_file()})==cfg['stage']
assert cfg['src_tree']==read(w/'GAME.json')['src_tree']
group=target['compile'][1]
flags=[f for f in group['flags'] if not f.startswith('/I')]
includes=['/I'+str(src),'/I'+str(src/'src/qcommon'),'/I'+str(src/'src/game')]
mode=sys.argv[1]
assert mode in ('selector','xanim','private','asan','bench')
dir=w/'component'/mode
dir.mkdir(parents=True,exist_ok=True)
steps={}
def build(label,args,artifacts):
    stamp=dict(stage=cfg['stage'],fixtures=aggregate(cfg['fixtures']))
    leaf=step(dir,label,'cl.exe',args,stamp,artifacts)
    data=(dir/(label+'.log')).read_bytes()
    assert not any(t in data for t in (b'C4013',b'error C',b'error LNK',b'warning LNK',b'error D'))
    steps[label]=dict(receipt=leaf,warnings=[x.decode() for x in re.findall(rb'warning ([CD]\d+):',data)])
def run(exe):
    label=exe.stem
    log=dir/(label+'-run.log')
    f=dir/(label+'-run.json')
    env=dict(os.environ)
    env['ASAN_OPTIONS']='halt_on_error=1:detect_leaks=0'
    stamp=dict(exe=seal(exe),mode=mode)
    if mode=='asan':
        stamp['runtime']=seal(Path(shutil.which('cl.exe')).parent/'clang_rt.asan_dynamic-i386.dll')
    if f.exists():
        r=read(f)
        assert r['inputs']==stamp and r['output']==seal(log)
    else:
        write(dir/(label+'-run.request.json'),stamp)
        with log.open('xb') as out:
            p=subprocess.run([exe],cwd=dir,stdout=out,stderr=subprocess.STDOUT,env=env,timeout=120)
        r=dict(inputs=stamp,exit_code=p.returncode,output=seal(log))
        write(f,r)
    steps[label+'-run']=r
    data=log.read_bytes()
    print(label,r['exit_code'],data[:170],flush=True)
    assert r['exit_code']==0 and b'AddressSanitizer' not in data and b'failed' not in data
    return lf(data).decode('utf-8')
def owner(name):
    exe=dir/(name+'.exe')
    args=[f for f in flags if f!='/c' and not(name=='kernel' and f=='/DNDEBUG')]
    if mode=='asan':
        args.remove('/GL')
        args+=['/fsanitize=address','/Z7']
    args+=['/MP1']+includes+[str(fixtures/(name+'.c')),'/Fe'+str(exe),'/link','/MACHINE:X86','/DYNAMICBASE:NO','/STACK:8388608','/INCREMENTAL:NO']
    if mode!='asan':args+=['/LTCG']
    build(name,args,[exe,dir/(name+'.obj')])
    return run(exe)
record=dict(consumer=cfg['owner'],src_tree=cfg['src_tree'],mode=mode,steps=steps)
if mode=='selector':
    observed={}
    for name,path,flags_used in [
        ('host',src/host,flags+['/I'+str(src/'src/game')]),
        ('reference',src/test,['/nologo','/std:c11','/fp:precise','/I'+str(src/'src/qcommon')]),
        ('reference-game-flags',src/test,flags+['/I'+str(src/'src/qcommon')])]:
        out=dir/(name+'.i')
        build(name,flags_used+['/P','/Fi'+str(out),str(path)],[out])
        data=re.sub(rb'(?m)^#.*$',b'',out.read_bytes())
        data=b''.join(data.split())
        start=b'staticintC1AAW14_SetWeightInner('
        assert data.count(start)==1
        body=data.split(start)[1].split(b'staticintC1AAW14_SetWeight(')[0]
        private=b'*scratch,*stage=n;' in body
        assert private==(name=='host')
        if private:
            assert b'memcpy(n+target,scratch,sizeof(*scratch))' in body
            assert b'memcpy(n,stage,count*sizeof(*n))' not in body
            assert data.count(b'C1AAW14_SetWeight(')==3
        else:
            assert b'scratch' not in body and b'memcpy(n,stage,count*sizeof(*n))' in body
            assert data.count(b'C1AAW14_SetWeight(')==2
        observed[name]=dict(private=private,body=pin(body))
    assert observed['reference']==observed['reference-game-flags']
    record['observed']=observed
elif mode=='xanim':
    runner=(testsrc/'run_xanim_commands_test.py').read_text('utf-8')
    # Preserve the extraction of the real generic, locomotion and predicate bodies.
    import textwrap
    part=runner[runner.index('        source = (ROOT'):runner.index('        exe = build(directory,')]
    exec(compile(textwrap.dedent(part),'run_xanim_commands_test.py','exec'),dict(ROOT=src,directory=dir))
    outputs={}
    for stem in ('xanim_commands_test','xanim_game_command_test'):
        exe=dir/(stem+'.exe')
        args=['/nologo','/O2','/std:c11','/fp:precise','/D_CRT_SECURE_NO_WARNINGS','/I'+str(dir),
              '/I'+str(src/'src/qcommon'),str(testsrc/(stem+'.c')),'/Fe'+str(exe),'/link','/STACK:8388608']
        build(stem,args,[exe,dir/(stem+'.obj')])
        outputs[stem]=run(exe)
    assert 'sparse materialization' in outputs['xanim_commands_test']
    assert 'live read view unchanged' in outputs['xanim_game_command_test']
    record['results']=outputs
elif mode in ('private','asan'):
    own=owner('owner')
    assert own.startswith('cases=532 commits=24 refusals=484 synthetic_epoch_only=24 block=')
    record['transaction']=own.strip()
    if mode=='private':
        body=owner('kernel').splitlines()
        assert len(body)==9 and body[0].startswith('pairs=682 passes=286 denials=396 batches=12 hz=')
        record['kernel']=body[0]
        record['instrumented_pairs']=[list(map(int,l.split())) for l in body[1:]]
        assert all(len(v)==2 and min(v)>0 for v in record['instrumented_pairs'])
else:raise ValueError(mode)
write(w/(mode.upper()+'.json'),record)
print(mode,'PASS',len(steps),flush=True)
