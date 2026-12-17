"""Materialize only A09 views. Check all project inputs against the selected E0646 build."""
from pathlib import Path
import json,sys,hashlib
prior=Path(__file__).resolve().parent.parent/'audio-a09'
sys.path.insert(0,str(prior))
from responses import main as verify,read
from delta import pin,digest

def check(mode,root,overlay,d):
    assert __debug__ and mode in ('stage','inputs','compiled')
    plan=read(prior/'PLAN.json')
    closure=read(prior/'CLOSURE.json')
    layout=read(d/'LAYOUT.json')
    assert plan==read(overlay/'PLAN.json') and closure==read(overlay/'CLOSURE.json')
    assert not d.is_relative_to(root) and not d.is_relative_to(overlay)
    s=root/'iteration-0644/candidate-src'
    inputs={}
    def add(ref,path,h=None):
        data=path.read_bytes()
        stamp=pin(data)
        assert not h or h==stamp,ref
        assert inputs.setdefault(ref,stamp)==stamp
        return data
    for name in ['PLAN.json','CLOSURE.json']:
        add('overlay/'+name,overlay/name)
    add('layout',d/'LAYOUT.json')
    for key,h in plan['outputs'].items():
        add('overlay/'+key,overlay/key,h)
    for target,m in closure['reuse'].items():
        for path,h in m['objects'].items():add(path,root/path,h)
        for k,h in closure['links'][target]['definitions'].items():add('candidate/'+k,s/k,h)
    for path,h in closure['libraries'].items():
        add(path,root/'iteration-0624/rebuilt/obj'/path,h)
    for test,name in [('GAME','abi.exe'),('PAIR','pair.exe')]:
        h=read(root/'iteration-0624/REBUILT.json')['tests'][test]['driver']
        add('driver/'+name,root/'iteration-0624'/name,h)
    for path in (d/'rsp').glob('*.rsp'):
        data=add('rsp/'+path.name,path)
        assert '/MP' not in data.decode('utf-16').upper()
    assert len(layout)==6
    for unit,m in closure['compile'].items():
        name=Path(unit).stem
        values={}
        assert set(layout[name])==set(m['files'])
        for k in m['files']:
            src=m['redirect'].get(k,k)
            layer='overlay' if src in plan['outputs'] else 'candidate'
            assert layout[name][k]==[layer,src]
            data=add(layer+'/'+src,(overlay if layer=='overlay' else s)/src)
            values[k]=pin(data)
            local=d/'units'/name/k
            assert local.resolve().is_relative_to(d/'units'/name)
            if mode=='stage':
                local.parent.mkdir(exist_ok=True,parents=True)
                with local.open('xb') as f:f.write(data)
            add('view/'+name+'/'+k,local,values[k])
        assert digest(values)==m['expected']
    verify('inputs' if mode=='stage' else mode,root,overlay,d)
    print('Project inputs',len(inputs),digest(inputs))
    return inputs
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    result=check(sys.argv[1],*[Path(p).resolve() for p in sys.argv[2:5]])
    target=Path(sys.argv[5])
    if sys.argv[1]=='stage':
        with target.open('xb') as f:f.write((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
    else:
        assert result==read(target)
        print('PASS unchanged')
