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
target=read(root/'tools/windows-x86.json')['cgame']
aliases=read(root/'tools/windows-headers.json')
def link(objects,out):
    a=[]
    for val in target['link']:
        if val=='@objects':a.extend(str(objects[k]) for k in target['objects'])
        elif val.startswith('/DEF:'):a.append('/DEF:'+str(root/val[5:]))
        else:
            assert not val.startswith('@')
            a.append(val)
    return a+['/OUT:'+str(out)]

direct={k:cgo/(Path(k).stem+'.obj')for k in target['objects']}
old_dll=cg/'bin'/target['output']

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

assert read(w/'GUARD_ASAN.json')['guard']==seal(source/inc)
bundle=read(w/'inputs-local.json')
assert aggregate(bundle['units'])==info['units'] and aggregate(bundle['external'])==info['external']
assert aggregate(bundle['staged'])==info['changed_view'] and aggregate(bundle['inputs'])==info['input_digest']
assert all(seal(cgs/k)==v for k,v in bundle['inputs'].items())
assert all(seal(Path(k))==v for k,v in bundle['external'].items())
assert all(seal(source/k)==v for k,v in bundle['staged'].items())
assert sorted(k for k,v in bundle['staged'].items()if v!=bundle['inputs'][k])==[inc]
def held():
    assert {k:seal(f)for k,f in direct.items()}==info['objects']
    assert seal(root/definition)==info['exports_def'] and seal(old_dll)==info['prior_client']
    for i,g in enumerate(target['compile']):
        rsp(cgo/f'compile-{i}.rsp',recipe(g,cgs,cgo/'dependencies',g['sources']))
        for k in g['sources']:
            path=cgo/'dependencies'/(Path(k).name+'.json')
            assert seal(path)==bundle['units'][k.lower()]['dependency']
    rsp(cgo/'link.rsp',link(direct,old_dll))
def product(where,objects):
    dst=where/'bin'/target['output']
    dst.parent.mkdir(exist_ok=True,parents=True)
    spec=dict(objects=aggregate({k:seal(f)for k,f in objects.items()}),definition=info['exports_def'])
    l=link(objects,dst)
    r=step(where/'obj','link','link.exe',l,spec,[dst,dst.with_suffix('.exp'),dst.with_suffix('.lib')])
    healthy((where/'obj/link.log').read_bytes())
    held()
    return dst,r
held()
old,orig_timestamp,offsets=image(old_dll.read_bytes())
control,control_link=product(w/'control',direct)
norm,stamp,indices=image(control.read_bytes())
print('original link',pin(old),pin(norm),offsets,indices,flush=True)
assert old==norm and offsets==indices and stamp and orig_timestamp
write(w/'CONTROL.json',dict(held=info['prior_client'],toolchain=aggregate(chain),verified=seal(control),
    normalized=pin(norm),offsets=offsets,link=control_link,objects=aggregate(info['objects'])))
g=target['compile'][0]
deps=folder/'dependencies'
deps.mkdir(exist_ok=True,parents=True)
args=recipe(g,source,deps,[unit])
actual=folder/'cg_view.obj'
cf=deps/'cg_view.c.json'
report=step(folder,'compile','cl.exe',args,dict(source=info['changed_view'],external=bundle['units'][unit]['external']),[actual,cf])
log=(folder/'compile.log').read_bytes()
healthy(log)
assert b'warning C'not in log
k,act,ext=local(cf,source)
assert k==unit and sorted(act)==sorted(bundle['staged']) and aggregate(ext)==bundle['units'][unit]['external']
assert len(list(deps.glob('*.json')))==1 and actual.is_file()
after=dict(direct);after[unit]=actual
assert seal(actual)!=info['objects'][unit]
client,linkstep=product(out,after)
check,now,pos=image(client.read_bytes())
assert now and check!=old
assert all(seal(source/k)==v for k,v in bundle['staged'].items())
receipt=dict(parent=parent,case='E0667',base=seal(w/'BASE.json'),control=seal(w/'CONTROL.json'),
    machine='x86',toolchain=aggregate(chain),guard=seal(source/inc),unit=unit,compiled=report,
    local=info['changed_view'],external=aggregate(ext),source_files=len(act),
    reused={k:v for k,v in info['objects'].items()if k!=unit},link=linkstep,
    dll=seal(client),exports=exports(client.read_bytes()),normalized=pin(check),warnings=0)
assert len(receipt['reused'])==32
write(w/'CGAME.json',receipt)
print('CGAME',receipt['dll'],receipt['exports'],len(act),'files',len(receipt['reused']),'reused')
