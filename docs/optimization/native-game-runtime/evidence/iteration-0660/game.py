"""E0662. Build the ordinary GAME after the scoped VM admission change."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0660'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='21261380a0a5f9ffd073d6816bad47887ae8cafd'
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

prev=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0659'
active='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
tools='9e010f493cc7c59cb460b787ce3d5fddffbe8698'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
check_base()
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
def link(objects,out):
    a=[]
    for val in target['link']:
        if val=='@objects':a.extend(str(objects[k]) for k in target['objects'])
        elif val.startswith('/DEF:'):a.append('/DEF:'+str(root/val[5:]))
        else:
            assert not val.startswith('@')
            a.append(val)
    return a+['/OUT:'+str(out)]
def gitfiles():
    files={}
    for row in git('ls-tree','-r',parent,'--','src','tools','main/ui/menudef.h').decode().splitlines():
        tags,k=row.split('\t',1)
        if tags.startswith('100'):files[k]=tags.split()[-1]
    return files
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

assert os.environ.get('VSCMD_ARG_TGT_ARCH')=='x86'
assert not any(os.environ.get(k) for k in ('CL','_CL_','LINK','_LINK_'))
prior=read(prev/'PRIOR.json')
held=read(prev/'retained.json')
for k in ('objects','inputs','dependencies','external'):assert aggregate(held[k])==prior[k]
old=base/'bin'/target['output']
assert seal(old)==prior['old_dll']
assert seal(root/'src/game/game.def')==held['inputs']['src/game/game.def']
direct={k:obj/(Path(k).stem+'.obj')for k in target['objects']}
def verify_objects():
    assert {k:seal(p)for k,p in direct.items()}==held['objects']
verify_objects()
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
def relink(dir,objects):
    product=dir/'bin'/target['output']
    product.parent.mkdir(parents=True,exist_ok=True)
    args=link(objects,product)
    stamp=dict(objects=aggregate({k:seal(p)for k,p in objects.items()}),definition=held['inputs']['src/game/game.def'])
    receipt=step(dir/'obj/game','link','link.exe',args,stamp,[product,product.with_suffix('.exp'),product.with_suffix('.lib')])
    assert exports(product.read_bytes())==['dllEntry','vmMain']
    out=(dir/'obj/game/link.log').read_bytes()
    assert b'warning LNK' not in out and b'error LNK' not in out
    verify_objects()
    return product,receipt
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

control=read(prev/'CONTROL.json')
assert tools==control['toolchain']
assert control['retained']==prior['objects']
check=prev/'control/bin'/target['output']
assert seal(check)==control['relinked']
a,t,c=image(check.read_bytes())
b,ot,oc=image(old.read_bytes())
assert a==b and c==oc and pin(a)==control['normalized']
dir=w/'ordinary'
directory=dir/'obj/game'
deps=directory/'dependencies'
deps.mkdir(parents=True,exist_ok=True)
src=w/'ordinary-src'
change=read(w/'CHANGE.json')
assert change['src_tree']=='9d66bea94e061e91efea75827a624a7f76b5706e' and change['before']==active
assert change['tools_tree']=='e2aeb4adb7c33cf432dc95191586918807836693' and change['before_tools']==rev(parent+':tools')
integration=read(prev/'BUILD_INPUTS.json')
assert integration['src_tree']==active and change['previous_game']==integration['game']==seal(prev/'ordinary/bin/qagamex86.dll')
assert pin(image((prev/'ordinary/bin/qagamex86.dll').read_bytes())[0])==integration['normalized']
assert integration['toolchain']==aggregate(tools)
prior_inputs=read(prev/'ordinary-inputs.json')['game']
assert aggregate(prior_inputs)==integration['game_inputs']
assert all(seal(root/k)==v for k,v in prior_inputs.items())
candidates=read(w/'ordinary-inputs.json')
stage=candidates['overlay']
inputs=candidates['game']
assert aggregate(stage)==change['stage'] and aggregate(inputs)==change['game']
assert {p.relative_to(src).as_posix():seal(p)for p in src.rglob('*')if p.is_file()}==stage
assert set(inputs)==set(held['inputs'])
changed={k for k in inputs if inputs[k]!=held['inputs'][k]}
assert changed==set(change['cumulative_game']) and len(changed)==5
edited={k for k in change['files'] if k.startswith('src/')}
assert edited=={k for k in inputs if inputs[k]!=prior_inputs[k]} and changed==edited|{weight}
assert {k for k,v in held['dependencies'].items()if changed.intersection(v['inputs'].values())}=={host}
for k,h in inputs.items():
    if k in edited:assert h==change['files'][k]['result']
    assert seal((src if k in stage else root)/k)==h,k
assert all(seal(Path(k))==v for k,v in held['external'].items())
group=target['compile'][1]
assert host in group['sources'] and 'headers' not in group
args=recipe(group,src,deps,[host])
out=directory/(Path(host).stem+'.obj')
report=deps/(Path(host).name+'.json')
compiled=step(directory,'host','cl.exe',args,dict(source=change['game'],external=prior['external']),[out,report])
assert seal(out)!=held['objects'][host]
k,names,external=local(report,src)
prior_host=held['dependencies'][host]
assert k==host and names=={k.lower()for k in prior_host['inputs']}
assert aggregate(external)==prior_host['external']
assert all(stage[k]==inputs[k]for k in prior_host['inputs'])
assert sorted(deps.glob('*.json'))==[report]
from collections import Counter
def warnings(data):
    return Counter((Path(a.decode()).name,code.decode())for line in data.splitlines()
         for a,code in re.findall(rb'^(.+?)\([0-9]+\): warning (C\d+):',line))
log=(directory/'host.log').read_bytes()
before=warnings((obj/'compile-1.log').read_bytes())
now=warnings(log)
assert now and not (now-before),now-before
assert sum(now.values())==log.count(b'warning C')
assert not any(k in log for k in (b'C4013',b'C4098',b'error C',b'error D',b'error LNK',b'warning LNK'))
assert not any(name in {Path(k).name for k in changed} for name,code in now)
assert now==warnings((prev/'ordinary/obj/game/host.log').read_bytes())
reuse={k:seal(p)for k,p in direct.items()if k!=host}
assert len(reuse)==59
write(w/'REUSE.json',reuse)
warnings_by_code=Counter()
for (f,c),n in now.items():warnings_by_code[c]+=n
print('host',len(names),dict(warnings_by_code),'reused',len(reuse),flush=True)
objects=dict(direct)
objects[host]=out
product,linked=relink(dir,objects)
assert seal(out)==compiled['outputs'][out.name]
assert all(seal(direct[k])==v for k,v in reuse.items())
candidate,ts,pos=image(product.read_bytes())
assert candidate!=a and pin(candidate)!=integration['normalized']
record=dict(experiment='E0662',parent=parent,src_tree=change['src_tree'],tools_tree=change['tools_tree'],
           command_inputs=change['game'],toolchain=aggregate(tools),consumer=host,files=len(names),
           consumed=aggregate({k:stage[k]for k in prior_host['inputs']}),external=aggregate(external),
           warnings=warnings_by_code,warning_sites_subset_of_prior_group=True,changed_headers_warnings=0,
           reused=aggregate(reuse),reused_count=len(reuse),compile=compiled,link=linked,dll=seal(product),normalized=pin(candidate),
           machine='x86',exports=exports(product.read_bytes()))
write(w/'GAME.json',record)
print('GAME',seal(product),record['exports'])
