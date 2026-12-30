from pathlib import Path
import runpy,re,json,hashlib,sys
source=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
def run(p):return runpy.run_path(str(p),run_name='verify')
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def seal(p):return '\n'.join(k.rstrip()for k in text(p).rstrip().splitlines())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(p):return pin(p.read_bytes())
def agg(o):return pin(json.dumps(o,separators=(',',':'),sort_keys=True).encode())
def old(n,f):
 p=ev/f'iteration-{n:04d}'/f
 r=p.read_bytes().replace(b'\r\n',b'\n')
 assert pin(r)==read(p.parent/'MANIFEST.json')['files'][f]
 return json.loads(r)
archive=run(source/'inputs_archive.py')
w=archive['w']
for name in list(archive['mapping'])+['prepare.py','QUESTION.txt','inputs_archive.py','check.py','ABI_PAIR.txt','ABI_GAME.txt','source.json']:
    assert seal(w/name)==seal(source/name),name
cfg=run(source/'prepare.py')
a=cfg['a']
receipt=run(a/'review.py')['final']
results=run(a/'proofs.py')['report']
assert read(source/'BUILD.json')==receipt and read(source/'TESTS.json')==results
earlier=old(602,'ENTRY.json')
assert earlier['failed']['script_line']==1568 and earlier['failed']['phase']=='prepare' and earlier['reaped']
prior=old(603,'BUILD_INPUTS.json')
assert prior==cfg['b'] and prior['source']['before']==earlier['source_set']
assert prior['observed']['witness_checks']==[144,4]
approved=read(source/'source.json')
assert receipt['source']==results['sources']=={k:approved[k]for k in ('before','after','changes')}
assert len(approved['changes'])==17 and approved['before']==prior['source']['after']
assert len(cfg['after'])==1949
assert receipt['paired']['files']==1999
assert receipt['paired']['normalized']['sha256']=='4afd5cede84f3dd67275d78e68be35f4fa80e3978093cc9d3759ece3c4835242'
assert receipt['service']==results['service']
assert agg(receipt['service'])['sha256']=='24822275daf1f59ff320829d3ad74b7fda6a794e0a3b6b52f3ff9610bfa53dd8'
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
targets=receipt['targets']
s=cfg['root']
for k,v in targets.items():
    record=read(w/(k+'-inputs.json'))
    assert agg(record)==v['revision_aware_inputs']
    assert all(digest(s/f)==h for f,h in record.items())
    assert len(record)==v['local_inputs']
    assert len(list((w/'game-fields/obj'/k/'dependencies').glob('*.json')))==v['tu']
artifacts=receipt['artifacts']
assert artifacts['qagamex86.dll']['sha256']=='cdf31323238f61d26133852d53491915a6e7cf97712bb860ee797120de99409a'
assert artifacts['WolfSP.exe']['sha256']=='0ae827d5ee121016bec7b43980baf266876b41c1aff0d1e87d28cde645a4128e'
assert artifacts['cgamex86.dll']['sha256']=='3ec19009a8d162cc5f4023a5a0d8e16b921dd6e3bf1153baabb399cf5bedd46b'
assert all(digest(w/'game-fields/bin'/k)==v for k,v in artifacts.items())
checks=dict(receipt['tools'])
for k in ('tools/windows-headers.json','tools/windows-x86.json'):
    norm=pin((s/k).read_bytes().replace(b'\r\n',b'\n'))
    assert checks[k]==norm
    checks[k]=digest(s/k)
checks['build_proposal_game.py']=digest(ev/'iteration-0101/build_proposal_game.py')
assert checks['build_proposal_game.py']==prior['inputs']['build_proposal_game.py']
assert all(checks[k]==prior['inputs'][k] for k in ('abi.exe','pair.exe'))
components=results['components']
observed=results['observed']
assert observed['wraps']==2 and observed['verified']==290703 and observed['previous_refusal']
assert sum(t['tu']for t in targets.values())==299
out=dict(experiment='E0606',parent='e3d8637d7985d3ea4d7a3a504ea6bb9de393a318',source=approved,artifacts=artifacts,targets=targets,components=components,
    abi=receipt['abi'],protocol=61,total_units=299,warnings=receipt['warnings'],observed=observed,inputs=checks,
    build_origin='Rechecked E0604 owner-study inputs and Windows PowerShell complete build in sample-sound, paired with the local files from E0605. Input driver build_proposal_game.py verified for observation only.',
    compiled_with_parent=receipt['parent'],common_protocol='c1o v3, v4 and resident spatial auto v5. No syscall or struct size change.')
p=w/'BUILD_INPUTS.json'
if not p.exists() and source.resolve()==w.resolve():p.write_bytes((json.dumps(out,indent=2,sort_keys=True)+'\n').encode())
assert read(p)==json.loads(json.dumps(out))
print(approved['after']['sha256'],out['total_units'],out['warnings'],observed['verified'])
