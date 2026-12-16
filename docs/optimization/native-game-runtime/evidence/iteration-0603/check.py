from pathlib import Path
import runpy,json,hashlib,sys
source=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def seal(p):
    return '\n'.join(k.rstrip() for k in text(p).rstrip().splitlines())
def run(p):return runpy.run_path(str(p),run_name='verify')
archive=run(source/'inputs_archive.py')
w=archive['w']
for name in list(archive['mapping'])+['prepare.py','QUESTION.txt','inputs_archive.py','check.py','ABI_PAIR.txt','ABI_GAME.txt','source.json']+["reader_vm.inc","reader_session.inc","reader_api.inc","reader_game.inc","reader_refs.inc","reader_node.inc","reader_view.inc"]:
    assert seal(w/name)==seal(source/name),name
cfg=run(source/'prepare.py')
prev=cfg['prev']
ev=Path('docs/optimization/native-game-runtime/evidence')
study,integ=cfg['study'],cfg['integ']
pin,agg=cfg['pin'],cfg['aggregate']
def hashOf(p):return pin(p.read_bytes())
def old(n,f):return json.loads(cfg['prior'](n,f))
assert old(602,'BUILD_INPUTS.json')==cfg['b'] and old(602,'OWNER_STUDY.json')==read(prev/'OWNER_STUDY.json')
for k in ('study.py','study_bind.inc','study_measure.inc','study_bench.c','study_vm.c','study_session.c','study_control.txt','study_cost.txt','study_run.cmd'):
    assert seal(prev/k)==seal(ev/'iteration-0602'/k)
control=old(602,'OWNER_STUDY.json')['baseline']
raw=study/'evaluate.py'
assert pin(raw.read_bytes())==dict(bytes=5881,sha256='9d917303aefc2e613e628d16f733d90bc48b1c480bbcb7dc8ec63b43b097a533')
assert pin((study/'PILOT.json').read_bytes())==dict(bytes=15848,sha256='76f6296da2932a9bcb117669251ce9cdb6f987a4518551b3c5b76133db0e6e22')
later={'bound.txt':dict(bytes=126,sha256='3c0ab38cb37fb5196e80b9e501b033cb4856e3502c5718ea5df39ed9dba801c2'),
       'links.txt':dict(bytes=580,sha256='b5641d7c70b759cf39fb78214b3e6a3e378c476ab52bf89c15e0edfbe832b660')}
earlier=read(source/'PILOT.json')['integration_checks']['outputs']
assert set(earlier)=={'headers.txt','items.txt','profile_b.txt','profile_d.txt','profile_e.txt','profile_i.txt'}
assert {p.name:hashOf(p)for p in integ.glob('*.txt')}=={**earlier,**later}
# The original audit predates the two separate link controls.
selector="for f in integ.glob('*.txt')"
assert text(raw).count(selector)==1
audit=text(raw).replace(selector,selector+" if f.name not in ('bound.txt','links.txt')")
check=w/'pilot_check.py'
if not check.exists() and source.resolve()==w.resolve():
    with check.open('xb') as f:f.write(audit.encode('utf-8'))
assert check.read_bytes()==audit.encode('utf-8')
pilot=run(check)['result']
assert json.loads(json.dumps(pilot))==read(source/'PILOT.json')
times=run(integ/'timing.py')['report']
assert times==read(source/'TIMING.json')
pa=run(integ/'check_pair.py')['report']
assert pa==read(source/'PAIRED_BUILD.json')
consumer=run(integ/'consumers.py')['report']
assert json.loads(json.dumps(consumer))==read(source/'CONSUMERS.json')
assert pa['paired']==read(source/'PAIRED_SET.json') and pa['source_set']==cfg['aggregate'](cfg['after'])
assert not pa['production_build'] and pa['protocol']==61 and pa['abi']==[85,61]
prior=old(589,'BUILD_INPUTS.json')
saved=old(602,'BUILD_INPUTS.json')
assert saved['artifacts']['qagamex86.dll']['sha256']!='5242eb4caff4c392d72d38c99d282b8fdb895e7bb8ed3826d96b498248d49def'
paired=cfg['paired']
for k in pa['artifacts']:
    assert hashOf(paired/'bin'/k)=={name:pa['artifacts'][k][name] for name in ('bytes','sha256')}
for k in consumer:
    assert hashOf(w.parent/'iteration-0589/game-fields/bin'/k)==prior['artifacts'][k]==saved['artifacts'][k]==consumer[k]['previous']
artifacts=dict(saved['artifacts'])
artifacts['qagamex86.dll']=hashOf(w/'game-fields/bin/qagamex86.dll')
assert artifacts['qagamex86.dll']['sha256']=='5242eb4caff4c392d72d38c99d282b8fdb895e7bb8ed3826d96b498248d49def'
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
assert text(w/'ABI_PAIR.txt')==text(prev/'ABI_PAIR.txt')
approved=read(source/'source.json')
records=read(w/'game-inputs.json')
assert len(records)==1070 and all(hashOf(cfg['root']/k)==v for k,v in records.items())
targets=dict(game=dict(tu=60,local_inputs=len(records),revision_aware_inputs=agg(records),warnings=2084))
for key,t in prior['targets'].items():
    if key=='game':continue
    values=read(w.parent/'iteration-0589'/(key+'-inputs.json'))
    assert t['revision_aware_inputs']==agg(values)
    for k,v in values.items():assert hashOf(cfg['root']/k)==v
checks=dict(saved['inputs'])
for k in ('tools/windows-headers.json','tools/windows-x86.json'):assert checks[k]==hashOf(cfg['root']/k)
for k in ('abi.exe','pair.exe'):assert checks[k]==pa['tools'][k]
trial=run(integ/'patches.py')
assert trial['plan']==read(source/'plan.json')
assert trial['plan']['normalized']==pa['paired']['normalized_inputs']
rep=run(integ/'portable/replay.py')
assert rep['record']==trial['plan']
assert len(rep['actual'])==1992
assert all(pin((prev/'paired-lf'/k).read_bytes())==v for k,v in rep['actual'].items())
bundle=integ/'CODPORT-SP-E0605-build-inputs.zip'
assert hashOf(bundle)==dict(bytes=567835,sha256='2a5a61e05bcb717004d8cd5a5125b344c178695d5bb8ee7c499addce42eaab8b')
import zipfile
with zipfile.ZipFile(bundle) as z:
    assert not z.testzip() and len(z.namelist())==9
    for k in z.namelist():assert z.read(k)==(integ/'portable'/k).read_bytes()
components={}
for src,dst in [('pilot','plain'),('asan','asan')]:
    p=pilot['paired'][src]
    assert p['calls']==control['calls'] and p['logs']['correct']==control['logs']['correct']
    components[dst]=dict(inputs=p['actual_inputs'],count=p['input_count'],output=p['logs']['correct'],
        warnings=sum(p['warnings'].values()),by_code=p['warnings'],binary=p['binary'],objects=p['objects'])
assert components['plain']['inputs']==components['asan']['inputs']
summary=times['summary']
assert summary['A']['pairs']==summary['B']['pairs']==96
assert summary['A']['full_checks_per_pair']==144 and summary['B']['full_checks_per_pair']==4
assert summary['A']['bytes_per_side_per_pair']==36*summary['B']['bytes_per_side_per_pair']
assert len(pa['paired']['protected_files'])==18
assert read(source/'LINKS.json')['targets']['wolf']['rc']==1120
observed=dict(witness_checks=[144,4],controller_profiles=69,sizes_checked=[256,512,8192],rows_checked=[5,1057,2048],
    operation_totals=pilot['paired']['pilot']['native_comparison'],timing=summary,paired_units=sum(k['units'] for k in pa['targets'].values()),
    paired_warnings=sum(k['warnings']for k in pa['targets'].values()),extra_tests=pilot['integration_checks'],
    paired_hashes=pa['artifacts'],common_without_client_linked=False,private_copy_patched=True,live_time_measured=False,
    private_input_kit=hashOf(bundle),normalized_replay=trial['plan']['normalized'],replayed_files=len(rep['actual']))
result=dict(experiment='E0605',parent='ab1047a91f88a774df3a2c37545b008bb41bbd0c',source=approved,artifacts=artifacts,targets=targets,
    reused_targets=saved['reused_targets'],components=components,abi=pa['abi'],protocol=61,total_units=60,warnings=2084,observed=observed,inputs=checks,
    build_origin='E0604 owner-study, independent compiler inputs in paired-lf. Copy of paired/bin/qagamex86.dll, same 60 objects, paired consumer modules checked separately.',
    compiled_with_parent=pa['parent'])
p=w/'BUILD_INPUTS.json'
if not p.exists() and source.resolve()==w.resolve():p.write_bytes((json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
assert read(p)==json.loads(json.dumps(result))
print(result['source']['after']['sha256'],observed['paired_units'],observed['paired_warnings'],observed['witness_checks'])
