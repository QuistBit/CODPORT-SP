from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0665'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='fec10e0ab8d566401efcc79c91af0cceeef19648'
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


prev=w.parent/'iteration-0664'
prior_ev=ev/'iteration-0664'
active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
game_hash='7917dfa1c225fb0d071ccf9ce3a00e03967b2b71fa69ad75e85907ff55399060'
where=Path(__file__).resolve().parent
trial='e0667-training-bound'
cg=w.parent/'iteration-0335/weapon-observer-cgame'
cgo=cg/'obj/cgame'
cgs=cg/'obj/inputs'
inc='src/cgame/cg_e0330_route.inc'
unit='src/cgame/cg_view.c'
definition='src/cgame/cgame.def'
old593=w.parent/'iteration-0593/observer/obj/inputs'
baseline=w.parent/'iteration-0596'
out=w/'guard'
source=out/'inputs'
folder=out/'obj'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)
prior=previous(664,'BUILD_INPUTS.json')
if where==w:assert prior==read(prev/'BUILD_INPUTS.json')
assert prior['src_tree']==active and prior['tools_tree']==tools and prior['game']['sha256']==game_hash
assert prior['whole_training'] and not prior['clean_handover'] and prior['brief_replayed']==143

import runpy,time
def rsp(p,a):
    assert p.read_text('utf-16').strip()==subprocess.list2cmdline(a),p


from collections import Counter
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
def healthy(raw):
    for k in (b'C4013',b'C4098',b'C4477',b'C4312',b'C4047',b'error C',b'error LNK',b'error D',b'warning LNK',b'warning D',b'fatal error'):
        assert k not in raw,k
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

def normalized(b):
    assert exports(b)==['dllEntry','vmMain']
    coff=struct.unpack_from('<I',b,0x3c)[0]+8
    stamp=struct.unpack_from('<I',b,coff)[0]
    return b[:coff]+bytes(4)+b[coff+4:],stamp,coff
def image(b):
    # PE32 DataDirectory[6] addresses a single IMAGE_DEBUG_DIRECTORY.
    a,t,c=normalized(b)
    pe=struct.unpack_from('<I',b,0x3c)[0]
    def u(p):return struct.unpack_from('<I',b,p)[0]
    def h(p):return struct.unpack_from('<H',b,p)[0]
    assert u(pe+24+92)>=7
    r=pe+24+96+6*8
    assert u(r+4)==28 and u(r)
    first=pe+24+h(pe+20)
    s,=[p for p in range(first,first+40*h(pe+6),40)if u(p+12)<=u(r) and u(r)+28<=u(p+12)+u(p+16)]
    off=u(r)-u(s+12)+u(s+20)+4
    assert off>c+4 and u(off)==t
    return a[:off]+bytes(4)+a[off+4:],t,dict(coff=c,debug=off)

check_base()
assert aggregate(chain)==prior['toolchain']
assert os.environ.get('VSCMD_ARG_TGT_ARCH')=='x86'
assert not any(os.environ.get(k)for k in ('CL','_CL_','LINK','_LINK_'))
info=read(w/'BASE.json')
assert info['parent']==parent and info['prior_game']==prior['game'] and info['active_src']==active

material=read(w/'REVIEW_INPUTS.json')
for k in ('motion-m95/check.py','motion-m96/prepare.py','motion-m96/test.c'):
    assert all(material[k][f]==v for f,v in seal(w/k).items())
pack=w/'guard-fixture'
pack.mkdir(exist_ok=True)
data=(source/inc).read_bytes()
assert pin(data)['sha256']==info['guard']['after']
if not (pack/'frame.inc').exists():
    pose=[sys.executable,'-I','-B',w/'motion-m96/prepare.py',cgs/inc,pack]
    r=subprocess.run(pose,capture_output=True,timeout=60)
    put(w/'fixture-stage.out',r.stdout)
    put(w/'fixture-stage.err',r.stderr)
    print(r.returncode,r.stdout[-141:],r.stderr[-187:])
    assert not r.returncode and not r.stderr
assert (pack/'frame.inc').read_bytes()==data[data.index(b'static void CG_E0330RouteFrame('):]
assert (pack/'buttons.inc').read_bytes()==data[:data.index(b'static void CG_E0330RouteSample(')]
assert seal(pack/'test.c')==seal(w/'motion-m96/test.c')
stamp={k:seal(pack/k)for k in ('test.c','frame.inc','buttons.inc')}
assert stamp['frame.inc']['sha256']=='69cd414910c29a6ec9156e8b8a404f1507ac0c29bdc27340ed604d4849d59663'
exe=pack/'test.exe'
a=['/nologo','/TC','/std:c11','/W3','/Od','/Zi','/MD','/fsanitize=address','/Fe:test.exe','test.c','/link','/INCREMENTAL:NO']
build=step(pack,'compile','cl.exe',a,stamp,[exe,pack/'test.obj'])
healthy((pack/'compile.log').read_bytes())
runtime=Path(shutil.which('cl.exe')).parent/'clang_rt.asan_dynamic-i386.dll'
put(pack/runtime.name,runtime.read_bytes())
seal_exe=seal(exe)
z=subprocess.run([exe],cwd=pack,capture_output=True,timeout=60)
put(pack/'test.out',z.stdout);put(pack/'test.err',z.stderr)
print('exit',z.returncode,z.stdout[-360:],z.stderr[-240:])
assert seal(exe)==seal_exe and not z.returncode and not z.stderr
lines=z.stdout.decode().splitlines()
assert any(x.startswith('same instance held switch: opens=1 reads=1 commands=2 samples=0')for x in lines)
assert any(x.startswith('fresh intro: extra opens=0 reads=0 commands=0 samples=0')for x in lines)
assert lines[-1]=='fresh training reopens step 1; total opens=9 reads=7 closes=8 commands=7 samples=3'
write(w/'GUARD_ASAN.json',dict(inputs=stamp,guard=pin(data),runtime=seal(runtime),
    build=build,run=dict(binary=seal_exe,exit_code=z.returncode,output=pin(z.stdout),err=pin(z.stderr)),
    observations=lines,simulated_filesystem=True,engine_release_not_observed=True))
