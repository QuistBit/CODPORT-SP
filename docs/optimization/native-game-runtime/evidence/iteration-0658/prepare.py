"""Restore both complete profiles from the retained delta. Run from the lead checkout."""
from pathlib import Path
import runpy,hashlib,sys,json,difflib
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0658')
parent=w.parent/'iteration-0656'
base=parent/'profile-src'
src=Path(__file__).parent
review=json.loads((src/'REVIEW.json').read_bytes())
verify=__name__=='verify'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def aggregate(mapping):return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def read(p):return json.loads(p.read_bytes())
def put(p,b):
    if not verify and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def save(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
def diff(a,b):
    x,y=a.splitlines(True),b.splitlines(True)
    rows=[[i,k,''.join(x[i:j]),''.join(y[k:l])]
          for op,i,j,k,l in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes() if op!='equal']
    for src,dst,num in [(x,y,0),(y,x,1)]:
        cp=list(src)
        for row in reversed(rows):
            pos=row[num];p=row[2+num].splitlines(True);q=row[3-num].splitlines(True)
            assert cp[pos:pos+len(p)]==p
            cp[pos:pos+len(p)]=q
        assert cp==dst
    return rows

def build(worker):
    a=src/'audio-a47'
    for i,rec in review['inputs'].items():
        for name,p in rec['files'].items():
            f=src/f'audio-a{i}'/name
            if f.exists():assert pin(f.read_bytes().replace(b'\r\n',b'\n'))==p
    result=read(a/'RESULT.json')
    helpers=runpy.run_path(str(a/'audit.py'))
    detail,files,game=helpers['audit'](parent,worker/'a38/set01/inputs')
    assert result['source']==detail['source'] and result['source']['sha256']=='46d6a95be57a1209e1898a9e610e5efcdd3e3b368b9679ed98ae3d45555c70b7'
    assert pin((worker/'a47/map.json').read_bytes())['sha256']==result['audit']
    assert read(worker/'a47/map.json')==detail
    assert len(detail['graph'])==60 and len(game)==1117
    for key in ('modules','affected','client_overrides','stripped_lf_tree','artifacts'):
        assert detail[key]==result[key]
    assert {k:len(v['effective']) for k,v in detail['graph'].items() if 'effective' in v}==result['closure']
    pair=worker/'a47/pair01'
    assert pin((pair/'PLAN.json').read_bytes())['sha256']==result['plan']==review['expected']['a47/pair01/PLAN.json']
    plan=read(pair/'PLAN.json')
    assert plan['branches']==result['branches'] and plan['profile']==detail['source']
    private,original,entity=[helpers[k] for k in ('PRIVATE','ORIGINAL','ENTITY')]
    assert plan['pair_delta']==[entity,private]
    assert plan['before']=={k:files.get(k) for k in plan['branches']['baseline']['files']}
    assert private not in files and original in game and len(plan['before'])==8
    for k,row in plan['expected_game'].items():
        names=set(detail['graph'][k]['effective'])
        if k==entity:
            names.remove(original)
            names.add(private)
        assert sorted(names)==row
    originals={p.relative_to(base).as_posix():p for p in base.rglob('*') if p.is_file()}
    assert len([k for k in originals if k.startswith('src/')])==1999
    extra={k:pin(p.read_bytes()) for k,p in originals.items() if not k.startswith('src/')}
    assert len(extra)>0
    out={}
    for name in ('baseline','candidate'):
        side=w/name
        dst=side/'profile-src'
        branch=plan['branches'][name]
        overlay=pair/name
        delta={p.relative_to(overlay).as_posix():p.read_bytes() for p in overlay.rglob('*') if p.is_file()}
        changes={k:pin(b) for k,b in delta.items()}
        assert changes==branch['files'] and set(changes)==set(plan['before'])
        assert set(delta)-set(files)=={private} and original not in delta
        edits={k:diff((base/k).read_bytes().decode() if k in files else '',v.decode()) for k,v in delta.items()}
        assert all(edits.values())
        after={**files,**changes}
        actual={**game,**changes}
        del actual[original]
        assert len(after)==2000 and aggregate(after)==branch['predicted_source']
        assert len(actual)==1117 and aggregate(actual)==branch['predicted_game_inputs']
        for k,p in originals.items():
            put(dst/k,delta[k] if k in delta else p.read_bytes())
        put(dst/private,delta[private])
        whole={p.relative_to(dst).as_posix():pin(p.read_bytes()) for p in dst.rglob('*') if p.is_file()}
        assert whole=={**after,**extra}
        proof=dict(side=name,before=detail['source'],after=aggregate(after),changes=changes,reverse=len(edits),
            revision_headers=detail['revisions'],new=[private],redirected=[original],prior_untouched=files[original],
            game=aggregate(actual),other=aggregate(extra),direct_consumers=result['closure'])
        save(side/'profile-source.json',proof)
        out[name]=(proof,edits)
        print(name,proof['after']['sha256'],'GAME',len(actual),'edits',sum(map(len,edits.values())),flush=True)
    b,c=[w/n/'profile-src' for n in ('baseline','candidate')]
    assert [k for k in sorted(after) if (b/k).read_bytes()!=(c/k).read_bytes()]==plan['pair_delta']
    changes={k:diff((b/k).read_bytes().decode(),(c/k).read_bytes().decode()) for k in plan['pair_delta']}
    assert len(changes[entity])==1
    assert (b/entity).read_bytes().replace(b'#define A46_VARIANT 0u',b'#define A46_VARIANT 1u')==(c/entity).read_bytes()
    save(w/'PLAN.json',plan)
    save(w/'DELTA.json',dict(before=plan['before'],baseline=out['baseline'][1],candidate_from_baseline=changes))
    save(w/'CLOSURE.json',detail)
    print('paired profiles ready',len(originals)+1)
if __name__=='__main__':build(Path(sys.argv[1]))
