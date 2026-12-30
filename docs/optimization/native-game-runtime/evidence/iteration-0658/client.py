"""Report retained client observations separately from normalized server tick histories."""
from pathlib import Path
import json,sys,runpy,zipfile,hashlib
if not __debug__ or not sys.flags.isolated:raise RuntimeError('use python -I -B')
here=Path(__file__).parent
work=Path('build/native-game-runtime/iteration-0658')
archive=work.parent/'iteration-0656/sequence41-v4.pyz'
def digest(data):return hashlib.sha256(data).hexdigest()
def mark(data):return dict(bytes=len(data),sha256=digest(data))
def read(p):return json.loads(p.read_bytes())
def aggregate(d):return digest(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
assert digest(archive.read_bytes())=='c6162e30a959136ee9415e80062bef58e639ca91d0e32400e1e9fcd39adc15a2'
tool=here/'audio-a50/verify.py'
assert digest(tool.read_bytes().replace(b'\r\n',b'\n'))=='7977786eea9a577e51376dee3a14a7abaad4141f661ae73a506e708a1b6299f6'
verify=runpy.run_path(str(tool))
sys.path.insert(0,str(archive.resolve()))
api=dict(__name__='trace41')
with zipfile.ZipFile(archive)as z:
    exec(compile(z.read('__main__.py'),'trace41','exec'),api)
def view(side):
    w=work/side
    entry=read(w/'ENTRY.json')
    pair=read(w/'PAIR.json')
    log=Path('build/native-campaign-runtime')/pair['trial']/'profile/main/console.log'
    interval=entry['private_hashes']['console.log']
    assert interval==read(w/'INTERVAL.json')
    out=verify['check'](api,w,log,interval['sha256'])
    m=entry['measures']
    link=read(w/'fulllink.json')
    d=read(w/'full38.json')
    first=[]
    assert len(out['owners'])==7
    for result in out['owners']:
        slot=result['slot']
        k=str(slot)
        owner=m['owners'][k]
        info=m['wire']['owners'][k]
        traced=link['owners'][k]
        hist=traced['projection_history']
        assert result['gen']==owner['generation']==1
        assert result['publications']==1 and result['verdict']=='goal_only_for_phase'
        assert result['roles']==info['client_roles'] and len(info['client_frames'])==len(result['roles'])
        if result['strict_triplet']:
            assert len(set(result['pose_hashes']))==3 and result['counted_copies_close']
            assert result['outer_times'][0]<result['tick']<result['outer_times'][1]
            assert result['middle_time_bounds_inclusive'][0]<=result['middle_time_bounds_inclusive'][1]
        chains=traced['chains']
        assert len(chains)==7 and [c['leaf'] for c in chains]==[282,229,282,273,282,282,276]
        assert [x['site'][2]for x in chains]==[1062,1186,1233,1186,982,895,1186]
        assert [x['method']for x in chains]==[9,12,9,12,9,9,12]
        assert all(x['publish']==x['tick']==x['logical']+950 and x['slot']==slot for x in chains)
        assert [i for i,c in enumerate(chains)if c['wake']]==[3]
        assert chains[3]['wake']['ordinal']==229 and chains[3]['wake']['slot']==slot
        assert [v[2]for v in owner['wake_rows']]==[229,229,273,273,276]
        result['sequence']=[[x['method'],x['leaf'],x['site'][:3],x['verdict']] for x in chains]
        result['normalized']={}
        for node,clip in zip((229,273,276),owner['clips']):
            key=str(node)
            data=[x for x in hist if key in x['active']]
            start=clip['first']
            assert start==data[0]['tick'] and node==clip['ordinal']
            rows=[[x['tick']-start,x['active'][key]['phase_bits'],x['active'][key]['weight_bits']] for x in data]
            assert len(rows)==clip['publications'] and [x[0]for x in rows]==list(range(0,50*len(rows),50))
            assert all(a[1]<b[1] for a,b in zip(rows,rows[1:]))
            result['normalized'][key]=dict(samples=len(rows),relative_phase_weight=aggregate(rows))
            if not data[0]['views']:
                assert data[1]['views'] and data[1]['tick']==start+50
                first.append([slot,node,start,data[1]['tick']])
    out['missing_starts']=first
    out['visible_starts']=21-len(first)
    out['visible_keys']=m['wire']['observed']
    out['client_missing_keys']=m['wire']['unseen']
    out['signed_zero_changes']=len(m['wire']['different'])
    out['strict_triplets']=[x['slot']for x in out['owners'] if x['strict_triplet']]
    print(side,'visible',out['visible_starts'],'first, triplets',out['strict_triplets'],'absent',first)
    return out
left,right=[view(n) for n in ('baseline','candidate')]
assert left['strict_triplets']==[220,222] and not right['strict_triplets']
assert left['missing_starts']==[] and [(x[0],x[1]) for x in right['missing_starts']]==[(141,276),(224,229)]
matches=[]
for a,b in zip(left['owners'],right['owners']):
    assert a['slot']==b['slot'] and a['gen']==b['gen']==1
    assert a['sequence']==b['sequence']
    matches.append(dict(slot=a['slot'],same_sequence=True,relative_phase_weight={
        k:a['normalized'][k]==b['normalized'][k] for k in ('229','273','276')},same_role_order=a['roles']==b['roles']))
result=dict(baseline=left,candidate=right,match=matches,archive=mark(archive.read_bytes()),
            any_pixel_claim=False,whole_client_equivalence=False)
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
p=work/'PRESENTATION.json'
if not p.exists() and __name__=='__main__':
    with p.open('xb') as f:f.write(raw)
assert p.read_bytes()==raw and (here/p.name).read_bytes().replace(b'\r\n',b'\n')==raw
print('relative',sum(sum(x['relative_phase_weight'].values())for x in matches),'of',len(matches)*3)
