"""E0607. One changed sound TU, the same 61 ENGINE peers and three libraries."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0605'
stage=w/'game-fields'
tree=stage/'inputs'
base=w.parent/'iteration-0604'
s=w/'candidate-src'
obj=w.parent/'iteration-0602/sample-sound/obj'
directory=stage/'obj'
deps=directory/'dependencies'
exe=stage/'bin/WolfSP.exe'
verify=__name__=='verify'
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def old(n,f):
    p=ev/f'iteration-{n:04d}'/f
    b=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(p.parent/'MANIFEST.json')['files'][f],f
    return b
def put(p,b):
    if verify:assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())

source=read(w/'source.json')
approved=json.loads(old(604,'BUILD_INPUTS.json'))
assert approved['experiment']=='E0606' and approved['source']['after']==source['before']
assert source['after']['sha256']=='92f2cb52dd3d02bb2e7b5f108cf990b857d916ed051d4e9e903049ba43120a8c'
changed=set(source['changes'])
assert changed=={'src/client/snd_cod1_ambient.inc','src/client/snd_dma.c'}
assert seal(obj.parent/'bin/WolfSP.exe')==approved['artifacts']['WolfSP.exe']
assert approved['targets']['wolf']['tu']==62 and approved['targets']['wolf']['warnings']==11
assert sum(v['tu'] for v in approved['targets'].values())==299
for k in ('tools/windows-x86.json','tools/windows-headers.json','tools/build_windows.py','tools/build_windows.ps1'):
    location=w.parent/'iteration-0602/sample-lf' if k.startswith('tools/build_') else s
    assert seal(location/k)==approved['inputs'][k],k
tools=read(s/'tools/windows-x86.json')
recipe=tools['wolf']
g=recipe['compile'][2]
sources=['src/client/snd_dma.c']
assert set(sources)<=set(g['sources']) and g['headers']=='118C'
headers={k.lower():v.lower() for k,v in read(s/'tools/windows-headers.json')[g['headers']].items()}
catalog=read(base/'wolf-inputs.json')
assert aggregate(catalog)==approved['targets']['wolf']['revision_aware_inputs']
assert len(catalog)==301 and changed<=catalog.keys()
for k,h in catalog.items():
    assert seal(base/'candidate-src'/k)==h,k
    assert seal(s/k)==source['changes'].get(k,h),k
def locals_of(file,inputs):
    data=read(file)['Data']
    names=set()
    for k in [data['Source']]+data['Includes']:
        f=Path(k).resolve()
        if f.is_relative_to(inputs):names.add(f.relative_to(inputs).as_posix().lower())
        else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return names

affected={}
for n,t in approved['targets'].items():
    deps0=list((obj/n/'dependencies').glob('*.json'))
    assert len(deps0)==t['tu']
    for p in deps0:
        local=locals_of(p,obj/'inputs')
        hits=changed&local
        if hits:affected[n+'/'+p.name]=sorted(hits)
assert affected=={'wolf/snd_dma.c.json':sorted(changed)}
needed=locals_of(obj/'wolf/dependencies/snd_dma.c.json',obj/'inputs')
items={}
for k in sorted(needed):
    revision=headers.get(k,k)
    items[k]=(s/revision).read_bytes()
    assert pin(items[k])==source['changes'].get(k,catalog[revision]),k
for k,b in items.items():put(tree/k,b)
original={k:catalog[headers.get(k,k)] for k in sorted(needed)}
patched={k:pin(b) for k,b in items.items()}
assert {k for k in patched if patched[k]!=original.get(k)}==changed
if not verify:
    deps.mkdir(parents=True)
    exe.parent.mkdir()
previous=read(base/'reused.json')
prior=json.loads(old(604,'PCM.json'))
assert aggregate(previous)==prior['reused']
assert seal(base/'pcm/obj/win_snd.obj')==prior['rebuilt']['win_snd.obj']
for k,h in previous.items():assert seal(obj/k)==h,k
assert seal(obj/'wolf/win_snd.obj')!=seal(base/'pcm/obj/win_snd.obj')

assert len(recipe['objects'])==len({Path(k).stem for k in recipe['objects']})==62
objects=[Path(k).stem+'.obj' for k in recipe['objects']]
rebuilt={Path(k).stem+'.obj' for k in sources}
libs=[flag[1:] for flag in recipe['link'] if flag.startswith('@') and flag!='@objects']
assert libs==['renderer','botlib','splines']
reused={'wolf/'+k:seal(obj/'wolf'/k) for k in objects if k not in rebuilt}
for name in libs:
    key=name+'/'+tools[name]['output']
    reused[key]=seal(obj/key)
assert len(reused)==64
write(w/'reused.json',reused)
builder=ev/'iteration-0101/build_proposal_game.py'
assert seal(builder)==approved['inputs']['build_proposal_game.py']
def link_object(name):return str((directory if name in rebuilt else obj/'wolf')/name)
flags=[]
for flag in recipe['link']:
    if flag=='@objects':flags.extend(link_object(name) for name in objects)
    elif flag.startswith('@'):flags.append(str(obj/flag[1:]/tools[flag[1:]]['output']))
    else:flags.append(flag)
compiler=['/I'+str(tree/k[2:]) if k.startswith('/I') else k for k in g['flags']]+['/MP2']
args=(obj/'wolf/compile-2.rsp').read_text('utf-16')
assert args.split(' /sourceDependencies')[0]==' '.join(compiler)
old_link=(obj/'wolf/link.rsp').read_text('utf-16').strip()
assert old_link.count(str(obj/'wolf/snd_dma.obj'))==1
expected=old_link.replace(str(obj/'wolf/snd_dma.obj'),str(directory/'snd_dma.obj')).replace(str(obj.parent/'bin/WolfSP.exe'),str(exe))
assert expected==subprocess.list2cmdline(flags+['/OUT:'+str(exe)]), (expected[:146],expected[-146:])
if not verify:
    run=runpy.run_path(str(builder))['run']
    run("cl.exe",compiler+['/sourceDependencies',str(deps)]+[str(tree/k) for k in sources],directory,'compile')
    run("link.exe",flags+['/OUT:'+str(exe)],directory,'link')
log=(directory/'compile.log').read_bytes()+(directory/'link.log').read_bytes()
assert b'error C' not in log and b'C4013' not in log and b'C4098' not in log
used=set()
assert {p.name for p in deps.glob('*.json')}=={Path(k).name+'.json' for k in sources}
for p in deps.glob('*.json'):used |= locals_of(p,tree)
assert used==set(patched),(used-set(patched),set(patched)-used)
for k,h in patched.items():assert seal(tree/k)==h
assert all(seal(obj/k)==v for k,v in reused.items())
assert seal(exe)!=approved['artifacts']['WolfSP.exe']
assert log.count(b'warning ')==0,log[-512:]
pcm=w/'pcm/bin/WolfSP.exe'
if not verify:(w/'pcm/obj').mkdir(parents=True);pcm.parent.mkdir()
old_win=str(obj/'wolf/win_snd.obj')
assert flags.count(old_win)==1
alt=[str(base/'pcm/obj/win_snd.obj') if k==old_win else k for k in flags]
if not verify:run("link.exe",alt+['/OUT:'+str(pcm)],w/'pcm/obj','link')
extra=(w/'pcm/obj/link.log').read_bytes()
assert b'error' not in extra and b'warning ' not in extra
assert seal(pcm)!=seal(exe) and seal(pcm)!=prior['engine']
assert seal(base/'pcm/obj/win_snd.obj')==prior['rebuilt']['win_snd.obj']
for k,h in approved['artifacts'].items():
    if k!='WolfSP.exe':
        assert seal(base/'game-fields/bin'/k)==h
        put(exe.parent/k,(base/'game-fields/bin'/k).read_bytes())
new_catalog={**catalog,**source['changes']}
write(w/'wolf-inputs.json',new_catalog)
for n in approved['targets']:
    if n=='wolf':continue
    checked=read(base/(n+'-inputs.json'))
    assert aggregate(checked)==approved['targets'][n]['revision_aware_inputs']
    for k,h in checked.items():assert seal(s/k)==h,k
    put(w/(n+'-inputs.json'),(base/(n+'-inputs.json')).read_bytes())
record=dict(experiment='E0607',engine_source='E0607',game_source='E0606',engine=seal(exe),pcm=seal(pcm),
    base_engine=approved['artifacts']['WolfSP.exe'],changed=source['changes'],affected=affected,
    input_count=len(patched),inputs=aggregate(patched),original=aggregate(original),
    reused=aggregate(reused),engine_tu=62,compiled=1,linked_old_objects=61,libraries=libs,
    compile_and_link=pin(log),warnings=log.count(b'warning '),full_catalog=aggregate(new_catalog),
    responses={k:seal(directory/(k+'.rsp')) for k in ('compile','link')},
    rebuilt={k:seal(directory/k) for k in sorted(rebuilt)},legacy_ring=prior['rebuilt'],
    diagnostic_link=seal(w/'pcm/obj/link.rsp'),diagnostic_log=pin(extra))
write(w/'ENGINE.json',record)
print('ENGINE',len(patched),record['warnings'],record['engine']['sha256'],record['pcm']['sha256'])
