"""Read-only E0659 / M67 consumer audit. Arguments: iteration-0657, M67 overlay."""
import hashlib, json, re, sys
from pathlib import Path

if not __debug__:
    raise RuntimeError('Assertions required')
root,overlay=map(Path,sys.argv[1:])
src=root/'candidate-src'
old=root.parent/'iteration-0624/rebuilt/obj'
audio=root.parent/'iteration-0647'
here=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_bytes())
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(o):
    return pin(json.dumps(o,sort_keys=True,separators=(',',':')).encode())

pair=read(root/'PAIR.json')
game=read(root/'GAME.json')
assert pair['game']==game and pair['abi']==[86,61] and pair['protocol']==61
assert pair['artifacts']['qagamex86.dll']['sha256']=='21eca5394149404625b756cd1abeab1a91ae79637fad1b5f05ac257333c15dbf'
cfg=read(src/'tools/windows-x86.json')
aliases=read(src/'tools/windows-headers.json')
inputs={n:read(root/(n+'-inputs.json')) for n in cfg}
assert digest(inputs['game'])==game['revision_aware_inputs']
out=read(here.parent/'motion-m67/receipt.json')['overlay']
changes={'src/game/'+k for k in out}
assert len(changes)==12
shared=changes&inputs['cgame'].keys()
assert {Path(k).name for k in shared}=={'bg_pmove.c','bg_slidemove.c','bg_cod1_step.h','cod_step.c'}
for n in cfg.keys()-{'game','cgame'}:
    assert not changes.intersection(inputs[n])
assert not any(changes.intersection(v) for v in aliases.values())
for k,h in out.items():
    path='src/game/'+k
    assert pin((overlay/k).read_bytes())['sha256']==h
    assert pin((src/path).read_bytes())==inputs['game'][path]
    if path in shared:
        assert inputs['game'][path]==inputs['cgame'][path]

# Match only the pinned insertions, never preprocess arbitrary C.
guard='#if defined(GAMEDLL) && defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'
counts={}
for k in sorted(shared):
    name=Path(k).name
    s=(overlay/name).read_text(encoding='utf8')
    baseline=(src/k).read_text(encoding='utf8')
    assert '__LINE__' not in baseline and 'M67' not in baseline
    if name in ('bg_pmove.c','bg_slidemove.c'):
        i=s.index(guard+'extern void M67PM')
        j=s.index('#endif\n',i)+len('#endif\n')
        assert s[i:j].split('#else\n')[1]==('#define M67_NOTE(p,k,n,a,t) ((void)0)\n'
                                              '#define M67_ADD(k,n,t) PM_AddTouchEnt(n)\n#endif\n')
        if name=='bg_slidemove.c':
            assert s.index('#include "bg_cod1_step.h"')>=j
        s=s[:i]+s[j:]
    if name=='cod_step.c':
        i=s.index(guard)
        j=s.index('#endif\n',i)+len('#endif\n')
        assert s[i:j].split('#else\n')[1]=='        touch(m,tr.entity);\n#endif\n'
        s=s[:i]+'        touch(m,tr.entity);\n'+s[j:]
    lines=s.splitlines(keepends=True)
    notes=[i for i,l in enumerate(lines) if l.strip().startswith('M67_NOTE(')]
    for i in notes:
        assert lines[i-1].rstrip().endswith((';','{')) and lines[i].strip().endswith(');')
    s=''.join(l for i,l in enumerate(lines) if i not in notes)
    for num in (15,16):
        s=s.replace(f'M67_ADD({num},trace.entityNum,&trace);','PM_AddTouchEnt( trace.entityNum );')
    s=s.replace('M67_ADD(17,PM_FromCodEntity(m.touches[i]),NULL);','PM_AddTouchEnt(PM_FromCodEntity(m.touches[i]));')
    assert s==baseline,name
    counts[name]=len(notes)
assert sum(counts.values())==10

# E0626 dependency receipts for reused objects, E0659 replacements for group 1.
summary={}
def flags(rsp,g,sources):
    args=rsp.read_text('utf16').split()
    fixed=[s for s in g['flags'] if not s.startswith('/I')]
    assert args[:len(fixed)]==fixed
    assert not any(s.startswith(('/D','/U','/FI')) for s in args[len(fixed):])
    assert set(s.replace('\\','/').split('/src/')[-1] for s in args if s.endswith('.c'))=={s[4:] for s in sources}
    return pin(rsp.read_bytes())['sha256']

for n in ('game','cgame'):
    hits={}
    responses={}
    for i,g in enumerate(cfg[n]['compile']):
        responses[str(i)]=flags(old/n/f'compile-{i}.rsp',g,g['sources'])
        f=g['flags']
        assert '/fp:precise' in f
        if n=='game':
            assert {'/DGAMEDLL','/DCOD1_GSC_TEST_WIP=1','/GL','/Ob2'}<=set(f)
        else:
            assert {'/DCGAMEDLL','/Ob1'}<=set(f) and not any(x.startswith(('/DGAMEDLL','/DCOD1_GSC_TEST_WIP')) for x in f)
        header=g.get('headers')
        alias=aliases.get(header,{})
        for path in g['sources']:
            current=path in game['compiled']
            base=root/'game-fields/obj' if current else old
            dep=read(base/n/'dependencies'/(Path(path).name+'.json'))['Data']
            key='/candidate-src/' if current else '/inputs/'
            def local(p):
                return p.lower().replace('\\','/').split(key)[-1]
            assert local(dep['Source'])==path.lower()
            paths={path}|{local(v) for v in dep['Includes']}
            used=paths&changes
            if not used:
                continue
            assert path in used
            mapped={k:alias[k] for k in sorted(paths&alias.keys())}
            resolved={alias.get(k,k).lower() for k in paths if k.startswith(('src/','main/'))}
            for p in resolved:
                assert pin((src/p).read_bytes())==inputs[n][p],p
            hits[path]=dict(header=header,used=sorted(used),mapped=mapped)
    summary[n]=dict(consumers=hits,responses=responses)
    assert len(hits)==(10 if n=='game' else 3)
    assert set.union(*(set(v['used']) for v in hits.values()))==(changes if n=='game' else shared)
    if n=='game':
        assert {k for k,v in hits.items() if not v['header']}==set(game['compiled'])
        for tag,h in game['responses'].items():
            if tag=='link':
                continue
            rsp=root/'game-fields/obj/game'/(tag+'.rsp')
            unit='src/'+rsp.read_text('utf16').split()[-1].replace('\\','/').split('/src/')[-1]
            assert unit in game['compiled']
            assert flags(rsp,cfg[n]['compile'][1],[unit])==h['sha256']

def includes(p):
    return re.findall(r'^\s*#\s*include\s+([^\n]+)',p.read_text(encoding='utf-8-sig'),re.M)
host='gsc_host/g_cod1_entity_host.c'
omit='gsc_host/g_cod1_actor_spawn_sight.inc'
for k in out:
    before=includes(src/'src/game'/k)
    if k==host:
        i=before.index('"g_cod1_actor_spawn_sight.inc"')
        before[i:i+1]=includes(src/'src/game'/omit)
    assert before==includes(overlay/k),k
all_game=dict(inputs['game'])
for k in out:
    all_game['src/game/'+k]=pin((overlay/k).read_bytes())
del all_game['src/game/'+omit]
assert len(all_game)==1116
actor=(src/'src/game/gsc_host/g_cod1_actor_animation_motion.inc').read_text('utf8')
for token in ('#define cod_step C1AM14_Step','#include "../cod_step.c"','c=calloc(1,sizeof(*c))',
              'C1AM14_Step(&move,1,ActorAnimationMotionTrace,c)','C1AM14_Slide(&move,0,ActorAnimationMotionTrace,c)'):
    assert token in actor
assert 'if(!ctx||ctx!=m67.current||m67.closed)return;' in (overlay/'gsc_host/g_cod1_actor_registry.inc').read_text('utf8')

# The campaign observer came from /0647 audio A10, not the plain /0657 GAME pairing.
plan=read(audio/'audio-a09/PLAN.json')
closure=read(audio/'audio-a09/CLOSURE.json')
a10=read(audio/'audio-a10/RESULT.json')
assert a10['closure']==pin((audio/'audio-a09/CLOSURE.json').read_bytes())
assert a10['plan']==pin((audio/'audio-a09/PLAN.json').read_bytes())
assert pair['audio']['previous']==a10['input_digest']
cg=inputs['cgame']
assert digest(cg)==plan['inputs']['cgame']['original']
extras={p:v for p,v in plan['outputs'].items() if p.startswith('src/cgame/')}
assert not changes.intersection(plan['outputs'])
cg={**cg,**extras}
assert digest(cg)==plan['inputs']['cgame']['expected']
assert len(cg)==263 and len(extras)==6
assert all(not changes.intersection(v['files']) for k,v in closure['compile'].items() if k.startswith('src/cgame/'))
reuse=closure['reuse']['cgame']['objects']
assert len(reuse)==30 and len(closure['links']['cgame']['objects'])==33
objects={}
for path in summary['cgame']['consumers']:
    obj='iteration-0624/rebuilt/obj/cgame/'+Path(path).stem+'.obj'
    assert obj in closure['links']['cgame']['objects'] and obj in reuse
    objects[obj]=reuse[obj]
for k in ('cgamex86.dll','uix86.dll'):
    assert pair['artifacts'][k]==read(audio/'PAIR.json')['audio']['unchanged'][k]==a10['files'][k]!=game['artifacts'][k]
assert pair['artifacts']['cgamex86.dll']['sha256']=='3c03ef43ee9bd627fcde9b460265e5ac9eae3d32be2020f28af3ef120a6939a0'
print(json.dumps(dict(abi=pair['abi'],before=pair['artifacts'],groups=summary,disabled_notes=counts,
                      expected_game_if_only_inline_removed=digest(all_game),cgame_inputs=digest(cg),cgame_overlay=sorted(extras),objects=objects,
                      shared={p:cg[p] for p in sorted(shared)}),sort_keys=True,indent=2))
