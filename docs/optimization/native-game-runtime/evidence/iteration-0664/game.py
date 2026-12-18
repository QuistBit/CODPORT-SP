from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0664'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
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


prev=w.parent/'iteration-0661'
retained=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0661'
cadence=w.parent/'iteration-0663'
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
paths=["src/game/gsc_host/g_cod1_native_thread_frame.inc","tools/tests/actor_read_phase_test.c","tools/tests/run_actor_pose_read_test.py"]
frame,ctest,ptest=paths
where=Path(__file__).resolve().parent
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
prior=previous(661,'BUILD_INPUTS.json')
assert prior==read(prev/'BUILD_INPUTS.json')
assert prior['src_tree']==active and prior['tools_tree']==tools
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

if __name__=='__main__':check_base()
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

assert change['before']==active and change['before_tools']==rev(parent+':tools')
assert change['src_tree']!=active and change['tools_tree']!=rev(parent+':tools')
integration=previous(661,'BUILD_INPUTS.json')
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
edited={frame}
assert set(change['files'])==set(paths) and edited=={k for k in inputs if inputs[k]!=prior_inputs[k]}
for k in paths:
    assert seal(w/'ordinary-src'/k)==change['files'][k]['result']
assert inputs[frame]==change['files'][frame]['result']
affected={k for k,v in held['dependencies'].items()if edited.intersection(v['inputs'].values())}
assert affected==set(change['consumers'])=={'src/game/gsc_host/g_cod1_gsc_test.c'}
assert all(seal(Path(k))==v for k,v in held['external'].items())
prev_build=previous(661,'GAME.json')
assert prev_build==read(prev/'GAME.json')
assert prev_build['command_inputs']==integration['game_inputs']
assert prev_build['dll']==integration['game'] and prev_build['normalized']==integration['normalized']
prev_dir=prev/'ordinary/obj/game'
previous_objects=dict(direct)
origins={}
stamps={}

assert change['src_tree']=='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda' and change['tools_tree']=='64114127239f95ea5791c6d63b043c0b4ff78b53'
assert change['source_sha256']['sha256']=='eb6b818b2b27dd15fd96ac60969a2f1376bb519f018450fefa41c34973b6aa70'
for n,g in enumerate(prev_build['groups']):
    cfg=read(prev/'ordinary-inputs.json')['groups'][n]
    names=cfg['sources']
    label=f'compile-{n}'
    assert set(names)==set(g['units']) and label==g['label']
    saved=g['compile']
    assert read(prev_dir/(label+'.receipt.json'))==saved and saved['exit_code']==0
    assert saved['inputs']['toolchain']==aggregate(tools)
    assert saved['inputs']['data']['source']==aggregate(cfg['stage'])
    args=recipe(target['compile'][n],prev/f'compile-{n}',prev_dir/'dependencies',names)
    rsp(prev_dir/(label+'.rsp'),args)
    assert aggregate(args)==saved['inputs']['argv']
    for k in names:
        d=held['dependencies'][k]
        assert d['group']==n and aggregate(d['inputs'])==g['units'][k]['headers']
        name=Path(k).stem+'.obj'
        f=prev_dir/name
        assert seal(f)==saved['outputs'][name]
        previous_objects[k]=f
        report=prev_dir/'dependencies'/(Path(k).name+'.json')
        assert seal(report)==saved['outputs'][report.name]
        assert all(prior_inputs[origin]==cfg['stage'][key]for key,origin in d['inputs'].items())
        origins[k]=label

assert sorted(origins)==integration['consumers'] and len(origins)==14
for k,p in previous_objects.items():
    expected=prior_inputs if k in origins else held['inputs']
    stamps[k]=seal(p)
    if k not in affected:
        assert all(inputs[orig]==expected[orig]for orig in held['dependencies'][k]['inputs'].values())
assert aggregate(stamps)==prev_build['link']['inputs']['data']['objects']
rsp(prev_dir/'link.rsp',link(previous_objects,prev/'ordinary/bin'/target['output']))
reuse={k:v for k,v in stamps.items()if k not in affected}
assert len(reuse)==59 and sorted(reuse)==change['reused']
assert len(set(reuse)&set(origins))==13
objects=dict(previous_objects)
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
    if not names:
        assert not stage and not g['origins']
        continue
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
    before=warnings((prev_dir/(label+'.log')).read_bytes())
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
assert all(seal(previous_objects[k])==v for k,v in reuse.items())
candidate,ts,pos=image(product.read_bytes())
assert candidate!=a and pin(candidate)!=integration['normalized']
record=dict(experiment='E0666',parent=parent,src_tree=change['src_tree'],tools_tree=change['tools_tree'],
           command_inputs=change['game'],toolchain=aggregate(tools),consumers=sorted(stages),groups=reports,
           warnings=warnings_by_code,warning_sites_subset_of_prior_group=True,
           base_objects=aggregate(stamps),from_E0663=sorted(set(reuse)&set(origins)),reused=aggregate(reuse),reused_count=len(reuse),link=linked,dll=seal(product),normalized=pin(candidate),
           machine='x86',exports=exports(product.read_bytes()))
write(w/'GAME.json',record)
print('GAME',seal(product),record['exports'],dict(warnings_by_code))