from pathlib import Path
import hashlib,json,sys
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def digest(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pin(p):return digest(p.read_bytes())
def canonical(d):return digest(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def plan(root,w,dest,write=False):
    nr=root/'build/native-game-runtime'
    z=nr/'iteration-0624'
    obj=z/'rebuilt/obj/cgame'
    p=obj.parent/'inputs'
    w=w/'build/worker'
    prev=w/'a09/rsp01'
    c=w/'a30/overlay01/cgame'
    result=read(here.parent/'audio-a30/RESULT.json')
    old=read(here.parent/'audio-a10/RESULT.json')
    a=read(w/'a10/inputs.json')
    pair=read(nr/'iteration-0647/PAIR.json')
    latest=read(nr/'iteration-0653/PAIR.json')
    name='cgamex86.dll'
    live=root/'build/native-campaign-runtime/e0655-first-visitor/runtime'/name
    assert canonical(a)==pair['audio']['input_digest']==old['input_digest']
    assert pin(live)==pin(prev/'bin'/name)==pair['artifacts'][name]==latest['artifacts'][name]
    assert pin(nr/'iteration-0647/cgame-inputs.json')==pin(nr/'iteration-0653/cgame-inputs.json')
    raw=read(nr/'iteration-0653/cgame-inputs.json')
    link=prev/'rsp/link-cgame.rsp'
    assert pin(link)==a['rsp/link-cgame.rsp']
    tokens=link.read_text(encoding='utf-16').split()
    objects=[Path(t) for t in tokens if t.endswith('.obj')]
    assert len(set(objects))==len(objects)==33
    defs=Path(next(k[5:]for k in tokens if k.startswith('/DEF:')))
    assert pin(defs)==a['candidate/src/cgame/cgame.def']
    groups=read(z/'paired-replay/tools/windows-x86.json')['cgame']['compile']
    rev=read(z/'paired-replay/tools/windows-headers.json')
    views={k.lower():{s.lower():v.lower()for s,v in rev[g['headers']].items()} for g in groups for k in g['sources']}
    layout=read(prev/'LAYOUT.json')
    parts={};seen=set();external=set();project=set()
    changed={k for k,v in result['bindings']['cgame'].items() if v['origin']=='overlay'}
    for o in objects:
        fresh=o.parent!=obj
        stem=o.stem
        if fresh:
            assert o==prev/'new/cgame'/o.name and pin(o)==old['objects'][o.name]
            f=prev/'deps'/(stem+'.json')
            folder=prev/'units'/stem
        else:
            assert pin(o)==a[o.relative_to(nr).as_posix()]
            f=obj/'dependencies'/(stem+'.c.json')
            folder=p
        d=read(f)['Data']
        source=Path(d['Source']).relative_to(folder).as_posix().lower()
        assert source in views and source not in seen and Path(source).stem==stem.lower()
        seen.add(source)
        local={}
        for x in map(Path,[d['Source'],*d['Includes']]):
            if not x.is_relative_to(folder):
                assert 'windows kits' in str(x) or 'microsoft visual studio' in str(x)
                external.add(x);continue
            k=x.relative_to(folder).as_posix().lower()
            if fresh:
                item=a['view/'+stem+'/'+k]
                assert item==pin(x),k
                assert layout[stem][k][1]==views[source].get(k,k)
                project.add(x)
            else:
                key=views[source].get(k,k)
                original=z/'candidate-src'/key
                project.add(original)
                assert pin(original)==raw[key],key
                item=digest(original.read_bytes().replace(b'\r\n',b'\n'))
            local[k]=item
        if stem=='cg_ents':
            assert not fresh and local.keys()==result['bindings']['cgame'].keys()
        else:assert not changed.intersection(local),stem
        parts[o.name]=dict(object=pin(o),closure=canonical(local),count=len(local),dep=pin(f),a10=fresh)
    assert seen==views.keys()
    if write:
        assert dest.parent==w/'a31' and not dest.exists()
        dest.mkdir()
        for sub in ('bin','obj','inputs','temp'):(dest/sub).mkdir()
    for k,item in result['bindings']['cgame'].items():
        origin=item['origin']
        src=c/k if origin=='overlay' else z/'candidate-src'/origin
        data=src.read_bytes().replace(b'\r\n',b'\n')
        assert digest(data)==item['effective']
        f=dest/'inputs'/k
        if write:
            f.parent.mkdir(parents=True,exist_ok=True)
            with f.open('xb') as stream:stream.write(data)
        assert f.read_bytes()==data
    args=(obj/'compile-1.rsp').read_text(encoding='utf-16').split()
    assert args[-3]=='/sourceDependencies' and Path(args[-1])==p/'src/cgame/cg_ents.c'
    args[args.index('/MP2')]='/MP1'
    args[-2:]=[str(dest/'obj/cg_ents.json'),'/Fo'+str(dest/'obj/cg_ents.obj'),str(dest/'inputs/src/cgame/cg_ents.c')]
    tokens[tokens.index(str(obj/'cg_ents.obj'))]=str(dest/'obj/cg_ents.obj')
    for key,name in [('/OUT:','cgamex86.dll'),('/IMPLIB:','cgame.lib')]:
        i,=[i for i,t in enumerate(tokens) if t.startswith(key)]
        tokens[i]=key+str(dest/'bin'/name)
    for k,cmd in [('cl',args),('link',tokens)]:
        assert all(' ' not in x for x in cmd)
        file=dest/(k+'.rsp')
        data=' '.join(cmd).encode('utf-16')
        if write:file.write_bytes(data)
        assert data==file.read_bytes()
    return dict(parts=parts,total=len(project),foreign=len(external),
        external=canonical(sorted([[f.name,pin(f)] for f in external],key=lambda t:(t[0],t[1]['sha256']))),
        input=canonical(result['bindings']['cgame']),baseline=pin(live),definition=pin(defs),
        pair=pin(nr/'iteration-0647/PAIR.json'),selected=pin(nr/'iteration-0653/PAIR.json'))
if __name__=='__main__':
    print(json.dumps(plan(Path(sys.argv[1]).resolve(),Path.cwd().resolve(),Path(sys.argv[2]).resolve(),sys.argv[3:] == ['create']),sort_keys=True))
