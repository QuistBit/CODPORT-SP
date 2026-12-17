"""Prepare and verify response files only. No compiler invocation."""
from pathlib import Path
import json,subprocess,sys
from delta import digest,pin,here
def read(p):return json.loads(p.read_bytes())
def main(mode,root,overlay,d):
    assert mode in ('plan','inputs','compiled')
    plan=read(here/'PLAN.json')
    c=read(here/'CLOSURE.json')
    assert plan==read(overlay/'PLAN.json') and c==read(overlay/'CLOSURE.json')
    initial=mode=='plan'
    assert not d.is_relative_to(root) and not d.is_relative_to(overlay)
    if initial:
        d.mkdir(parents=True,exist_ok=False)
        for folder in ('deps','bin','rsp','units'):
            (d/folder).mkdir()
        for target in c['links']:
            (d/'new'/target).mkdir(parents=True)
    s=root/'iteration-0644/candidate-src'
    def rsp(name,args):
        p=d/'rsp'/(name+'.rsp')
        b=(subprocess.list2cmdline(args)+'\n').encode('utf-16')
        if initial:
            with p.open('xb') as f:f.write(b)
        assert p.read_bytes()==b,p.name
    for k,h in plan['outputs'].items():
        assert pin((overlay/k).read_bytes())==h,k
    units={}
    for unit,m in c['compile'].items():
        name=Path(unit).stem
        folder=d/'units'/name
        obj=d/'new'/m['target']/(name+'.obj')
        deps=d/'deps'/(name+'.json')
        if initial:folder.mkdir()
        values={}
        mapping={}
        for k in m['files']:
            src=m['redirect'].get(k,k)
            layer=src in plan['outputs']
            data=((overlay if layer else s)/src).read_bytes()
            values[k]=pin(data)
            mapping[k]=['overlay' if layer else 'candidate',src]
            if not initial:assert (folder/k).read_bytes()==data,k
        assert digest(values)==m['expected'],unit
        units[name]=mapping
        args=['/I'+str(folder/x[2:]) if x.startswith('/I') else x for x in m['flags']]
        args+=['/sourceDependencies',str(deps),'/Fo'+str(obj),str(folder/unit)]
        rsp(name,args)
        if mode=='compiled':
            row=read(deps)['Data']
            assert Path(row['Source'])==folder/unit and obj.stat().st_size>0
            found=set()
            for v in [row['Source']]+row['Includes']:
                f=Path(v)
                if f.is_relative_to(folder):found.add(f.relative_to(folder).as_posix().lower())
                else:assert 'microsoft visual studio' in v.lower() or 'windows kits' in v.lower(),unit
            assert found==set(values),unit
    p=d/'LAYOUT.json'
    if initial:p.write_bytes((json.dumps(units,sort_keys=True,indent=2)+'\n').encode())
    assert read(p)==units
    for target,m in c['links'].items():
        args=[]
        for a in m['flags']:
            if a=='@objects':
                for ref in m['objects']:
                    if ref.startswith('NEW/'):
                        path=d/ref
                    else:
                        path=root/ref
                        assert pin(path.read_bytes())==c['reuse'][target]['objects'][ref]
                    args.append(str(path))
            elif a.startswith('@'):
                ref=a[1:]+'/'+a[1:]+'.lib'
                path=root/'iteration-0624/rebuilt/obj'/ref
                assert pin(path.read_bytes())==c['libraries'][ref]
                args.append(str(path))
            elif a.startswith('/DEF:'):
                path=s/a[5:]
                assert pin(path.read_bytes())==m['definitions'][a[5:]]
                args.append('/DEF:'+str(path))
            else:args.append(a)
        args.append('/OUT:'+str(d/'bin'/m['output']))
        if m['output'].endswith('.dll'):
            args.append('/IMPLIB:'+str(d/'bin'/(target+'.lib')))
        rsp('link-'+target,args)
    print('PASS',mode,len(units),'unit views',sum(map(len,units.values())),'logical input bindings',len(c['links']),'links')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    main(sys.argv[1],*[Path(a).resolve() for a in sys.argv[2:]])
