from pathlib import Path
import subprocess,hashlib,sys,json,shutil,re,os
root=Path.cwd()
top=root/'build/native-game-runtime'
w=top/'iteration-0602/owner-study'
src=w/'readers-src'
out=w/'integration/common-only'
inputs=out/'inputs'
base=top/'iteration-0597/full/obj'
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def lf(b):return b.replace(b'\r\n',b'\n')
def agg(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def write(p,b):
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
stand=read(out/'RESULT.json')
assert not any(row['exit']for row in stand['rows'])
assert os.environ.get('VSCMD_ARG_TGT_ARCH')=='x86'
targets=read(src/'tools/windows-x86.json')
sets=read(src/'tools/windows-headers.json')
proof=read(top/'iteration-0597/BUILD_INPUTS.json')
source=top/'iteration-0597/candidate-src'
variants={k.lower()for group in sets.values()for k in group}
original={k.lower():v for k,v in stand['control_files'].items()}
candidate={}
result=dict(targets={},pilot=read(w/'PILOT.json')['source']['after'],control=pin((out/'RESULT.json').read_bytes()))
for name in ['renderer','botlib','splines','wolf','cgame']:
    target=targets[name]
    changed={k.lower() for row in stand['rows']if row['target']==name for k in row['units']}
    deps={}
    if changed:
        for f in (out/name/'deps').glob('*.json'):
            d=read(f)['Data']
            deps[Path(d['Source']).relative_to(inputs).as_posix().lower()]=d
    assert set(deps)==changed
    flags={k.lower():{x.lower():y.lower()for x,y in sets.get(g.get('headers'),{}).items()}
       for g in target['compile']for k in g['sources']}
    given={};direct={}
    for f in (base/name/'dependencies').glob('*.json'):
        d=read(f)['Data']
        key=Path(d['Source']).relative_to(base/'inputs').as_posix().lower()
        chosen=flags.pop(key)
        for k in [d['Source']]+d['Includes']:
            f=Path(k)
            if not f.is_relative_to(base/'inputs'):continue
            local=f.relative_to(base/'inputs').as_posix().lower()
            n=chosen.get(local,local)
            if n not in given:given[n]=pin((source/n).read_bytes())
            assert n not in original or key in changed
            if n not in candidate:candidate[n]=pin(lf((src/n).read_bytes()))
            assert given[n]==candidate[n],(key,n)
        if key in deps:
            fresh=deps[key]
            for k in [fresh['Source']]+fresh['Includes']:
                f=Path(k)
                if not f.is_relative_to(inputs):continue
                local=f.relative_to(inputs).as_posix().lower()
                n=chosen.get(local,local)
                if n not in direct:direct[n]=pin(lf((src/n).read_bytes())) if n not in original else original[n]
                if local not in variants:assert pin(f.read_bytes())==direct[n],n
    assert not flags and agg(given)==proof['targets'][name]['inputs'],name
    sub=dict(fresh=len(changed),fresh_inputs=agg(direct),previous=agg(given))
    if not changed:
        library=base/name/target['output']
        assert library.suffix=='.lib'
        sub['reference_library']=pin(library.read_bytes())
    else:
        dst=out/name
        sources=[(dst if k.lower() in changed else base/name)/(Path(k).stem+'.obj')for k in target['objects']]
        assert len(set(q.name for q in sources))==len(sources)
        sub['objects']=agg({p.name:pin(p.read_bytes())for p in sources})
        args=[]
        for flag in target['link']:
            if flag=='@objects':args.extend(str(q)for q in sources);continue
            if flag.startswith('@'):
                t=flag[1:]
                flag=str(base/t/targets[t]['output'])
            elif flag.startswith('/DEF:'):flag='/DEF:'+str(inputs/flag[5:])
            args.append(flag)
        product=dst/target['output']
        assert not product.exists()
        args.append('/OUT:'+str(product))
        reply=dst/'link.rsp'
        write(reply,b'\xff\xfe'+subprocess.list2cmdline(args).encode('utf-16-le'))
        log=dst/'link.log'
        with log.open('xb') as f:rc=subprocess.run(['link.exe','@'+str(reply)],cwd=dst,stdout=f,stderr=subprocess.STDOUT).returncode
        sub.update(rc=rc,log=pin(log.read_bytes()))
        if rc:print(log.read_text(errors='replace')[-600:])
        else:sub['product']=pin(product.read_bytes())
    result['targets'][name]=sub
    print(name,len(changed),sub.get('rc'),len(direct))
assert sum(t['fresh']for t in result['targets'].values())==29
if not result['targets']['cgame']['rc']:
    checked=top/'iteration-0458/pair.exe'
    game=w.parent/'game-fields/bin/qagamex86.dll'
    assert pin(checked.read_bytes())==proof['tools']['pair.exe']
    assert pin(game.read_bytes())==read(w.parent/'BUILD_INPUTS.json')['artifacts'][game.name]
    test=subprocess.run([str(checked),str(game),str(out/'cgame/cgamex86.dll')],capture_output=True,timeout=40)
    assert test.returncode==0 and test.stdout.strip()==(w.parent/'ABI_PAIR.txt').read_bytes().strip()
    result['pair']=test.stdout.decode().strip()
    print(result['pair'])
write(out/'LINKS.json',(json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
