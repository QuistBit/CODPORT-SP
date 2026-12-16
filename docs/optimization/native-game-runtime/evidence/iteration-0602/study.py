"""Reproduce the controlled graph and witness harness using E0588 and E0587."""
from pathlib import Path
import json,hashlib,sys,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0602').resolve()
docs=Path('docs/optimization/native-game-runtime/evidence')
source=Path(__file__).parent
study=w/'owner-study'
where=study/'plain'
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(p):return pin(p.read_bytes())
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def prev(n,name):
    f=docs/('iteration-%04d'%n)/name
    m=read(f.parent/'MANIFEST.json')
    b=lf(f)
    assert pin(b)==m.get('files',m)[f.name],f
    return b
def previous(n,name):return json.loads(prev(n,name))
def put(p,d):p.write_bytes((json.dumps(d,indent=2,sort_keys=True)+'\n').encode())
def code(f):return lf(source/f).decode('utf-8-sig').rstrip()
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
def harness():
    s=prev(586,'context.c').decode().rstrip()
    s=s[:s.index('int main(int argc')]
    s=sub(s,s[:s.index('#define gsc_session_running_path_graph')],
        '/* Derived from E0588 context.c. Native graph steps and public running\n'
        ' * scope are controlled. Additional tests exercise real Session/VM reads. */\n'
        '#define gsc_session_postcohort_native_scope testScope\n'
        '#define G_Cod1BspLiveRows controlledLive\n')
    s=sub(s,s[s.index('int testCurrent('):s.index('int testRunning(')],'')
    s=sub(s,s[s.index('int testMap('):s.index('static int methodCurrent')],code('study_bind.inc')+'\n\n')
    for a,b in (
        ('cod1GraphPrepared->scripts[3].cache=8;','cod1GraphPrepared->scripts[3].cache=8;cod1GraphPrepared->scripts[3].entry=1;'),
        ('init(id);assert(!G_Cod1','init(id);bind(256);assert(!G_Cod1'),
        ('if(ncalls==13)switch(mutation){','if(ncalls==13&&mutation>=40)boundary(mutation-39);\n  if(ncalls==13)switch(mutation){'),
        ('if(mutation<=25)assert(ncalls==13);','if(mutation<=25||mutation>=40)assert(ncalls==13);'),
        ('bad++;return;','bad++;unbind();return;'),('phase=4;sample();','phase=4;unbind();sample();')):
        s=sub(s,a,b)
    return (s+code('study_measure.inc')).encode()
def generate():
    d={k:code('study_'+k).encode()+b'\r\n' for k in ('vm.c','session.c','run.cmd','bench.c')}
    d['context.c']=harness()
    d['probe.c']=prev(585,'probe.c').rstrip()+b'\r\n'
    d['objects.rsp']=(w/'objects.rsp').read_text().replace('"game-fields/','"../game-fields/').replace('\n','\r\n').encode()
    return d
def ensure(can_write):
    d=generate()
    if can_write:study.mkdir(exist_ok=True)
    for k,b in d.items():
        p=study/k
        if can_write and not p.exists():p.write_bytes(b)
        assert p.read_bytes()==b,k
    return {k:pin(v) for k,v in d.items()}
def validate_objects():
    values=read(w/'objects.json')
    assert len(values)==56
    for k,v in values.items():assert digest(w/'game-fields/obj/game'/k)==v
    return values
def aggregate(d):return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def assess(where,logdir,src,variant):
    layout=read(w/'footprint.json')
    objects=validate_objects()
    raw={x.name:digest(x) for x in where.glob('*.obj')}
    assert set(raw)=={'vm.obj','session.obj','context.obj','probe.obj','bench.obj'}
    refs,controlled={},{}
    deps=list((where/'deps').glob('*.json'))
    assert len(deps)==5
    for p in deps:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            f=Path(k).resolve()
            if f.is_relative_to(src):refs[f.relative_to(src).as_posix().lower()]=digest(f)
            elif f.is_relative_to(study):
                assert f.parent==study and f.name in ('vm.c','session.c','context.c','bench.c','probe.c'),f
                controlled[f.name]=digest(f)
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    assert len(controlled)==5 and {Path(k).name for k in refs}>={'gsc_fixture.c','gsc_session.c','g_spawn.c',
        'g_cod1_entity_host.c','gsc_postcohort_private.h','gsc_session_postcohort.inc','gsc_vm_postcohort.inc',
        'gsc_vm_cohort_storage.inc','g_cod1_actor_bootstrap_host.inc','g_cod1_node_prepare.inc','cod1_exact_bytes_r242.h'}
    logs={name:(logdir/(name+'.log')).read_bytes() for name in ('vm','context','link','short','correct')}
    data=b'\n'.join(logs.values())
    assert b'error C' not in data and b'error LNK' not in data and b'ERROR: AddressSanitizer' not in data
    counts=dict(Counter(re.findall(r'warning (C\d+)',data.decode('ascii','ignore'))))
    assert not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    assert data.count(b'warning C')==sum(counts.values())
    actual=logs['correct'].decode().splitlines()
    assert actual[:6]==prev(586,'plain.txt').decode().splitlines()[:6]
    assert actual[-1]=='PASS states=35 calls=300 rejected=75 stale=10 callbacks=10'
    cases=[(1,0,4,16),(1,1,1,2),(2,0,4,16),(2,1,1,3),(3,0,4,16),(3,1,1,4),
           (4,0,1,4),(4,1,1,4),(5,0,16,16),(5,1,3,3)]
    assert actual[6:-1]==[f'callback={a} changes={b} invoked={c} visits={d}' for a,b,c,d in cases]
    origin=previous(585,'ORIGINAL.json')
    assert digest(w.parent/'iteration-0585/expected.bin')==origin['snapshot']
    calls=(where/'calls.bin').read_bytes()
    assert len(calls)==1200 and origin['states']==35 and origin['trace_calls']==300
    for i,series in enumerate(origin['series']):assert pin(calls[i*240:i*240+240])['sha256']==series['trace']
    probe=logs['short'].decode().splitlines()
    sizes=[(256,5,0),(256,5,1),(8192,2048,8),(512,1057,8)]
    assert len(probe)==2*len(sizes)
    summary=[]
    for i,(fields,nodes,n) in enumerate(sizes):
        info={k:int(v)for k,v in (part.split('=')for part in probe[2*i].split())}
        visits=int(probe[2*i+1].split('complete_calls=')[1])
        assert (info['fields'],info['nodes'],info['refs'],info['pairs'])==(fields,nodes,n,1)
        assert info['storage']==sum(layout[k]for k in ('value','containers','entries'))+fields*layout['field']
        assert info['tasks']==sum(layout[k]for k in ('task','classic','results'))==503344
        assert visits==(4 if variant else 16*(n+1)) and info['frequency']>0 and info['qpc']>0
        summary.append(dict(fields=fields,nodes=nodes,refs=n,full_checks=visits,storage=info['storage'],task=info['tasks']))
    return dict(binary=digest(where/'test.exe'),objects=raw,warnings=counts,actual_inputs=aggregate(refs),
        input_count=len(refs),controlled=controlled,logs={k:pin(v) for k,v in logs.items()},calls=pin(calls),
        checks=summary,foreign=cases,native_comparison=dict(calls=300,states=35,failures=75,stale=10),
        scope='Five-node controlled world. One retained task, one classic local frame, one Results record. Synthetic Session entry, actor liveness and ENGINE answers.',
        timing_accepted=False),refs

def result():
    generated=ensure(False)
    checks,refs=assess(where,study,w/'candidate-src',False)
    main=read(w/'BUILD_INPUTS.json')
    assert main['experiment']=='E0604'
    assert aggregate({p.relative_to(w/'candidate-src').as_posix():digest(p)
        for p in (w/'candidate-src/src').rglob('*') if p.is_file()})==main['source']['after']
    assert lf(study/'correct.log').rstrip()==lf(source/'study_control.txt').rstrip()
    assert lf(study/'short.log').rstrip()==lf(source/'study_cost.txt').rstrip()
    return dict(experiment='E0604',source_set=main['source']['after'],harness=generated,
        dependencies=aggregate(validate_objects()),baseline=checks)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='prepare':
        ensure(True)
        print(study)
    else:
        metrics=result()
        out=w/'OWNER_STUDY.json'
        if source.resolve()==w and not out.exists():put(out,metrics)
        assert read(out)==json.loads(json.dumps(metrics))
        print(metrics['baseline']['checks'],metrics['baseline']['warnings'])
