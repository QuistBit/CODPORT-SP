"""Reproduce the collision and SERVER compilation views of the Windows build."""
from pathlib import Path
import json,subprocess,hashlib
w=Path('build/native-game-runtime/iteration-0623').resolve()
s=w/'candidate-src'
out=w/'native'
source=w.parent/'iteration-0605/rebuilt/obj'
recipe=json.loads((s/'tools/windows-x86.json').read_bytes())['wolf']['compile']
revisions=json.loads((s/'tools/windows-headers.json').read_bytes())
verify=__name__=='verify'
def pin(b):return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,b):
    if verify:assert p.read_bytes()==b,p
    elif p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(b)
def compile_view(i):
    group=recipe[i]
    key=group['headers']
    assert key=={7:'541A',10:'541A',11:'118C',12:'413C'}[i]
    assert ('/fp:precise' if i==7 else '/fp:strict') in group['flags']
    root=out/key
    files=[root/f for f in group['sources']]
    a=group['flags']+['/MP2','/sourceDependencies',str(out/'deps')]+list(map(str,files))
    put(out/f'compile-{i}.rsp',subprocess.list2cmdline(a).encode('utf-16'))
    view=views.setdefault(key,{})
    def take(name):
        alt=revisions[key].get(name,name)
        data=(s/alt).read_bytes().replace(b'\r\n',b'\n')
        put(root/name,data)
        info={'source':alt,**pin(data)}
        assert view.setdefault(name,info)==info
    for target in files:
        p=source/'wolf/dependencies'/(target.name+'.json')
        info=json.loads(p.read_bytes())['Data']
        for filename in [info['Source']]+info['Includes']:
            f=Path(filename)
            if f.is_relative_to(source/'inputs'):
                take(f.relative_to(source/'inputs').as_posix().lower())
            else:assert 'windows kits' in filename or 'microsoft visual studio' in filename
    if key=='541A':
        for name in ('src/server/sv_cod1_point_sight.inc','src/qcommon/cm_cod1_point_sight.h',
                     'src/qcommon/v59/v59_point_sight.h'):take(name)
    return group
views={}
groups={i:compile_view(i)for i in [7,10,11,12]}
for i,name in [(7,'server.c'),(10,'cm.c')]:
    flags=groups[i]['flags']
    args=flags+['/I'+str(out/'541A/src'/k)for k in ('server','qcommon','game')]
    args+=['/sourceDependencies',str(out/'deps'),str(w/name)]
    put(out/(name+'.rsp'),subprocess.list2cmdline(args).encode('utf-16'))
put(w/'VIEWS.json',(json.dumps(views,sort_keys=True,indent=2)+'\n').encode())
if not verify:(out/'deps').mkdir(exist_ok=True)
print([(k,len(v))for k,v in views.items()])
