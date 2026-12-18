"""Recheck source identities, event observations and earlier promotion receipts."""
import ast, argparse, json, runpy, subprocess, sys
from pathlib import Path
if not __debug__:raise RuntimeError('checks required')
where=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
mode=parser.add_mutually_exclusive_group(required=True)
mode.add_argument('--check',action='store_true')
mode.add_argument('--record-local',action='store_true')
parser.add_argument('--dll',type=Path)
parser.add_argument('--revision',help='Optional Git revision containing the accepted pair of source files')
opt=parser.parse_args()
ctx=runpy.run_path(str(where/'integration.py'))
def get(name):return ctx[name]
parent,active,proposal,tools=[get(k)for k in ('parent','active','proposal','tools')]
read,pin,seal,lf,git,rev,blob,aggregate,write=[get(k)for k in ('read','pin','seal','lf','git','rev','blob','aggregate','write')]
source,prior=get('source'),get('prior')
def canonical(k):
    return lf((where/k).read_bytes())
subprocess.run([sys.executable,'-I','-B',where/'events.py','--check'],check=True)
plan=get('review')()
assert plan==read(where/'INTEGRATION.json')
applied=read(where/'APPLIED.json')
assert applied['plan']==pin(canonical('INTEGRATION.json'))
assert applied['tracked']=={k:v['result']for k,v in plan['files'].items()}
assert all(get('compare')[k] is False for k in ('same_actions','same_actor_signature','step_equivalence'))
if opt.revision:
    ref=rev(opt.revision+'^{tree}')
    assert rev(ref+':src')==proposal and rev(ref+':tools')==tools
    for k,item in plan['files'].items():
        raw=git('show',ref+':'+k)
        assert blob(raw)==item['new_blob'] and pin(raw)==item['result']
    assert sorted(git('diff','--name-only',parent,ref,'--','src','tools').decode().splitlines())==get('paths')
support=read(where/'SUPPORT.json')
assert support['parent']==parent and support['src']==active and support['proposal']==proposal
assert support['question']==pin(canonical('QUESTION.txt'))
assert support['changed_from_x87']==['src/game/gsc_host/g_cod1_native_thread_frame.inc']
assert len(set(support['paths']))==len(support['paths'])==391 and len(support['inputs'])==20
for k,p in support['inputs'].items():
    raw=canonical(k)
    assert blob(raw)==p['blob'] and pin(raw)=={n:p[n]for n in ('bytes','sha256')}
assert pin(canonical('x86/clear.patch'))==source['receipts']['x86/clear.patch']
assert blob(canonical('x103/fixture.inc'))=='975e3f058a539dce8510a23bf90675d76612904d'
assert blob(canonical('x103/prepare.py'))=='61c90845d850f8c8ba48782c6d67eb26cec22aa7'
for name,inputs,occ,local,external,warnings,probe in (
    ('COMPONENT',7,254,83,127,dict(C4102=577,C4090=1),'2442cec3efac125422ec4a9ad28693bf29aeca1e96dc00918a49fb876d812a40'),
    ('LIFETIME',12,50,11,39,{},'50a984f816bcd6e3cf1895e3903f72eaf830482e752e490b045fc3220a2edb33')):
    c=read(where/(name+'.json'))
    assert c['parent']==parent and c['src']==active and c['proposal']==proposal
    assert c['compile']['returncode']==0 and c['compile']['stderr']==pin(b'')
    assert c['compile']['log']==c['output']['compile.log']
    assert c['compiler']['cpu']=='x86' and aggregate(c['compiler']['toolchain'])==plan['toolchain']
    assert c['compiler']['inputs']==c['prepared'] and len(c['prepared'])==inputs
    assert c['prepared']['probe.c']['sha256']==probe
    assert c['occurrences']==occ and c['unique']==local+external and c['external_count']==external
    assert len(c['dependencies'])==c['local_count']==local and c['warnings']==warnings
    assert c['output']['probe.exe']['bytes']>0
    if name=='LIFETIME':
        assert c['generated']['sha256']=='c38208c69e4a73e853ec0e3d138e836d6163a44213c90a78884bbb99a48e957e'
        assert c['dependencies']=={k:v for k,v in c['prepared'].items()if k.endswith('.h')}
    else:assert set(c['generated'])=={'x93/attempt2','x99/b','x100/c','x102/a'}
files=["QUESTION.txt","SUPPORT.json","x100/events.inc","x100/prepare.py","x102/fixture.inc","x102/prepare.py","x86/clear.patch","x86/make.py","x86/prepare_test.py","x87/controls.inc","x87/inputs.py","x87/prepare.py","x92/compare.inc","x92/import.inc","x92/live.inc","x92/probe.inc","x92/project.py","x93/prepare.py","x99/build.cmd","x99/origin.py","x99/prepare.py","x99/test.inc","x103/fixture.inc","x103/prepare.py","project.py","join.py","assemble.py","build.cmd","lifetime.py","events.py","COMPONENT.json","LIFETIME.json","implicit.json","authored.json","lifetime-run.json","implicit.txt","authored.txt","lifetime.txt","RESULTS.json","integration.py","INTEGRATION.json","APPLIED.json","verify.py"]
receipts={}
for k in files:
    b=canonical(k)
    assert b and b'\0' not in b and not b.startswith(b'\xef\xbb\xbf')
    line=b.decode('utf-8')
    assert all(x not in line.replace(chr(92),'/').lower() for x in ('c:/'+'users/', '/home'+'/'))
    if k.endswith('.py'):ast.parse(b,filename=k)
    if k.endswith('.json'):json.loads(b)
    receipts[k]=pin(b)
if opt.dll:assert seal(opt.dll)==plan['game']
assert prior['whole_training'] and prior['clean_handover']
summary=dict(**plan,experiment='E0670',iteration=668,integrated=True,normalized=source['normalized'],
             source_count=1870,original_manifest=source['source_sha256'],game_owner=666,trial_owner=667,
             guarded_client=prior['guarded_client'],course=prior['course'],transition=prior['transition'],
             brief_replayed=prior['brief_replayed'],save_refusals=prior['save_refusals'],
             source_acceptance='Private constructor, prepared order with fallback; same-time paired event control and captured ordinary Training.',
             new_game_started=False,receipts=receipts)
assert not summary['gameplay_accepted'] and not summary['performance_accepted']
if opt.record_local:
    assert where==get('w') and opt.dll
    get('verify_local')(True)
    assert sorted(git('diff','--name-only',parent,'--','src','tools').decode().splitlines())==get('paths')
    write(where/'BUILD_INPUTS.json',summary)
assert read(where/'BUILD_INPUTS.json')==summary
print('E0670 verified',proposal,len(receipts),'receipts. Ordinary source accepted in scope. No campaign, VM wake or performance claim.')
