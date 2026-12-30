"""Enable A06 on the only consuming TU. Leave the first, unselected output intact."""
from pathlib import Path
import runpy,subprocess,sys,json,hashlib,re
w=Path('build/native-game-runtime/iteration-0647').resolve()
e=Path(__file__).parent
verifying=__name__=='verify'
g=runpy.run_path(str(e/'game.py'),run_name='verify')
read,pin,seal,rsp,local=[g[k]for k in ('read','pin','seal','rsp','local')]
stage=w/'game-a06'
directory=stage/'obj/game'
deps=directory/'dependencies'
exe=stage/'bin/qagamex86.dll'
source='src/game/gsc_host/g_cod1_gsc_test.c'
obj='g_cod1_gsc_test.obj'
old=g['record']
token=b'[A06 G] %s n=%llu j=%u total=%u lost=%u'
assert seal(g['exe'])['sha256']=='e95deef7c7b02940693eb23e4b9f18502bdbc0f36a9c303d449bda21275c0dae'
assert token not in g['exe'].read_bytes() and token not in (g['directory']/obj).read_bytes()
a=read(e/'audio-a09/CLOSURE.json')['compile'][source]
assert a['flags'][-1]=='/DCODPORT_A06=1' and not a['redirect']
s=g['s']
flags=['/I'+str(s/k[2:]) if k.startswith('/I') else k for k in a['flags']]
assert flags[:-1]+['/MP2','/sourceDependencies',str(g['deps'])]+[str(s/k)for k in g['sources']if k!=g['spawn']]==g['compile_args']
assert set(a['files'])==g['individual'][source] and len(a['files'])==280
assert all(seal(s/k)==g['updated'][k] for k in a['files'])
for k in g['individual']:
    if k==source:continue
    assert not set(g['individual'][k])&{n for n in a['files'] if 'g_cod1_loop_' in n and 'host.inc' in n}
args=flags+['/sourceDependencies',str(deps),str(s/source)]
obj0=str(g['directory']/obj)
new=str(directory/obj)
args_link=[new if x==obj0 else '/OUT:'+str(exe) if x=='/OUT:'+str(g['exe']) else x for x in g['flags']]
assert sum(x!=y for x,y in zip(g['flags'],args_link))==2
pathset=[Path(x) for x in args_link if x.endswith('.obj') and x!=new]
assert len(pathset)==len(set(pathset))==59
prior={p.name:seal(p) for p in pathset}
assert prior=={**g['reused'],**{k:h for k,h in old['rebuilt'].items() if k!=obj}}
if not verifying:
    deps.mkdir(parents=True)
    exe.parent.mkdir()
    run=runpy.run_path(str(g['builder']))['run']
    run("cl.exe",args,directory,'compile')
    run("link.exe",args_link,directory,'link')
rsp(directory/'compile.rsp',args)
rsp(directory/'link.rsp',args_link)
assert list(deps.iterdir())==[deps/'g_cod1_gsc_test.c.json']
assert local(deps/'g_cod1_gsc_test.c.json',s)==(source,g['individual'][source])
assert {p.name:seal(p)for p in pathset}==prior
raw=(directory/'compile.log').read_bytes()+(directory/'link.log').read_bytes()
assert not any(k in raw for k in (b'error C',b'error D',b'error LNK',b'warning LNK'))
assert g['prior_base']['tags'](raw,False)=={'C4005':1}
assert b'winbase.h(847): warning C4005: INFINITE:' in raw
assert token in (directory/obj).read_bytes() and token in exe.read_bytes()
for tag in (b'[E0649 birth]',b'[E0649 peer]',b'[E0649 assign]',b'[M07 I]',b'[M13]',b'[M15 area]',b'[X11]',b'[X12]'):
    assert tag in exe.read_bytes(),tag
tests={}
for label,driver,extra in [('GAME','abi.exe',[]),('PAIR','pair.exe',[g['exe'].parent/'cgamex86.dll'])]:
    path=g['base']/driver
    assert seal(path)==g['replay']['tests'][label]['driver']
    dst=w/('ABI_A06_'+label+'.txt')
    if not verifying:
        r=subprocess.run([path,exe,*extra],capture_output=True,timeout=60,check=True)
        assert not r.stderr
        with dst.open('xb') as f:f.write(r.stdout)
    assert seal(dst)==old['tests'][label]
    tests[label]=seal(dst)
record=dict(old)
record.update(artifacts={**old['artifacts'],exe.name:seal(exe)},rebuilt={**old['rebuilt'],obj:seal(directory/obj)},tests=tests,
              audio_build=dict(source=source,added=a['flags'][-1],dependencies=len(a['files']),reused=g['aggregate'](prior),objects=len(prior),
                  warnings={'C4005':1},responses={k:seal(directory/(k+'.rsp'))for k in ('compile','link')},
                  original=old['artifacts'][exe.name],original_marker=False,enabled_marker=True,compile_and_link=pin(raw)))
buf=(json.dumps(record,indent=2,sort_keys=True)+'\n').encode()
p=w/'GAME_A06.json'
if not verifying:
    with p.open('xb') as f:f.write(buf)
assert p.read_bytes()==buf
print('A06 GAME',len(prior),seal(exe))
