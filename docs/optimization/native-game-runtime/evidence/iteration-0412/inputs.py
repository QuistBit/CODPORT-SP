from pathlib import Path
import json,hashlib,subprocess
w=Path('build/native-game-runtime/iteration-0412').resolve()
s=(w.parent/'iteration-0411/candidate-src').resolve()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(*a):return subprocess.check_output(['git',*a])
def read(k):return json.loads((w/(k+'.json')).read_bytes())
r={'inputs':{},'builds':{},'methods':read('plain-result')}
assert r['methods']==read('asan-result')
for k in ['uninterrupted','stop','no-owner']:
    assert read(k)['trace_sha256']==r['methods'][k][1]==pin((w/(k+'.bin')).read_bytes())['sha256']
    assert (w/(k+'.bin')).read_bytes()==(w/('port-'+k+'.bin')).read_bytes()
for k in ['plain','asan']:
    data=read(k)['Data']
    files=[Path(data['Source'])]+[Path(p) for p in data['Includes']]
    system={}; local={}
    for p in files:
        b=p.read_bytes()
        if p.is_relative_to(s):
            name=p.relative_to(s).as_posix()
            assert b.replace(b'\r\n',b'\n')==git('show','71acaecc12f98501656a0a4c22b5b636dfa89b30:'+name)
        elif p.is_relative_to(w):
            name=p.name
        else:
            system[p.as_posix().lower()]=pin(b)
            continue
        local[name]=pin(b)
    if r['inputs']:assert local==r['inputs']
    r['inputs']=local
    log=(w/(k+'.log')).read_bytes()
    assert log.count(b'C4090')==1 and b'cod1_actor_clock_ranges46.h(22)' in log
    r['builds'][k]={'exe':pin((w/(k+'.exe')).read_bytes()),'system_count':len(system),
                    'system_set':pin(json.dumps(system,separators=(',',':'),sort_keys=True).encode()),
                    'project_count':len(local),'log':pin(log)}
(w/'INPUTS.json').write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
print(len(local),len(system),r['builds']['plain']['exe'])
