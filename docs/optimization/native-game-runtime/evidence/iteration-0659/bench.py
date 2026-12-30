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

assert mode=='bench'
exe=dir/'bench.exe'
args=[f for f in flags if f!='/c']+['/MP1','/I'+str(fixtures)]+includes+[str(w/'bench.c'),'/Fe'+str(exe),'/link','/LTCG','/MACHINE:X86','/DYNAMICBASE:NO','psapi.lib']
build('bench',args,[exe,dir/'bench.obj'])
record['workload']=seal(w/'bench.c')
record['flags']=group['flags']
assert not steps['bench']['warnings']
if len(sys.argv)==3:
    assert sys.argv[2]=='compile'
    write(w/'COST_BUILD.json',record)
    print('bench build PASS')
    raise SystemExit(0)
assert read(w/'COST_BUILD.json')==record
from statistics import median
lines=run(exe).splitlines()
assert len(lines)==26 and lines[0].startswith('hz ') and lines[-1].startswith('peak ')
h=int(lines[0].split()[1])
assert h>0
ws,commit=map(int,lines[-1].split()[1:])
assert ws>0 and commit>0
record['combined_peak']=dict(working_set=ws,pagefile=commit)
record['qpc_frequency']=h
rows=[]
for j,(actors,sync,rounds) in enumerate([(1,0,4011),(7,0,573),(7,1,191)]):
    expected=actors*rounds*3
    table=[]
    for i,line in enumerate(lines[1+8*j:9+8*j],1):
        a,b,c,k,side,q0,u0,z0,q1,u1,z1=map(int,line.split())
        assert (a,b,c,k,side)==(actors,sync,rounds,i,i%2)
        assert min(q0,q1,z0,z1)>0 and min(u0,u1)>=0
        table.append(dict(private_first=bool(side),qpc=[q0,q1],cpu100ns=[u0,u1],cycles=[z0,z1]))
    def stats(key,factor):
        result=[]
        for side in range(2):
            allv=[t[key][side]/factor for t in table]
            result.append(dict(low=min(allv),high=max(allv),median=median(allv),total=sum(allv)))
        return result
    paired=[t['qpc'][1]/t['qpc'][0] for t in table]
    cpu=stats('cpu100ns',10000)
    qpc=stats('qpc',h/1000)
    print(actors,sync,expected,'QPC medians',*[v['median']for v in qpc],'CPU total',*[v['total']for v in cpu],flush=True)
    rows.append(dict(actors=actors,sync=sync,rounds=rounds,calls_per_side=expected,
          bytes_per_side=[expected*132992,expected*64],allocation_request_each=66496,
          qpc_ms=qpc,thread_ms=cpu,cycles=stats('cycles',1),median_paired_wall_ratio=median(paired),
          private_lower_wall_count=sum(v<1 for v in paired),pairs=table))
record['rows']=rows
write(w/'COST.json',record)
