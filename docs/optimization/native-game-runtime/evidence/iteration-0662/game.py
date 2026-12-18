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

def recipe(group,tree,deps,names):
    flags=['/I'+str(tree/f[2:]) if f.startswith('/I') else f for f in group['flags']]
    return flags+['/MP2','/sourceDependencies',str(deps)]+[str(tree/k) for k in names]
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
meta,pair=confirmed()
assert aggregate(chain)==previous(661,'BUILD_INPUTS.json')['toolchain']
assert os.environ.get('VSCMD_ARG_TGT_ARCH')=='x86'
plan=read(w/'MATERIAL.json')
source=read(w/'source.json')
assert plan['source']==seal(w/'source.json') and plan['accepted']==pair['artifacts']
updated=read(w/'game-inputs.json')
assert aggregate(updated)==plan['updated'] and len(updated)==1116
assert plan['targets']==read(pristine/'tools/windows-x86.json')['game']
assert plan['removed'] not in updated
prior_reuse=read(w/'reused.json')
assert len(prior_reuse)==50 and aggregate(prior_reuse)==plan['reuse']
for k,h in updated.items():
    f=w/'overlay'/k[9:] if k in source['changes'] else pristine/k
    assert seal(f)==h,k
prior_objects={k:root/v['origin'] for k,v in plan['objects'].items()}
assert all(seal(p)==plan['objects'][k]['pin'] for k,p in prior_objects.items())
assert set(plan['order'])==set(prior_objects)
target=plan['targets']
product=w/'game-fields/bin/qagamex86.dll'
directory=w/'game-fields/obj/game'
deps=directory/'dependencies'
deps.mkdir(parents=True,exist_ok=True)
product.parent.mkdir(parents=True,exist_ok=True)
objects=dict(prior_objects)
reports=[];used=set();observed={};totals=Counter()
for i,unit in enumerate(plan['groups']):
    g=target['compile'][i]
    names=unit['names']
    src=w/f'compile-{i}'
    assert i==unit['number'] and g.get('headers')==unit['headers']
    assert {'/DGAMEDLL','/DCOD1_GSC_TEST_WIP=1','/DCOD1_GSC_R216_GAMEPLAY_WIP=1','/fp:precise','/GL','/Ob2'}<=set(g['flags'])
    assert [k for k in g['sources']if k in names]==names
    assert {f.relative_to(src).as_posix().lower():seal(f)for f in src.rglob('*')if f.is_file()}==unit['files']
    assert all(unit['files'][k]==updated[origin]for k,origin in unit['origins'].items())
    assert len(names)==5
    results=[]
    for name in names:
        file=Path(name).stem+'.obj'
        assert file in plan['rebuild']
        objects[file]=directory/file
        results.extend([objects[file],deps/(Path(name).name+'.json')])
    label=f'compile-{i}'
    args=recipe(g,src,deps,names)
    compiled=step(directory,label,'cl.exe',args,dict(source=aggregate(unit['files']),configuration=aggregate(g)),results)
    for name in names:
        path=deps/(Path(name).name+'.json')
        k,files=local(path,src)
        assert k==name and k not in observed
        row=unit['members'][k]
        assert sorted(files)==row['paths'],(k,files-set(row['paths']),set(row['paths'])-files)
        mapped=[unit['origins'][f]for f in files]
        hits=sorted(set(mapped)&set(source['changes']))
        assert hits==row['used'],(name,hits)
        used.update(hits)
        observed[k]=dict(files=len(mapped),affected=hits,inputs=aggregate({p:updated[p] for p in mapped}),headers=unit['headers'])
    log=(directory/(label+'.log')).read_bytes()
    assert not any(token in log for token in (b'C4013',b'C4098',b'C4477',b'C4047',b'error C',b'error LNK',b'error D',b'warning LNK'))
    seen=warnings(log)
    assert sum(seen.values())==log.count(b'warning C')
    if i==0:
        original=(w.parent/'iteration-0624/rebuilt/obj/game/compile-0.log').read_bytes()
    else:
        original=b'\n'.join((base/'game-fields/obj/game'/(k+'.log')).read_bytes()for k in ('host','test','main','fixture','session'))
    old_sites=warnings(original)
    print(label,'objects',len(names),'warnings',sum(seen.values()),'new',seen-old_sites,flush=True)
    assert not seen-old_sites
    subtotal=Counter()
    for (name,code),count in seen.items():subtotal[code]+=count
    totals.update(subtotal)
    reports.append(dict(label=label,names=names,header_set=unit['headers'],compiled=compiled,warnings=subtotal,
                     files=len(unit['files']),same_site_counts=seen==old_sites))
assert used==set(source['changes']) and len(observed)==10 and len(list(deps.glob('*.json')))==10
assert {k for k in objects if objects[k]!=prior_objects[k]}==set(plan['rebuild'])
assert {k:seal(objects[k])for k in prior_reuse}==prior_reuse
order=[Path(k).stem+'.obj' for k in target['objects']]
assert len(order)==len(set(order))==60 and set(order)==set(objects)
def link_args(paths,dll):
    flags=[]
    for f in target['link']:
        if f=='@objects':flags.extend(str(paths[k])for k in order)
        elif f.startswith('/DEF:'):flags.append('/DEF:'+str(pristine/f[5:]))
        else:
            assert not f.startswith('@')
            flags.append(f)
    return flags+['/OUT:'+str(dll)]
oldflags=link_args(prior_objects,base/'game-fields/bin/qagamex86.dll')
rsp(base/'game-fields/obj/game/link.rsp',oldflags)
assert plan['prior_flags']==pin(subprocess.list2cmdline(oldflags).encode())
newflags=link_args(objects,product)
assert len([i for i,j in zip(oldflags,newflags,strict=True)if i!=j])==11
definition=seal(pristine/'src/game/game.def')
assert definition==seal(w.parent/'iteration-0624/candidate-src/src/game/game.def')
assert definition['sha256']=='ac1e6d04733a3ae77d8591c7b947da2205f2d31c15194f0318954467458fae5b'
assert lf((pristine/'src/game/game.def').read_bytes())==(w.parent/'iteration-0624/paired-replay/src/game/game.def').read_bytes()
assert 'src/game/game.def' not in updated
stamp=dict(objects=aggregate({k:seal(p)for k,p in objects.items()}),definition=definition)
linked=step(directory,'link','link.exe',newflags,stamp,[product,product.with_suffix('.exp'),product.with_suffix('.lib')])
log=(directory/'link.log').read_bytes()
assert b'warning LNK'not in log and b'error'not in log.lower()
raw=product.read_bytes()
assert exports(raw)==['dllEntry','vmMain']
assert pin(raw)!=plan['accepted'][product.name]
assert all(token in raw for token in (b'[X42] start',b'[E0659] result',b'[E0659] held',b'[M65] f=',b'[M66] f=',b'[M67] i=',b'[M67] end='))
assert all(seal(p)==plan['objects'][k]['pin'] for k,p in prior_objects.items())
record=dict(experiment='E0664',base='E0659',source=source,compiled=observed,groups=reports,compiled_warnings=totals,
   exports=exports(raw),dll=pin(raw),local_inputs=len(updated),revision_aware_inputs=plan['updated'],protocol=61,
   defines={},toolchain=aggregate(chain),reused=aggregate(prior_reuse),linked_old_objects=len(prior_reuse),link=linked,
   rebuilt={k:seal(objects[k])for k in plan['rebuild']},shared_client_inputs_preserved=plan['archived'])
write(w/'GAME.json',record)
print('GAME',len(observed),'units',len(prior_reuse),'retained',len(updated),'inputs',dict(totals),pin(raw))
