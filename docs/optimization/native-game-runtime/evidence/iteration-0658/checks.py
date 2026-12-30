"""Faults in local copies only. Verify client evidence, clocks, and ownership without invoking the runtime."""
from pathlib import Path
import copy,sys,runpy,json,hashlib
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
phase=runpy.run_path(str(here/'phase.py'))
rd=phase['rd'];old=rd.old;tree=rd.a
work=Path('build/native-game-runtime/iteration-0658')
verify=runpy.run_path(str(here/'audio-a46/verify46.py'))
old38=Path('docs/optimization/native-game-runtime/evidence/iteration-0656/audio-a38/wire38.py')
result={}
for which in ('baseline','candidate'):
    w=work/which
    def read(p):return json.loads(p.read_bytes())
    logo=read(w/'PAIR.json')
    console=Path('build/native-campaign-runtime')/logo['trial']/'profile/main/console.log'
    raw=console.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==read(here/which/'ENTRY.json')['private_hashes']['console.log']['sha256']
    source=raw.splitlines(True)
    d,links,costs,a=[read(w/('full'+k+'.json'))for k in ('38','link','35','46')]
    entry=read(here/which/'ENTRY.json')
    owners=entry['measures']['owners']
    inspect=runpy.run_path(str(here/'measure.py'))['inspect']
    ok=Counter()
    def reject(label,f,*args):
        try:f(*args)
        except AssertionError:ok[label]+=1;return
        raise AssertionError('not rejected '+label)
    def corrupt(label,obj,key,val,fn,*args):
        tmp=obj[key];obj[key]=val
        try:reject(label,fn,*args)
        finally:obj[key]=tmp
    # Use original chunks for independent checksum checks. Change one value without mutating the retained file.
    for side in (b'S',b'C'):
        tag=b'[A38'+side+b']'
        chunks=[x for x in source if x.startswith(tag+b' ')]
        assert len(chunks)>4
        for index in (0,1,2,3,4,-1):
            reject('missing_chunk',phase['unpack'],chunks[:index]+(chunks[index+1:] if index!=-1 else []),side)
            reject('duplicated_chunk',phase['unpack'],chunks[:index]+[chunks[index]]+chunks[index:],side)
        scan=runpy.run_path(str(old38))
        epoch,rows=scan['capture'](chunks,tag)
        end=tag+b' E 0 1 1 0 '+str(tree.checksum([rows[0]])).encode()+b'\n'
        assert scan['capture'](chunks[:5]+[end],tag)==(epoch,[rows[0]])
        for index in range(190):
            row=rows[0];row[7+index]^=1
            try:reject('word_checksum',scan['capture'],[chunks[0]]+[
                tag+b' R 1 '+str(part).encode()+b' '+b' '.join(('%x'%n).encode()for n in row[:7]+row[7+48*part:7+48*(part+1)])+b'\n'for part in range(4)]+[end],tag)
            finally:row[7+index]^=1
    e=phase['encoded'];args=(source,d,links,owners)
    for s in owners:
        raw_history=links['owners'][s]['projection_history']
        dual,=[x for x in raw_history if len(x['active'])==2]
        first=dual['views'][0]
        corrupt('wrong_role',first,'role',2,e,*args)
        for other in dual['views'][1:]:
            corrupt('wrong_role',other,'role',3,e,*args)
            corrupt('gap',other['frames'],0,other['frames'][0]+1,e,*args)
            corrupt('wrong_neighbor',other,'other',other['other']+125,e,*args)
        corrupt('wrong_neighbor',first,'other',first['other']-100,e,*args)
        corrupt('snapshot_mismatch',first,'snapshot',first['snapshot']+50,e,*args)
        corrupt('split_view',first,'submissions',2,e,*args)
        corrupt('unobserved_claim',dual,'views',[],e,*args)
        for key in ('up','down'):
            for m in d['audit'][s][key]:
                corrupt('false_start',m,'tick',m['tick']+50,e,*args)
                corrupt('endpoint_absent',m,'projection','unseen',e,*args)
        for name in ('229','273','276'):
            visit=[r['active'][name]for r in raw_history if r['views']and name in r['active']]
            corrupt('phase_repeated',visit[1],'phase_bits',visit[0]['phase_bits'],e,*args)
    wire=copy.deepcopy(entry['measures']['wire'])
    if which=='candidate':
        assert wire.pop('complete_first_endpoints') is False
        assert wire.pop('missing_first_endpoints')==[[141,276],[224,229]]
    assert phase['normal'](e(*args))==wire
    args=(entry,costs,d,a)
    for name in ('complete_emission','game_requests_and_span_match'):
        corrupt('uncertified',a['A40'],name,False,inspect,*args)
    for row in a['A40']['receipts']:
        for k in ('rows','calls','lane'):corrupt('receipt',row,k,row[k]+1,inspect,*args)
    for k,series in a['records'].items():
        corrupt('wrong_frequency',series[0],'hz',series[0]['hz']+1,inspect,*args)
        corrupt('missing_group',a['records'],k,series[1:],inspect,*args)
    for i in ('32','38','42','51'):
        m=a['by_bin'][i]
        corrupt('false_bounds',m,'bounds',[0,2000],inspect,*args)
        corrupt('false_alignment',m,'aligned_frame_counts',True,inspect,*args)
        for k in ('game','motion','native','bucket_vm'):
            partial=m['contained'][k]
            corrupt('wrong_time',partial,'sum_ticks',partial['sum_ticks']+1,inspect,*args)
    assert phase['normal'](inspect(*args))==read(here/which/'COST.json')
    chunks=[x for x in source if x.startswith(b'[A46] ')]
    assert len(chunks)==16
    verify['records'](chunks)
    for j in range(len(chunks)):
        reject('A46_missing',verify['records'],chunks[:j]+chunks[j+1:])
        reject('A46_duplicate',verify['records'],chunks[:j]+chunks[j:j+1]+chunks[j:])
    for name,row in a['A46']['groups'].items():
        values=[row[k]for k in verify['FIELDS']]
        for field in ('input_bytes','output_bytes','requested_bytes','sync','inner_ok','no_calls'):
            z=list(values)
            z[verify['FIELDS'].index(field)]+=1 if field!='sync' else 1+row['calls']
            reject('A46_'+field,verify['validate'],17,z,66496 if which=='baseline'else 32)
    assert console.read_bytes()==raw
    result[which]=dict(rejected=sum(ok.values()),by_fault=dict(ok),live_replays=0,original_unchanged=True)
    print(which,result[which]['rejected'],dict(ok),flush=True)
l,r=[read(work/v/'full46.json')['A46']for v in ('baseline','candidate')]
try:verify['compare'](l,r)
except AssertionError:
    assert l['order']!=r['order'] and l['groups'].keys()==r['groups'].keys()
    assert any(l['groups'][k]['calls']!=r['groups'][k]['calls']for k in l['groups'])
    result['live_pair_rejected']=True
else:raise AssertionError('not comparable')
if here==work.resolve() and not (work/'CHECKS.json').exists():
    (work/'CHECKS.json').write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
assert read(here/'CHECKS.json')==result
