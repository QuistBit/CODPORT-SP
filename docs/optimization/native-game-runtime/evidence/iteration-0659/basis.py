"""E0661. Authenticate retained inputs before either link. No compiler."""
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

assert rev('HEAD')==parent
report=ev/'iteration-0301/GAME-build.json'
assert pin(lf(report.read_bytes()))==read(report.parent/'MANIFEST.json')['files'][report.name]
r=read(report)
assert rev(original+':src')==rev(parent+':src')==r['source']['source_src_tree']
assert rev(original+':tools')==rev(parent+':tools')==r['source']['tools_tree']
assert r['translation_units']==60 and r['status']=='PASS' and r['step']['exit_code']==0 and r['ABI']['exit_code']==0
dll=base/'bin'/target['output']
assert seal(dll)=={k:r[k]for k in ('bytes','sha256')}
assert exports(dll.read_bytes())==['dllEntry','vmMain']
assert r['ABI_result']==(w.parent/'iteration-0301/paired-abi.stdout.log').read_text()
abi={Path(k).name:seal(Path(k))for k in r['ABI']['command']}
files=gitfiles()
case={k.lower():k for k in files}
def check(k,p):
    b=p.read_bytes()
    assert files[k] in (blob(b),blob(lf(b))),(k,str(p))
    return pin(b)
for k in ('tools/windows-x86.json','tools/windows-headers.json',test,'src/game/game.def'):
    check(k,root/k)
assert len(target['objects'])==len(set(target['objects']))==60
groups=target['compile']
assert [g.get('headers') for g in groups]==['609A',None,'713A']
rest=aliases['713A']
src={p.relative_to(tree).as_posix():p for p in (tree/'src').rglob('*') if p.is_file()}
assert set(src)=={k for k in files if k.startswith('src/')}
print('retained',len(src),'sources, 60 objects, exports, driver set',flush=True)
held={}
for k,p in src.items():
    real=rest.get(k,k)
    a=check(real,p)
    assert a==check(real,root/real),(k,real,'checkout EOL')
    held[k]=a
check('main/ui/menudef.h',tree/'main/ui/menudef.h')
print('verified frozen tree',len(held),flush=True)
for inp in r['inputs']:
    assert held[inp['path']]['sha256']==inp['sha256']
own={}
deps={}
ext={}
objs={}
direct={}
imports={'src/game/game.def':seal(root/'src/game/game.def')}
for i,g in enumerate(groups):
    alias=aliases[g['headers']] if 'headers' in g else {}
    names=g['sources']
    rsp(obj/f'compile-{i}.rsp',recipe(g,tree,obj/'dependencies',names))
    for k in names:
        assert k not in own and k in target['objects']
        own[k]=i
        name=Path(k).name
        dep=obj/'dependencies'/(name+'.json')
        source,local_names,external=local(dep,tree)
        assert k.lower()==source
        ext.update(external)
        used={case[n]:alias.get(case[n],case[n]) for n in local_names}
        for path,real in used.items():
            imports[real]=check(real,root/real)
            if path not in rest and real==path:assert imports[real]==held[path]
        deps[k]=dict(group=i,inputs=used,external=aggregate(external),depfile=seal(dep))
        path=obj/(Path(k).stem+'.obj')
        assert path.stat().st_size>0
        objs[k]=seal(path)
        direct[k]=path
assert set(own)==set(target['objects']) and sorted(direct.values())==sorted(obj.glob('*.obj'))
assert len(list((obj/'dependencies').glob('*.json')))==60
rsp(obj/'link.rsp',link(direct,dll))
for inp in r['inputs']:
    assert sorted(inp['consumers'])==sorted(Path(k).name+'.json'for k in deps if inp['path'] in deps[k]['inputs'].values())
affected={f:sorted(k for k in deps if f in deps[k]['inputs'].values()) for f in (aim,weight)}
assert affected=={aim:[host],weight:[host]} and own[host]==1
assert set((host,aim,weight))<=set(deps[host]['inputs'])
assert all(k==v for k,v in deps[host]['inputs'].items())
log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
warnings=len(re.findall(rb'warning C\d+:',log))
assert warnings==r['warnings'] and b'C4013' not in log
rep=dict(experiment='E0661',integration_parent=parent,ordinary=original,src=rev(parent+':src'),tools=rev(parent+':tools'),
   old_dll=seal(dll),abi=abi,prior_check=r['ABI_result'],translation_units=len(own),warnings=warnings,objects=aggregate(objs),
   frozen_src=aggregate(held),files=len(held),dependencies=aggregate(deps),inputs=aggregate(imports),local_inputs=len(imports),
   external=aggregate(ext),external_files=len(ext),changed_consumers=affected,consumer_files=len(deps[host]['inputs']),
   groups=[dict(units=len(g['sources']),headers=g.get('headers'),flags=g['flags']) for g in groups],
   excluded_test=check(test,root/test),result='eligible for control relink only')
write(w/'retained.json',dict(frozen=held,objects=objs,dependencies=deps,inputs=imports,external=ext))
write(w/'PRIOR.json',rep)
print(len(own),len(imports),len(ext),affected,warnings,rep['consumer_files'])
