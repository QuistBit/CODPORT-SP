"""Rebuild just the platform output with the existing versioned PCM output."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0626'
stage=w/'pcm'
tree=stage/'inputs'
base=w.parent/'iteration-0624'
game=w
s=game/'candidate-src'
obj=base/'rebuilt/obj'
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
if not verify:assert not stage.exists()
candidate=json.loads(old(605,'BUILD_INPUTS.json'))
approved=json.loads(old(624,'REBUILT.json'))
assert approved['experiment']=='E0626' and read(base/'REBUILT.json')==approved
assert json.loads(old(624,'BUILD_INPUTS.json'))['abi']==[86,61]
assert seal(obj.parent/'bin/WolfSP.exe')==approved['artifacts']['WolfSP.exe']
assert approved['targets']['wolf']['tu']==62 and approved['targets']['wolf']['warnings']==11
game_data=read(w/'GAME.json')
assert game_data['abi']==[86,61] and game_data['artifacts']['WolfSP.exe']==approved['artifacts']['WolfSP.exe']
assert pin(b'\n'.join(p.read_bytes()for p in sorted((obj/'wolf').glob('*.log'))))==approved['targets']['wolf']['compiler_logs']
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    assert seal(s/k)==candidate['inputs'][k]==seal(base/'candidate-src'/k)
tools=read(s/'tools/windows-x86.json')
recipe=tools['wolf']
g=recipe['compile'][2]
sources=['src/win32/win_snd.c']
assert set(sources)<=set(g['sources']) and g['headers']=='118C'
headers={k.lower():v.lower() for k,v in read(s/'tools/windows-headers.json')[g['headers']].items()}
catalog=read(base/'wolf-inputs.json')
assert aggregate(catalog)==approved['targets']['wolf']['revision_aware_inputs']
assert len(catalog)==304 and catalog==read(w/'wolf-inputs.json')
for k,h in catalog.items():assert seal(s/k)==h,k
def locals_of(file,inputs):
    data=read(file)['Data']
    names=set()
    for k in [data['Source']]+data['Includes']:
        f=Path(k).resolve()
        if f.is_relative_to(inputs):names.add(f.relative_to(inputs).as_posix().lower())
        else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return names
needed=set()
for k in sources:
    needed |= locals_of(obj/'wolf/dependencies'/(Path(k).name+'.json'),obj/'inputs')
items={}
for k in sorted(needed):
    revision=headers.get(k,k)
    items[k]=(s/revision).read_bytes()
    assert pin(items[k])==catalog[revision],k
if not verify:
    assert not (w/'PCM.json').exists()
    deps.mkdir(parents=True)
    exe.parent.mkdir()
old_build=json.loads(old(329,'DIAGNOSTIC_BUILD.json'))
historical=old_build['compiles']['ENGINE']['exact_raw_changed_compiler_inputs']
win='src/win32/win_snd.c'
sink='src/win32/e0331_pcm.inc'
assert len(items)==13 and win in items and sink not in items
# E0331 recorded a single final CRLF. Its evidence blob is canonical LF.
raw=old(329,'e0331_pcm.inc')
assert raw.endswith(b'\n')
items[sink]=raw[:-1]+b'\r\n'
assert pin(items[sink])==historical[sink]
def change(name,a,b):
    data=items[name].decode('utf-8').replace('\r\n','\n')
    assert data.count(a)==1,(name,a)
    items[name]=data.replace(a,b).encode()
# Only replace the platform DMA output. Retain all E0626 mixer objects.
legacy=old(329,'build_voice_engine.py').decode()
fragment=legacy[legacy.index("change(win, '#include"):legacy.index('voice="src/client/snd_cod1_voice.inc"')]
exec(compile(fragment,'E0331 output insertions','exec'),dict(change=change,win=win))
assert pin(items[win])==historical[win]
assert pin(items[win])==json.loads(old(596,'PCM.json'))['changed'][win]
for k,b in items.items():put(tree/k,b)
original={k:catalog[headers.get(k,k)] for k in sorted(needed)}
patched={k:pin(b) for k,b in items.items()}
assert {k for k in patched if patched[k]!=original.get(k)}=={win,sink}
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
write(w/'engine-reused.json',reused)
builder=ev/'iteration-0101/build_proposal_game.py'
assert seal(builder)==candidate['inputs']['build_proposal_game.py']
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
assert old_link.count(str(obj/'wolf/win_snd.obj'))==1
expected=old_link.replace(str(obj/'wolf/win_snd.obj'),str(directory/'win_snd.obj')).replace(str(obj.parent/'bin/WolfSP.exe'),str(exe))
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
record=dict(experiment='E0628',engine_source='E0626',game_source='E0627',engine=seal(exe),
    base_engine=approved['artifacts']['WolfSP.exe'],changed={k:patched[k] for k in (win,sink)},
    input_count=len(patched),inputs=aggregate(patched),original=aggregate(original),
    reused=aggregate(reused),engine_tu=62,compiled=1,linked_old_objects=61,libraries=libs,
    compile_and_link=pin(log),warnings=log.count(b'warning '),
    responses={k:seal(directory/(k+'.rsp')) for k in ('compile','link')},
    rebuilt={k:seal(directory/k) for k in sorted(rebuilt)},legacy_ring=old_build['pcm_component'])
write(w/'PCM.json',record)
print('ENGINE',len(patched),record['warnings'],record['engine']['sha256'])
