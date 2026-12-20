from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0669'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='ac1e34c646884d38b09a506803e1b15213ea0c71'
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


active='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
branch='optimization/native-game-runtime'
d=ev.parent
opt=d.parent
team=root/'docs/coordination'
def check_base():
    assert rev('HEAD')==rev('origin/'+branch)==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==branch.encode()
    assert not git('status','--porcelain')
def save(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)

prev=w.parent/'iteration-0666'
accepted=w.parent/'iteration-0668'
prior_ev=ev/'iteration-0666'
retained=w.parent/'iteration-0659'
previous14=w.parent/'iteration-0661'
paths=["src/game/gsc_host/g_cod1_actor_observation.inc","src/game/gsc_host/g_cod1_actor_registry.inc"]
tests=["tools/tests/actor_retirement_links_test.c","tools/tests/run_actor_retirement_links_test.py"]
worker='a0c7edfcdc1bf6028653fc64a6e7c5297a4c57e2'
prior=previous(668,'BUILD_INPUTS.json')
assert active==prior['src_tree'] and tools==prior['tools_tree']
assert prior['game']==previous(666,'GAME.json')['dll']
where=Path(__file__).resolve().parent
if where==w:assert prior==read(accepted/'BUILD_INPUTS.json')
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
assert change['src_tree']!=active and change['tools_tree']=='d9507c8fd58f6b60dd0bab4bd22b90f9028bf961' and set(change['added'])==set(tests)
integration=previous(668,'BUILD_INPUTS.json')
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
assert changed==set(change['cumulative_game']) and len(changed)==14
edited=set(paths)
assert set(change['files'])==set(paths) and edited=={k for k in inputs if inputs[k]!=prior_inputs[k]}
for k in paths:
    assert seal(w/'ordinary-src'/k)==change['files'][k]['result']
assert all(inputs[k]==change['files'][k]['result']for k in paths)
affected={k for k,v in held['dependencies'].items()if edited.intersection(v['inputs'].values())}
assert affected==set(change['consumers'])=={'src/game/gsc_host/g_cod1_entity_host.c'}
assert all(seal(Path(k))==v for k,v in held['external'].items())
prev_build=previous(666,'GAME.json')
assert prev_build==read(prev/'GAME.json')
assert prev_build['command_inputs']==integration['game_inputs']
assert prev_build['dll']==integration['game'] and prev_build['normalized']==integration['normalized']

assert change['src_tree']=='dcc17d5ce92a5a5c0fa4021db9c4eee4188646ec' and change['source_sha256']['sha256']=='c165742ba69f10fda5ce8458e14142419970934363ddf1f2513cbc28a783de90'
previous_objects=dict(direct)
layers={}
def stack(revnum,folder,count):
    summary=previous(revnum,'BUILD_INPUTS.json')
    report=previous(revnum,'GAME.json')
    assert report==read(folder/'GAME.json')
    before=read(folder/'ordinary-inputs.json')
    assert report['command_inputs']==summary['game_inputs']==aggregate(before['game'])
    assert report['dll']==summary['game']==seal(folder/'ordinary/bin'/target['output'])
    olddir=folder/'ordinary/obj/game'
    selected=set()
    for part in report['groups']:
        label=part['label']
        n=int(label.split('-')[1])
        cfg=before['groups'][n]
        names=cfg['sources']
        assert set(names)==set(part['units']) and label==f'compile-{n}' and names
        saved=part['compile']
        assert read(olddir/(label+'.receipt.json'))==saved and saved['exit_code']==0
        assert saved['inputs']['toolchain']==aggregate(tools)
        assert saved['inputs']['data']['source']==aggregate(cfg['stage'])
        args=recipe(target['compile'][n],folder/f'compile-{n}',olddir/'dependencies',names)
        rsp(olddir/(label+'.rsp'),args)
        assert aggregate(args)==saved['inputs']['argv']
        for k in names:
            d=held['dependencies'][k]
            assert d['group']==n and aggregate(d['inputs'])==part['units'][k]['headers']
            name=Path(k).stem+'.obj'
            f=olddir/name
            assert seal(f)==saved['outputs'][name]
            assert k not in selected
            selected.add(k)
            previous_objects[k]=f
            q=olddir/'dependencies'/(Path(k).name+'.json')
            assert seal(q)==saved['outputs'][q.name]
            assert all(before['game'][origin]==cfg['stage'][key]for key,origin in d['inputs'].items())
            layers[k]=revnum
    assert len(selected)==count and sorted(selected)==summary['consumers']
    assert aggregate({k:seal(p)for k,p in previous_objects.items()})==report['link']['inputs']['data']['objects']
    rsp(olddir/'link.rsp',link(previous_objects,folder/'ordinary/bin'/target['output']))
    print('layer',revnum,len(selected),len(layers),flush=True)
stack(661,previous14,14)
older=w.parent/'iteration-0664'
stack(664,older,1)
stack(666,prev,1)
stamps={k:seal(p)for k,p in previous_objects.items()}
assert Counter(layers.values())=={661:12,664:1,666:1}
early=read(previous14/'ordinary-inputs.json')['game']
mid=read(older/'ordinary-inputs.json')['game']
for k in previous_objects:
    expected={661:early,664:mid,666:prior_inputs}.get(layers.get(k),held['inputs'])
    assert all(prior_inputs[origin]==expected[origin] for origin in held['dependencies'][k]['inputs'].values())
    if k not in affected:
        assert all(inputs[origin]==expected[origin]for origin in held['dependencies'][k]['inputs'].values())
reuse={k:v for k,v in stamps.items()if k not in affected}
assert len(reuse)==59 and sorted(reuse)==change['reused']
by_source={k:layers.get(k,301)for k in reuse}
assert Counter(by_source.values())=={301:46,661:12,664:1}
prev_dir=prev/'ordinary/obj/game'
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
record=dict(experiment='E0671',parent=parent,src_tree=change['src_tree'],tools_tree=change['tools_tree'],
           command_inputs=change['game'],toolchain=aggregate(tools),consumers=sorted(stages),groups=reports,
           warnings=warnings_by_code,warning_sites_subset_of_prior_group=True,
           base_objects=aggregate(stamps),reuse_iteration=by_source,reused=aggregate(reuse),reused_count=len(reuse),link=linked,dll=seal(product),normalized=pin(candidate),
           machine='x86',exports=exports(product.read_bytes()))
write(w/'GAME.json',record)
print('GAME',seal(product),record['exports'],dict(warnings_by_code))