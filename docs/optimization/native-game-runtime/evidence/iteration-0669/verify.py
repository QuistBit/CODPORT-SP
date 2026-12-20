"""Verify E0671 from its Git objects. Optional local files strengthen the checks."""
import argparse, copy, hashlib, json, subprocess
from pathlib import Path
from functools import lru_cache
if not __debug__: raise RuntimeError('Assertions required')
folder=Path('docs/optimization/native-game-runtime/evidence/iteration-0669')
def git(*a):return subprocess.check_output(['git',*a])
@lru_cache(None)
def show(path,which=None):return git('show',(which or rev)+':'+path)
def oid(s):return git('rev-parse',s).decode().strip()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def raw(n):return show((folder/n).as_posix())
def read(n):return json.loads(raw(n))
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())

def check_route(r):
    assert r['experiment']=='E0671'
    assert r['maps']==['training','us_intro','pathfinder']
    assert r['whole_training'] and r['clean_handover'] and r['pathfinder_gsc'] and not r['failure']
    assert r['guard']['matched_prefix']==r['replay']['count']==0
    assert r['posted']==r['training']['last_seq']==r['guard']['training']['steps']==1265
    assert r['training']['done']==11 and r['training']['last']==[1265,583950,14,0,1,'12,42',14,14,14]
    assert set(r['training']['completed'])==set(map(str,range(1,12)))
    assert r['weapons']['charge'][-1]==10150 and r['m83_original']==r['previous_weapon_check']==r['weapons']
    assert r['menu']['keys']==['TAB','ENTER'] and all(r['checks'].values())
    assert r['process']['exit_code']==0 and r['process']['owned_child_reaped'] and not r['process']['terminated']
    assert len(r['loaded_samples'])==2 and all(set(t)=={'cgamex86.dll','qagamex86.dll','uix86.dll'}for t in r['loaded_samples'])
    assert r['guard']['intro']==dict(steps=0,paired=0,requests=0,samples=0)
    assert r['guard']['pf_script_start']==1 and r['guard']['pf_script_failure']==0
    assert not r['wall_performance_accepted']
    vd=r['voice_delivery']
    assert vd['briefing']==r['guard']['completions']==len(vd['records'])==20
    assert not vd['six_stage_delivery_accepted'] and not vd['A74']['passed'] and not vd['A86']['passed']
    assert vd['missing_cg_finish']==[[199,61],[199,70],[199,80]]
    assert vd['missing_engine_telemetry']==['E0331 ENGINE_START','E0331 ENGINE_DRAIN']
    assert not vd['missing_game'] and vd['completion_before_finish']==0
    last=r['server_starts'][1][1]+500
    seq=line=0
    for v,n in zip(vd['records'],[*range(1,8),*range(10,23)],strict=True):
        assert v['alias']==n and seq<v['seq'] and v['tick']==last+500
        a,b,c,d=v['lines']
        assert line<a<b<c<d and v['wake']-v['tick']>=v['duration']>0
        last,seq,line=v['wake'],v['seq'],d
    times=r['guard']['times']
    assert times['last_wake']==last and times['fade']==last+500 and times['deadline']==last+1500
    assert r['queue_pathfinder']==times['queue']==704750>times['deadline']
    pf=r['pathfinder']
    assert pf['original_level'] and pf['natural_transition'] and not pf['complete_mission']
    assert not pf['after_landing_input'] and not pf['performance_measured'] and not pf['pixels_read_back']
    assert pf['objective']=='PATHFINDER_OBJ0' and pf['snapshots']==384 and pf['stationary_ground_samples']==350
    assert pf['script_start_ms']==r['server_starts'][2][1]==705700
    assert [q[1:]for q in pf['triggers']]==[[283,1,1],[282,1,1]]
    assert pf['actor_178_init_returned']<pf['stale_rejected']<pf['vehicle_woken']
    assert [[q[k]for k in ('snapshot','link','blocked','ground')]for q in pf['player']]==[
        [706800,1,1,1023],[708700,1,0,1023],[712700,0,0,1023],[712950,0,0,1022]]
    assert pf['vehicle_tick']==717300 and pf['last_ms']==801550
    assert pf['fx_refusals']==14 and pf['save_refusals']==3

def check_sources(b):
    assert b['src_tree']==oid(rev+':src') and b['tools_tree']==oid(rev+':tools')
    assert b['before']==oid(b['parent']+':src') and b['before_tools']==oid(b['parent']+':tools')
    assert b['parent']=='ac1e34c646884d38b09a506803e1b15213ea0c71' and b['experiment']=='E0671'
    edits={**b['files'],**b['added']}
    assert len(b['files'])==len(b['added'])==2
    assert set(git('diff','--name-only',b['parent'],rev,'--','src','tools').decode().splitlines())==set(edits)
    for k,item in edits.items():
        assert pin(show(k))==item['result'] and oid(rev+':'+k)==item['new_blob']
        if k in b['files']:
            assert oid(b['parent']+':'+k)==item['old_blob'] and pin(show(k,b['parent']))==item['canonical_before']
        else:assert not git('ls-tree',b['parent'],'--',k)
    reg=show('src/game/gsc_host/g_cod1_actor_registry.inc')
    start=reg.index(b'static int32_t ActorThreatSigned(')
    assert pin(reg[start:reg.index(b'static void ActorRetireActor(',start)])==b['kernel']==read('D04.json')['kernel']
    cases=read('M75.json')
    assert aggregate(cases)==b['tests']
    for mode,c in cases.items():
        assert c['record']['asan']==(mode=='asan')
        assert c['runs']['compile']['exit_code']==c['runs']['test']['exit_code']==0
        for field in ('inputs','headers'):
            for k,v in c['record'][field].items():assert pin(show(k).replace(b'\r\n',b'\n'))['sha256']==v
        log=raw('m75-'+mode+'.log')
        assert pin(log.replace(b'\n',b'\r\n'))['sha256']==c['record']['output']
        assert log.count(b'D04 dependent=512 rejected=4 masks=16 expired=1 preserved_geometry=1')==1
    assert cases['plain']['record']['fragments']==cases['asan']['record']['fragments']
    g=read('GAME.json')
    assert b['game']==g['dll']==read('ABI.json')['inputs']['qagamex86.dll']
    assert b['abi']==read('ABI.json')['result'] and 'GAME_ABI=77 CGAME_ABI=59' in b['abi']
    assert len(read('REUSE.json'))==g['reused_count']==59 and aggregate(read('REUSE.json'))==g['reused']
    assert b['objects']==g['link']['inputs']['data']['objects'] and b['game_inputs']==g['command_inputs']
    assert b['integrated'] and not b['physical_game_trial'] and not b['published_pair_has_pathfinder']
    assert b['performance_accepted']==b['gameplay_accepted']==b['matched_work']==False

def check_reviews(b):
    a=read('ARCHITECTURE_REVIEW.json')
    assert a['src_tree']==b['src_tree'] and len(a['rows'])==len({r['id']for r in a['rows']})==42
    for p,h in a['inputs'].items():
        contents=show(p,a['external'])
        assert contents==show(p) and pin(contents)['sha256']==h
        if p.endswith('.md'):lines=contents.decode().splitlines()
        else:segments=json.loads(contents)['segments']
    assert {s['id']for s in segments}==set(a['coverage'])=={s for r in a['rows']for s in r['segments']} and len(segments)==38
    for r in a['rows']:
        assert all(r[k].strip()for k in ('subsystem','conclusion','novelty','confidence','implementation','required_change','lead_decision'))
        assert r['source_paths'] and set(r['source_paths'])<=a['current_references'].keys()
        assert all(1<=n<=m<=len(lines)for n,m in r['lines'])
    for p,item in a['current_references'].items():
        assert oid(rev+':'+p)==item['blob'] and pin(show(p))['sha256']==item['sha256']
    r=read('WORKER_RESULTS.json')
    assert len(r['rows'])==len(set(x['id']for x in r['rows']))==325
    assert {x['id']for x in r['rows'] if not x['local_commit']}=={'X59','M50','M69'}
    assert len({x['local_commit']for x in r['rows'] if x['local_commit']})==322
    assert {g:sum(x['category']==g for x in r['rows'])for g in r['counts']}==r['counts']==dict(ready=2,bounded=39,covered=7,diagnostic=248,open=29)
    assert {x['id']for x in r['rows']if x['category']=='ready'}==set(r['patch_checks'])=={'X62','X75'}
    assert all(r['reasons'][x['decision']]['category']==x['category'] for x in r['rows'])

def main():
    b=read('BUILD_INPUTS.json')
    check_sources(b)
    r=read('candidate/ENTRY.json')
    check_route(r)
    check_reviews(b)
    assert r['artifacts']['console.log']==b['console'] and r['src']==b['trial_sources']
    assert r['subject']==read('GAME_LINKED.json')['result']==b['modules']['qagamex86.dll']!=b['game']
    assert read('candidate/PAIR.json')['observer_abi']['result']=='GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0'
    d=read('DIRECT_ENTRY.json')
    assert not d['natural_transition'] and d['child_exit']==1 and d['reaped']
    assert d['runtime_inputs']['qagamex86.dll']==read('GAME_PAIR.json')['result']!=r['subject']
    assert d['original_roots']==r['pathfinder']['original_roots']
    assert d['snapshots']==384 and d['stationary_ground_samples']==349
    for name,val in b['receipts'].items():assert pin(raw(name))==val,name
    for route,value in [(('whole_training',),False),(('guard','matched_prefix'),1),(('voice_delivery','A74','passed'),True),
        (('pathfinder','complete_mission'),True),(('process','exit_code'),1),(('pathfinder','save_refusals'),0),
        (('pathfinder','snapshots'),383),(('pathfinder','script_start_ms'),0),(('pathfinder','player',2,'link'),1)]:
        data=copy.deepcopy(r)
        obj=data
        for k in route[:-1]:obj=obj[k]
        obj[route[-1]]=value
        try:check_route(data)
        except AssertionError:continue
        raise AssertionError(route)
    for file,h in [(options.dll,b['game']),(options.observer,r['subject']),(options.console,b['console'])]:
        if file:assert pin(Path(file).read_bytes())==h
    print('D04 77/59, isolated 85/61, Training 11, briefing 20, Pathfinder 384, 9 negative controls, A74 and A86 still refused')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('revision','dll','observer','console'):parser.add_argument('--'+k)
    options=parser.parse_args()
    rev=options.revision or 'HEAD'
    main()
