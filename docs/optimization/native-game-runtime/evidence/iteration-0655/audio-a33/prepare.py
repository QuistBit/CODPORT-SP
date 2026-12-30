"""Prepare or verify exactly one ENGINE unit for explicit quit in the A31 diagnostic build."""
from pathlib import Path
import json,sys,hashlib
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def digest(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pin(p):return digest(p.read_bytes())
def canonical(d):return digest(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def named(rows,name):
    x,=[x for x in rows if x['name']==name]
    return {k:x[k] for k in ('bytes','sha256')}
def delta(body):
    old=b'\t\tSV_Shutdown( "Server quit\\n" );\n\t\tCL_Shutdown();'
    new=old.replace(b'\n',b'\n#ifndef DEDICATED\n\t\t{ extern void CL_ShutdownCGame(void); CL_ShutdownCGame(); }\n#endif\n')
    assert body.count(old)==1 and old in body.split(b'void Com_Quit_f( void ) {',1)[1].split(b'\n}',1)[0]
    return body.replace(old,new)
def plan(root,w,kit,mode):
    nr=root/'build/native-game-runtime'
    z=nr/'iteration-0624/rebuilt/obj'
    tree=nr/'iteration-0626/candidate-src'
    i=nr/'iteration-0653'
    obj=z/'wolf'
    prior=w/'build/worker/a23/set01'
    a=read(here.parent/'audio-a23/RESULT.json')
    b=read(i/'PAIR.json')
    assert a['abi']==b['abi']==[86,61] and a['protocol']==b['protocol']==61
    assert a['engine']==b['artifacts']['WolfSP.exe']==pin(i/'audio/bin/WolfSP.exe')==pin(prior/'bin/WolfSP.exe')
    archive=read(prior/'INPUTS.json')
    assert canonical(archive)==a['archives'] and len(archive)==a['archive_count']
    oldlink=prior/'rsp/link.rsp'
    assert pin(oldlink)==named(a['operations']['link']['inputs'],'link.rsp')
    objects=[];libs=[];unique=set()
    l=oldlink.read_text(encoding='utf-16').split()
    for f in map(Path,l):
        if not f.is_absolute():continue
        assert f not in unique
        unique.add(f)
        if f.is_relative_to(nr):
            assert pin(f)==archive[f.relative_to(nr).as_posix()]
        else:
            assert f.parent==prior/'obj' and f.stem in ('snd_dma','snd_mix')
            assert pin(f)==named(a['operations']['compile-'+f.stem]['outputs'],f.name)
        if f.suffix=='.obj':objects.append(f.name)
        else:assert f.suffix=='.lib';libs.append(f.name)
    assert len(set(objects))==len(objects)==62 and len(libs)==3
    assert sorted(libs)==['botlib.lib','renderer.lib','splines.lib']
    assert {'common.obj','snd_dma.obj','snd_mix.obj','win_snd.obj'}<=set(objects)
    group,=[g for g in read(tree/'tools/windows-x86.json')['wolf']['compile'] if 'src/qcommon/common.c' in g['sources']]
    assert not group.get('headers')
    f=obj/'dependencies/common.c.json'
    assert pin(f)==archive[f.relative_to(nr).as_posix()]
    def closure(dep,folder):
        data=read(dep)['Data']
        local=[];external=[]
        for p in map(Path,[data['Source'],*data['Includes']]):
            if p.is_relative_to(folder):local.append(p.relative_to(folder).as_posix())
            else:
                assert 'windows kits' in str(p) or 'microsoft visual studio' in str(p)
                external.append([p.name,pin(p)])
        return local,external
    local,ext=closure(f,z/'inputs')
    assert len(set(local))==16 and local[0]=='src/qcommon/common.c'
    write=mode=='create'
    if write:
        assert kit.parent==w/'build/worker/a33' and not kit.exists()
        kit.mkdir()
        for sub in ('obj','inputs','temp','bin'):(kit/sub).mkdir()
    def provide(p,data):
        if write:
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as fd:fd.write(data)
        assert p.read_bytes()==data
    m=read(i/'wolf-inputs.json')
    effective={}
    for k in local:
        source=tree/k
        assert pin(source)==archive[source.relative_to(nr).as_posix()]==m[k]
        blob=source.read_bytes().replace(b'\r\n',b'\n')
        if k==local[0]:
            assert (z/'inputs'/k).read_bytes()==blob
            before=digest(blob)
            blob=delta(blob)
        effective[k]=digest(blob)
        provide(kit/'inputs'/k,blob)
    rsp=obj/'compile-1.rsp'
    assert pin(rsp)['sha256']=='8aabcfdb491136a8d62d3a117387ed5c8d7ddc56bb44cc502aee65c8df80628e'
    args=rsp.read_text(encoding='utf-16').split()
    n=args.index('/sourceDependencies')
    assert {Path(p).relative_to(z/'inputs').as_posix().lower() for p in args[n+2:]}=={k.lower() for k in group['sources']}
    args=args[:n+1]+[str(kit/'obj/common.json'),'/Fo'+str(kit/'obj/common.obj'),str(kit/'inputs'/local[0])]
    args[args.index('/MP2')]='/MP1'
    l[l.index(str(obj/'common.obj'))]=str(kit/'obj/common.obj')
    l[l.index('/OUT:'+str(prior/'bin/WolfSP.exe'))]='/OUT:'+str(kit/'bin/WolfSP.exe')
    l.append('/MAP:'+str(kit/'engine.map'))
    for key,cmd in [('cl',args),('link',l)]:
        assert not any(' ' in x for x in cmd)
        provide(kit/(key+'.rsp'),' '.join(cmd).encode('utf-16'))
    if mode=='compiled':assert closure(kit/'obj/common.json',kit/'inputs')==(local,ext)
    return dict(base=a['engine'],prior=pin(oldlink),reuse=61,libraries=libs,inputs=effective,
        original=before,external=canonical(ext),foreign=len(ext),group=pin(rsp),
        dependencies=pin(f),objects=objects,abi=b['abi'],protocol=b['protocol'])
if __name__=='__main__':
    print(json.dumps(plan(Path(sys.argv[1]).resolve(),Path.cwd().resolve(),Path(sys.argv[2]).resolve(),sys.argv[3]),sort_keys=True))
