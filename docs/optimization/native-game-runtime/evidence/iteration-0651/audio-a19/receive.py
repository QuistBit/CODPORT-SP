"""Check one retained cycle and optionally the Pathfinder process envelope."""
import hashlib,json,sys
from pathlib import Path,PureWindowsPath
if not __debug__:
    raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
result=json.loads((here/'RESULT.json').read_bytes())

def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def readers():
    for path,h in result['readers'].items():
        assert pin((here.parent/path).read_bytes().replace(b'\r\n',b'\n'))['sha256']==h
    sys.path.insert(0,str(here.parent/'audio-a18'))
    import add
    for path in result['readers']:
        assert Path(sys.modules[Path(path).stem].__file__).resolve()==here.parent/path
    return add

def events(data):
    return list(map(json.loads,data.decode('utf-8-sig').splitlines()))

def process(data,report,pair,plan,startup):
    r,p=map(json.loads,(report,pair))
    assert p['abi']==[86,61] and p['protocol']==61
    assert r['status']=='executed' and r['experiment']==p['experiment']
    assert r['source_head']==p['parent'] and r['diagnostic_scope']['candidate_sources']==p['candidate']
    assert r['map']=='pathfinder' and r['command'][-2:]==['+spmap','pathfinder']
    assert r['command'].count('+spmap')==1
    assert r['settings']['s_e0331Pcm']==r['settings']['ui_e0337ClickPregame']=='1'
    assert r['termination_reason']=='owned supervisor request'
    proc=r['process']
    assert proc['owned_child_reaped'] is proc['terminated'] is r['owned_child_reaped'] is True
    assert proc['exit_code']==1
    assert all(r[k] is True for k in ('original_assets_unchanged','original_runtime_unchanged',
                                       'runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged'))
    def info(row):
        return {k:row[k] for k in ('bytes','sha256')}
    log,=[x for x in r['private_raw_logs'] if PureWindowsPath(x['path']).name=='console.log']
    assert info(log)==pin(data)
    dlls={'qagamex86.dll','cgamex86.dll','uix86.dll'}
    q=p['artifacts']
    assert q['WolfSP.exe']==result['engine'] and set(q)==dlls|{'WolfSP.exe'}
    assert len(r['runtime_inputs'])==4 and q=={x['name']:info(x) for x in r['runtime_inputs']}
    samples=events(plan)
    assert len(samples)>=3
    assert [s['status'] for s in samples]==['launched']+['running']*(len(samples)-2)+['executed']
    assert info(samples[-1]['report'])==pin(report) and samples[-1]['process']==proc
    assert all(s['owner']==r['owner'] for s in samples[:-1])
    loaded=False
    for sample in samples[1:-1]:
        found=set()
        for row in sample['loaded_modules']['modules']:
            name=row['module'].lower()
            if name in dlls:
                assert name not in found and info(row)==q[name]
                found.add(name)
        loaded |= found==dlls
    assert loaded
    timeline=events(startup)
    assert timeline[0]==dict(pid=r['owner']['pid'],creation=r['owner']['creation_filetime'],trial=p['trial'])
    assert timeline[-1]=={'pending':['failure']}
    markers={'game_loop':b'[A06 G]','cg_loop':b'[A06 CG]','dma_loop':b'[A07]',
             'shutdown':b'----- Server Shutdown -----','cgame':b'CL_InitCGame:'}
    length=0
    for event in timeline[1:-1]:
        assert length<=event['length']<=len(data)
        length=event['length']
        assert pin(data[:length])['sha256']==event['sha256']
        if event['event'] in markers:
            assert data[:length].find(markers.pop(event['event']))==event['offset']>=0
    assert not markers and data.count(b'CL_InitCGame:')==data.count(b'----- Server Shutdown -----')==1
    assert data.index(b'CL_InitCGame:')<data.index(b'[A06 G]')<=data.rfind(b'[A06 G]')<data.index(b'----- Server Shutdown -----')

def receive(data,expected,*parts):
    assert pin(data)['sha256']==expected.lower()
    assert data.count(b'[A18')==1 and len(parts) in (0,4)
    if parts:
        process(data,*parts)
    add=readers()
    answer=add.inspect(data)
    row=add.witness(data)
    answer.update(process='MATCHED_REPORT' if parts else 'EXTERNAL_REVIEW_REQUIRED',
                  resource={k:row[k] for k in ('rate','length','chan','first','slot','res')},
                  tags={k:format(row[k],'016x') for k in ('path','alias')})
    return answer

if __name__=='__main__':
    try:
        answer=receive(Path(sys.argv[1]).read_bytes(),sys.argv[2],*(Path(x).read_bytes() for x in sys.argv[3:]))
    except (AssertionError,ValueError,TypeError,IndexError,KeyError,OSError,ImportError,StopIteration,AttributeError):
        print('UNVERIFIED')
        sys.exit(2)
    print(json.dumps(answer,sort_keys=True))
