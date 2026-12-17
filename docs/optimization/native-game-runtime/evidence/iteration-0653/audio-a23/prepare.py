"""A22 on E0626 plus its existing PCM output. No diagnostic source overlays."""
from pathlib import Path
import hashlib,json,subprocess,sys
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
a22=here.parent/'audio-a22'
def read(p):return json.loads(p.read_bytes())
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def digest(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def deps(path,root):
    row=read(path)['Data']
    names=set()
    for k in [row['Source']]+row['Includes']:
        f=Path(k).resolve()
        if f.is_relative_to(root):names.add(f.relative_to(root).as_posix().lower())
        else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower()
    return names

def prepare(nr,d,mode):
    assert mode in ('stage','verify','compiled')
    stage=mode=='stage'
    if stage:
        assert d.parent==Path('build/worker/a23').resolve()
        d.mkdir()
        for folder in ('deps','bin','rsp','units','obj'):(d/folder).mkdir()
    snapshots={}
    def take(p,expected=None):
        data=p.read_bytes()
        h=pin(data)
        assert not expected or h==expected,p.name
        key=p.relative_to(nr).as_posix()
        assert snapshots.setdefault(key,h)==h
        return data
    def provide(path,data):
        if stage:
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        assert path.read_bytes()==data,path.name
    def rsp(name,args):
        provide(d/'rsp'/(name+'.rsp'),(subprocess.list2cmdline(args)+'\n').encode('utf-16'))
    for k,h in read(here/'pins.json').items():take(nr/k,h)
    for k,h in [('fix.py','eac1a2ab24e4df1b39deb4a3c5a277150d906597a36d09040ccd482da761cfce'),
                ('RESULT.json','48bd9448452975e127da3c82a5c663518aff0f1acef0c03f20021596f6af1690')]:
        assert pin((a22/k).read_bytes().replace(b'\r\n',b'\n'))['sha256']==h
    sys.path.insert(0,str(a22))
    import fix
    assert Path(fix.__file__).resolve()==a22/'fix.py'
    old=nr/'iteration-0624'
    base=old/'rebuilt/obj'
    trial=nr/'iteration-0626'
    tree=trial/'candidate-src'
    pcm=trial/'pcm'
    client=nr/'iteration-0605'
    approved=read(old/'REBUILT.json')
    m=read(trial/'PCM.json')
    pair=read(trial/'PAIR.json')
    assert approved['experiment']==m['engine_source']=='E0626'
    assert pair['engine']==m and pair['game']==read(trial/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    assert pair['artifacts']==read(trial/'BUILD_INPUTS.json')['artifacts']
    assert m['base_engine']==approved['artifacts']['WolfSP.exe']
    take(old/'rebuilt/bin/WolfSP.exe',m['base_engine'])
    assert m['engine']==pair['artifacts']['WolfSP.exe']
    take(pcm/'bin/WolfSP.exe',m['engine'])
    for k in ('qagamex86.dll','cgamex86.dll','uix86.dll'):
        folder=trial/'game-fields/bin' if k=='qagamex86.dll' else client/'observer/bin'
        take(folder/k,pair['artifacts'][k])
    for key,k in [('GAME','abi.exe'),('PAIR','pair.exe')]:
        take(old/k,approved['tests'][key]['driver'])
        take(trial/('ABI_'+key+'.txt'),pair['game']['tests'][key])
    take(trial/'ABI_OBSERVER.txt',pair['observer_abi'])
    assert pair['observer_abi']==pair['game']['tests']['PAIR']
    for k in ('tools/windows-x86.json','tools/windows-headers.json'):
        h=read(client/'BUILD_INPUTS.json')['inputs'][k]
        assert take(tree/k,h)==take(old/'candidate-src'/k,h)
    cfg=read(tree/'tools/windows-x86.json')['wolf']
    headers=read(tree/'tools/windows-headers.json')
    catalog=read(trial/'wolf-inputs.json')
    assert len(catalog)==304 and catalog==read(old/'wolf-inputs.json')
    wolf=approved['targets']['wolf']
    assert digest(catalog)==wolf['revision_aware_inputs']
    for k,h in catalog.items():take(tree/k,h)
    assert pin(b'\n'.join(take(x) for x in sorted((base/'wolf').glob('*.log'))))==wolf['compiler_logs']
    assert pin(take(pcm/'obj/compile.log')+take(pcm/'obj/link.log'))==m['compile_and_link']
    for k,h in m['responses'].items():take(pcm/'obj'/(k+'.rsp'),h)
    refs=read(trial/'engine-reused.json')
    assert len(refs)==64 and digest(refs)==m['reused']
    for k,h in refs.items():take(base/k,h)
    take(pcm/'obj/win_snd.obj',m['rebuilt']['win_snd.obj'])
    tested=read(a22/'RESULT.json')
    for k,h in tested['closure'].items():take(tree/'src/client'/k,h)
    raw={k:take(tree/'src'/k, catalog['src/'+k]) for k in fix.PINS}
    layers={'src/'+k:v for k,v in fix.transform(raw).items()}
    assert fix.OUTPUTS==tested['output']
    changed={k:dict(before=catalog[k],after=pin(v)) for k,v in layers.items()}
    objects=[];prior=[];edges={};units={};consumers={k:[] for k in layers}
    groups={v.lower():g for g in cfg['compile'] for v in g['sources']}
    assert len(cfg['objects'])==m['engine_tu']==62
    for name in cfg['objects']:
        unit=name.lower()
        stem=Path(name).stem
        is_pcm=stem=='win_snd'
        folder=pcm/'obj' if is_pcm else base/'wolf'
        root=pcm/'inputs' if is_pcm else base/'inputs'
        dep=folder/'dependencies'/(Path(name).name+'.json')
        take(dep)
        names=deps(dep,root)
        assert unit in names and Path(read(dep)['Data']['Source'])==root/unit
        g=groups[unit]
        mapping={k.lower():v.lower() for k,v in headers.get(g.get('headers'),{}).items()}
        view={k:mapping.get(k,k) for k in sorted(names)}
        oldset={k:m['changed'][v] if is_pcm and v in m['changed'] else catalog[v] for k,v in view.items()}
        if is_pcm:
            assert digest(oldset)==m['inputs'] and len(oldset)==14
            for k,h in oldset.items():take(root/k,h)
        edges[unit]=digest(oldset)
        obj=folder/(stem+'.obj')
        assert obj.relative_to(nr).as_posix() in snapshots
        prior.append(str(obj))
        used=set(layers)&set(view.values())
        if not used:
            objects.append(str(obj))
            continue
        assert stem in ('snd_dma','snd_mix')
        for k in used:consumers[k].append(unit)
        root=d/'units'/stem
        bound={}
        for k,v in view.items():
            b=layers[v] if v in layers else take(tree/v,catalog[v])
            provide(root/k,b)
            bound[k]=pin(b)
        flags=g['flags']
        assert all(not x.upper().startswith(('/MP','/I','/DCODPORT_A')) for x in flags)
        original=take(base/'wolf/compile-2.rsp').decode('utf-16')
        assert original.split(' /sourceDependencies')[0]==' '.join(flags+['/MP2'])
        assert str(base/'inputs'/name).lower() in original.lower()
        obj=d/'obj'/(stem+'.obj')
        dep=d/'deps'/(stem+'.json')
        rsp(stem,flags+['/MP1','/sourceDependencies',str(dep),'/Fo'+str(obj),str(root/unit)])
        objects.append(str(obj))
        units[unit]=dict(consumes=sorted(used),inputs=len(bound),before=edges[unit],
                         after=digest(bound),flags=flags+['/MP1'],mapping=view)
        if mode=='compiled':
            assert deps(dep,root)==set(bound)
            assert Path(read(dep)['Data']['Source'])==root/unit and obj.stat().st_size>0
    assert len(edges)==len(set(objects))==62 and len(units)==2
    assert all(len(v)==1 for v in consumers.values())
    def command(paths,exe):
        args=[]
        for flag in cfg['link']:
            if flag=='@objects':args.extend(paths)
            elif flag.startswith('@'):
                k=flag[1:]+'/'+flag[1:]+'.lib'
                assert k in refs
                args.append(str(base/k))
            else:args.append(flag)
        return args+['/OUT:'+str(exe)]
    assert (pcm/'obj/link.rsp').read_text('utf-16').strip()==subprocess.list2cmdline(command(prior,pcm/'bin/WolfSP.exe'))
    rsp('link',command(objects,d/'bin/WolfSP.exe'))
    result=dict(changes=changed,units=units,consumers=consumers,baseline=m['engine'],
                objects=62,reused=60,libraries=m['libraries'],archives=digest(snapshots),
                archive_count=len(snapshots),edges=digest(edges),drivers=pair['game']['tests'],
                modules={k:v for k,v in pair['artifacts'].items() if k.endswith('.dll')})
    for k,v in [('INPUTS',snapshots),('CLOSURE',result)]:
        provide(d/(k+'.json'),(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
    print('PASS',mode,result['archives'],len(snapshots),{k:v['inputs'] for k,v in units.items()})
    return result

if __name__=='__main__':
    prepare(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3])
