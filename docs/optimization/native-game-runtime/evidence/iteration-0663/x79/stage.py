"""Text-only A38+X71 staging and optional check of the actual compiler includes."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
work = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(work/'x71'))
from overlay import patch, PINS
from collections import Counter


def mark(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())


def canonical(data):
    return mark(json.dumps(data,sort_keys=True,separators=(',',':')).encode())


def read(path,sha=None):
    raw=path.read_bytes()
    if sha:
        assert mark(raw)['sha256']==sha,path
    return json.loads(raw)


def deps(kit,inputs,source):
    tree=read(kit/'obj/cg_ents.json')['Data']
    local,ext=[],[]
    for p in map(Path,[tree['Source'],*tree['Includes']]):
        if p.is_relative_to(kit/'inputs'):
            key=p.relative_to(kit/'inputs').as_posix().lower()
            assert mark(p.read_bytes())==inputs[key],key
            local.append(key)
        else:
            assert 'windows kits' in str(p) or 'microsoft visual studio' in str(p),p
            ext.append([str(p),mark(p.read_bytes())])
    assert len(inputs)==len(local)==100 and set(local)==set(inputs)
    assert local[0]=='src/cgame/cg_ents.c' and canonical(local)==source['ordered']
    assert len(ext)==145 and canonical(ext)==source['foreign_sha']


def limits():
    lines=size=0
    for n,k,width,digits in ((32768,3,18,5),(16384,6,9,5),(16384,4,13,5),(8192,24,2,4)):
        rows=(n+k-1)//k
        lines+=rows+1
        size+=9*n*width+(9+digits)*rows+128
    return dict(lines=lines+130,bytes_lf=size+128*(52*9+13)+256,
                file_limit=16*1024*1024)


def prepare(base,kit,audio,dst,check):
    assert kit!=dst and not any(ch.isspace() for ch in str(dst))
    info=read(audio/'audio-a38/RESULT.json','7d47e37d3bdebe02e44e6d869948c90de1f5905e2f3b261962f1f8c7b01d0bda')
    src=info['source']
    assert mark((kit/'obj/cg_ents.json').read_bytes())==info['dependencies']
    assert canonical(info['inputs'])==src['closure']
    deps(kit,info['inputs'],src)
    b=base/'baseline'
    root=b/'profile-src'
    cg=read(b/'cgame-inputs.json','b9892595e8e1570efc1c8b01b7638389c762965c146d8ef6541b23144c4c36ff')
    closure=read(base/'CLOSURE.json','2bca986ffc5629b7397fe3ca642d8f57e0e7f21cb7582420c0ca962cd8385f58')
    assert info['dll']==closure['artifacts']['cgamex86.dll']
    replacements=patch(kit/'inputs/src/cgame')
    expected={'cg_cod1_face_unmounted_actor.inc':'80b0da1c4238df776a37a146cc6c7c160d79910162faa63e8fd063e31cc80d89',
              'cg_cod1_turret_actor.inc':'c3b609e8c5d0c47fcf342510c42bc57a93ff62cbb1c6314e497b13f1571fd8e6'}
    assert {name:mark(raw)['sha256'] for name,raw in replacements.items()}==expected
    projected={}
    missing=sorted(info['inputs'].keys()-cg.keys())
    assert missing==['src/qcommon/cod1_actor_generic_tree14.h','src/qcommon/cod1_actor_source_pose14.h']
    changed=[]
    for key in info['inputs']:
        old=(kit/'inputs'/key).read_bytes()
        if old.replace(b'\r\n',b'\n')!=(root/key).read_bytes().replace(b'\r\n',b'\n'):
            changed.append(key)
        projected[key]=replacements.get(Path(key).name,old)
    assert sorted(changed)==sorted(closure['client_overrides']+missing)
    assert set(closure['client_overrides'])=={'src/cgame/'+name for name in PINS}
    readers={name:[] for name in expected}
    for key,t in cg.items():
        raw=(root/key).read_bytes()
        assert mark(raw)==t,key
        for inc in re.findall(rb'^\s*#\s*include\s*"([^"]+)"',projected.get(key,raw),re.M):
            name=Path(inc.decode()).name
            if name in readers:
                readers[name].append(key)
    assert readers=={'cg_cod1_turret_actor.inc':['src/cgame/cg_ents.c'],
                     'cg_cod1_face_unmounted_actor.inc':['src/cgame/cg_cod1_turret_actor.inc']}, readers
    commands={}
    for tool in ('cl','link'):
        rsp=kit/(tool+'.rsp')
        assert mark(rsp.read_bytes())==src['rsp'][tool]
        text=rsp.read_text('utf-16')
        assert text.count(str(kit))==3
        commands[rsp.name]=text.replace(str(kit),str(dst)).encode('utf-16')
    args=commands['link.rsp'].decode('utf-16').split()
    objs=[Path(a) for a in args if a.endswith('.obj')]
    assert len(objs)==33 and {p.stem.lower() for p in objs}=={Path(k).stem for k in cg if k.endswith('.c')}
    assert objs.count(dst/'obj/cg_ents.obj')==1
    assert all(p.is_file() for p in objs if p.name!='cg_ents.obj')
    origins=Counter('new' if p.is_relative_to(dst) else 'a09' if 'a09' in p.parts else
                    '0624' if 'iteration-0624' in p.parts else 'unknown' for p in objs)
    assert origins=={'new':1,'a09':3,'0624':29}
    definition,=[Path(a[5:]) for a in args if a.startswith('/DEF:')]
    assert definition.name=='cgame.def' and 'iteration-0644' in definition.parts
    sealed={k:mark(v) for k,v in projected.items()}
    manifest=dict(inputs=sealed,readers=readers,exceptions=missing,origins=origins,
                  source=src,definition=mark(definition.read_bytes()),objects=[p.name for p in objs],
                  limits=limits(),output_manifest=canonical(sealed))
    if not check:
        dst.mkdir()
        for folder in ('inputs','obj','bin','temp'):
            (dst/folder).mkdir()
        for k,v in projected.items():
            dest=dst/'inputs'/k
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(v)
        for k,v in commands.items():
            (dst/k).write_bytes(v)
        (dst/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n','utf8')
    assert read(dst/'manifest.json')==manifest
    for k,v in projected.items():
        assert (dst/'inputs'/k).read_bytes()==v
    for k,v in commands.items():
        assert (dst/k).read_bytes()==v
    if check:
        deps(dst,sealed,src)
    print(canonical(sealed),origins,limits(),check)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for key in ('base','kit','audio','dst'):
        a.add_argument(key,type=lambda name:Path(name).resolve())
    a.add_argument('--check-deps',action='store_true',dest='check')
    prepare(**vars(a.parse_args()))
