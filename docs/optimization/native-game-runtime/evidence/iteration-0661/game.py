"""E0663. Rebuild all 14 affected GAME units using their three original header sets."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0661'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='5219a9106bc75feee7bd23c6887a3732bbeb7c91'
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

prev=w.parent/'iteration-0660'
prior_ev=ev/'iteration-0660'
active='9d66bea94e061e91efea75827a624a7f76b5706e'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
retained=w.parent/'iteration-0659'
historical=ev/'iteration-0334'
prior=read(prior_ev/'BUILD_INPUTS.json')
source_tree='5ce825f4a3a0d8ca2055551ee51560e830866e92'
def historical_bytes(k):
    file=historical/k
    data=lf(file.read_bytes())
    assert pin(data)==read(historical/'MANIFEST.json')['files'][k]
    return data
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
prior=read(retained/'PRIOR.json')
held=read(retained/'retained.json')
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

control=read(retained/'CONTROL.json')
assert tools==control['toolchain']
assert control['retained']==prior['objects']
check=retained/'control/bin'/target['output']
assert seal(check)==control['relinked']
a,t,c=image(check.read_bytes())
b,ot,oc=image(old.read_bytes())
assert a==b and c==oc and pin(a)==control['normalized']
from collections import Counter
def warnings(data):
    return Counter((Path(a.decode()).name,code.decode())for line in data.splitlines()
         for a,code in re.findall(rb'^(.+?)\([0-9]+\): warning (C\d+):',line))
dir=w/'ordinary'
directory=dir/'obj/game'
deps=directory/'dependencies'
deps.mkdir(parents=True,exist_ok=True)
src=w/'ordinary-src'
change=read(w/'CHANGE.json')
assert change['src_tree']=='5ce825f4a3a0d8ca2055551ee51560e830866e92' and change['before']==active
assert change['tools_tree']=='e2aeb4adb7c33cf432dc95191586918807836693' and change['before_tools']==rev(parent+':tools')
integration=read(prev/'BUILD_INPUTS.json')
assert integration==read(prior_ev/'BUILD_INPUTS.json')
assert integration['src_tree']==active and change['previous_game']==integration['game']==seal(prev/'ordinary/bin/qagamex86.dll')
assert pin(image((prev/'ordinary/bin/qagamex86.dll').read_bytes())[0])==integration['normalized']
assert integration['toolchain']==aggregate(tools)
prior_inputs=read(prev/'ordinary-inputs.json')['game']
assert aggregate(prior_inputs)==integration['game_inputs']
assert all(seal(root/k)==v for k,v in prior_inputs.items())
candidates=read(w/'ordinary-inputs.json')
groups=candidates['groups']
inputs=candidates['game']
assert aggregate(groups)==change['groups'] and aggregate(inputs)==change['game']
assert set(inputs)==set(held['inputs'])
changed={k for k in inputs if inputs[k]!=held['inputs'][k]}
assert changed==set(change['cumulative_game']) and len(changed)==10
edited=set(change['files'])
assert edited=={k for k in inputs if inputs[k]!=prior_inputs[k]} and len(edited)==5
for k in edited:
    assert seal(w/'ordinary-src'/k)==inputs[k]==change['files'][k]['result']
affected={k for k,v in held['dependencies'].items()if changed.intersection(v['inputs'].values())}
assert affected==set(change['consumers']) and len(affected)==14
assert all(seal(Path(k))==v for k,v in held['external'].items())
reuse={k:seal(p)for k,p in direct.items()if k not in affected}
assert len(reuse)==46 and sorted(reuse)==change['reused']
objects=dict(direct)
reports=[]
expected_deps=[]
warnings_by_code=Counter()
stages=set()
for n,g in enumerate(groups):
    group=target['compile'][n]
    names=g['sources']
    stage=g['stage']
    src=w/f'compile-{n}'
    assert group.get('headers')==g['headers'] and g['number']==n
    assert [k for k in group['sources']if k in affected]==names
    assert not stages.intersection(names)
    stages.update(names)
    assert {p.relative_to(src).as_posix():seal(p)for p in src.rglob('*')if p.is_file()}==stage
    origins={}
    expected=[]
    for k in names:
        d=held['dependencies'][k]
        assert d['group']==n
        for key,origin in d['inputs'].items():
            assert aliases.get(g['headers'],{}).get(key,key)==origin and origins.setdefault(key,origin)==origin
            assert inputs[origin]==stage[key]
        objects[k]=directory/(Path(k).stem+'.obj')
        report=deps/(Path(k).name+'.json')
        expected.extend([objects[k],report])
        expected_deps.append(report)
    assert origins==g['origins'] and set(origins)==set(stage)
    label=f'compile-{n}'
    args=recipe(group,src,deps,names)
    compiled=step(directory,label,'cl.exe',args,dict(source=aggregate(stage),external=prior['external']),expected)
    audits={}
    for k in names:
        report=deps/(Path(k).name+'.json')
        key,actual,external=local(report,src)
        d=held['dependencies'][k]
        assert key==k.lower() and actual=={f.lower()for f in d['inputs']},(k,actual.symmetric_difference({f.lower()for f in d['inputs']}))
        assert aggregate(external)==d['external']
        assert seal(objects[k])==compiled['outputs'][objects[k].name]
        audits[k]=dict(files=len(actual),headers=aggregate(d['inputs']),external=d['external'])
    log=(directory/(label+'.log')).read_bytes()
    now=warnings(log)
    before=warnings((obj/(label+'.log')).read_bytes())
    assert not (now-before),now-before
    assert sum(now.values())==log.count(b'warning C')
    assert not any(token in log for token in (b'C4013',b'C4098',b'error C',b'error D',b'error LNK',b'warning LNK'))
    for (name,code),count in now.items():warnings_by_code[code]+=count
    reported=sorted({name for name,code in now if name in {Path(path).name for path in edited}})
    reports.append(dict(label=label,header_set=g['headers'],units=audits,compile=compiled,
                        files=len(stage),warnings=sum(now.values()),changed_files_reporting=reported))
    print(label,len(names),'files',len(stage),'warnings',sum(now.values()),reported,flush=True)
assert stages==affected and sorted(deps.glob('*.json'))==sorted(expected_deps)
assert len(objects)==60
write(w/'REUSE.json',reuse)
product,linked=relink(dir,objects)
assert all(seal(direct[k])==v for k,v in reuse.items())
candidate,ts,pos=image(product.read_bytes())
assert candidate!=a and pin(candidate)!=integration['normalized']
record=dict(experiment='E0663',parent=parent,src_tree=change['src_tree'],tools_tree=change['tools_tree'],
           command_inputs=change['game'],toolchain=aggregate(tools),consumers=sorted(stages),groups=reports,
           warnings=warnings_by_code,warning_sites_subset_of_prior_group=True,
           reused=aggregate(reuse),reused_count=len(reuse),link=linked,dll=seal(product),normalized=pin(candidate),
           machine='x86',exports=exports(product.read_bytes()))
write(w/'GAME.json',record)
print('GAME',seal(product),record['exports'],dict(warnings_by_code))
