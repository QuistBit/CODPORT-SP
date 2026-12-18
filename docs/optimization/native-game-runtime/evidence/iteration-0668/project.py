from pathlib import Path
import json, hashlib, subprocess, re, sys, os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0668'
where=Path(__file__).resolve().parent
parent='de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49'
active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
proposal='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
old='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
prev='9ac023f63f760d4de3f3733bccf8baa3caafea53'
lab=w/'lab'
worker=lab/'build/worker'
def git(*args):return subprocess.check_output(['git',*args])
def value(*args):return git(*args).decode().strip()
def rev(item):return value('rev-parse',item)
def hashbytes(data):return hashlib.sha256(data).hexdigest()
def pin(data):return dict(bytes=len(data),sha256=hashbytes(data))
def seal(path):return pin(path.read_bytes())
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def lf(data):return data.replace(b'\r\n',b'\n')
def read(path):return json.loads(path.read_bytes())
def put(path,data):
    if path.exists():assert path.read_bytes()==data,path
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
def write(path,record):put(path,(json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert value('branch','--show-current')=='optimization/native-game-runtime'
    assert not git('status','--porcelain')
def historic(n,name):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/name).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][name],name
    return json.loads(data)
prior=historic(667,'BUILD_INPUTS.json')
source=historic(666,'BUILD_INPUTS.json')
assert active==rev(parent+':src')==rev(prev+':src')==source['src_tree']==prior['src_tree']
assert tools==rev(parent+':tools')==source['tools_tree']==prior['tools_tree']
assert proposal==prior['proposed_src']==source['proposed_src']
assert prior['game']==source['game'] and not prior['integrated'] and not prior['gameplay_accepted']
assert prior['whole_training'] and not prior['matched_work'] and not prior['animation_equivalence']

import argparse
parser=argparse.ArgumentParser(description='Create text projections. Does not compile or run any of the predecessors.')
parser.add_argument('destination',nargs='?',type=Path,default=lab)
opt=parser.parse_args()
lab=opt.destination.resolve()
assert lab.is_relative_to((root/'build/native-game-runtime/iteration-0668').resolve())
assert not lab.exists()
worker=lab/'build/worker'
support=read(where/'SUPPORT.json')
assert support['parent']==parent and support['src']==active
assert value('diff','--name-only',old,parent,'--','src').splitlines()==support['changed_from_x87']
for f,q in support['inputs'].items():
    raw=lf((where/f).read_bytes())
    assert blob(raw)==q['blob'] and pin(raw)=={k:q[k] for k in ('bytes','sha256')}
    put(lab/'proof'/f,raw)
assert support['question']==pin(lf((where/'QUESTION.txt').read_bytes()))
proof=lab/'proof'
steps=[]
def run(f,*args):
    res=subprocess.run([sys.executable,'-I','-B',proof/f,*args],cwd=lab,capture_output=True,timeout=90)
    print(f,res.returncode,lf(res.stdout)[-136:],res.stderr[-560:],flush=True)
    steps.append(dict(file=f,exit_code=res.returncode,output=pin(lf(res.stdout)),error=pin(lf(res.stderr))))
    assert res.returncode==0 and not res.stderr, f
def once(text,first,second):
    assert text.count(first)==1,first
    return text.replace(first,second)
def generate(file,text):
    put(proof/file,text.encode())
    return file
# The two historical path lists were compared on intake. No supply of object files.
paths=[k.removeprefix('candidate-src/') for k in support['paths']]
assert len(paths)==len(set(paths))==391 and sorted(paths)==paths
assert not set(paths).intersection(support['changed_from_x87'])
assert all(re.fullmatch(r'src/[a-zA-Z0-9._/-]+',p) and '..' not in p for p in paths)
builder=(proof/'x87/inputs.py').read_text('utf-8')
builder=builder[:builder.index('old,out=')]+"out=Path(sys.argv[1])\npaths="+repr(paths)+"\n"+builder[builder.index('assert {k for k in paths'):]
run(generate('x87/materialize.py',builder),worker/'x87')
assert hashbytes((worker/'x87/inputs.json').read_bytes())=='0e672b266200ddb6e884704c267ab7e84ba82c2e2ac2b147477abe9a86625832'
stand=worker/'x87/stand'
run('x86/prepare_test.py',stand)
run('x87/prepare.py',stand)
run('x99/origin.py')
run('x93/prepare.py',worker/'x93/attempt2')
(worker/'x99').mkdir()
run('x99/prepare.py',worker/'x99/b')
# X100 refers to X99's compiler report only in its post-build branch. Generate
# just the text. The actual dependency set of the combined unit is checked separately.
x100=(proof/'x100/prepare.py').read_text('utf-8')
x100=once(x100,"pins=json.loads((prior/'deps.json').read_bytes())['Data']['Includes']","assert len(sys.argv)==2")
x100=x100[:x100.index("else:\n    for name,val in files.items():")]
(worker/'x100').mkdir()
run(generate('x100/text.py',x100),worker/'x100/c')
# Same extraction for the first-step fixture. No earlier executables or compiler logs needed.
x102=(proof/'x102/prepare.py').read_text('utf-8')
x102=x102[:x102.index('subprocess.run(')]+"assert len(sys.argv)==2\n"+x102[x102.index('raw=(base/'): ]
x102=x102[:x102.index("else:\n    for name,data in files.items():")]
(worker/'x102').mkdir()
run(generate('x102/text.py',x102),worker/'x102/a')
pins={}
for spec,sha in [('x93/attempt2','312f09da50059b6bed863d6f834ae412420468493ac13b546fdc1756f0478b31'),
 ('x99/b','c9de4f34052cf1bf35ca10c72a531d846df0e50728ee5d235dc852417ae90eb6'),
 ('x100/c','db361c7187f54c095d4bc79c85de35a3da36e8beecd63421c79dd727a78c942b'),
 ('x102/a','a683c02d945b5e593ce6609333eeb591f26e53aca9c9f54f7c2ae8d7684ef112')]:
    p=worker/spec/'probe.c'
    assert seal(p)['sha256']==sha,(spec,seal(p))
    pins[spec]=seal(p)
inventory={f.relative_to(lab).as_posix():seal(f) for f in lab.rglob('*') if f.is_file()}
write(lab/'PROJECTION.json',dict(steps=steps,fragments=pins,inputs=inventory,src=active,parent=parent))
print('PASS',len(inventory),'inputs, bound',len(pins),'text projections')
