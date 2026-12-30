"""Build no binaries. Emit numbered diagnostic text overlays and verify A08 provenance."""
from pathlib import Path
import hashlib,json,sys
here=Path(__file__).resolve().parent
prior=here.parent/'audio-a08'
pins=json.loads((here/'pins.json').read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return {'sha256':sha(b),'bytes':len(b)}
def digest(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def old(name):
    data=(prior/name).read_bytes().replace(b'\r\n',b'\n')
    if sha(data)!=pins['prior'][name]:raise ValueError(name)
    return data
def text_edit(path,edits):
    body=path.read_bytes()
    for before,after in edits:
        assert body.count(before.encode())==1,before
        body=body.replace(before.encode(),after.encode())
    path.write_bytes(body)
def numbered(d):
    # Private queue event counters advance before capacity checks. Each output
    # batch carries the ordinal, size and overflow even if the warning is lost.
    for rel,tag,count,lost,end in [
        ('game/gsc_host/g_cod1_loop_sound_host.inc','A06 G','n','lost','code'),
        ('cgame/cg_cod1_loop_sound.inc','A06 CG','n','lost','code'),
        ('client/snd_cod1_loop_sound.inc','A07','b->n','b->lost','count')]:
        event='A07Event' if tag=='A07' else 'A06Event'
        edits=[('} '+event+';', ' uint64_t serial; } '+event+'; static uint64_t a09Serial;'),
               ('['+tag+'] %s ','['+tag+'] %s n=%llu j=%u total=%u lost=%u '),
               ('r->tag,r->','r->tag,r->serial,i+1,'+count+','+lost+',r->')]
        if tag!='A07':
            edits.extend([('if(a06Count>=128)', '++a09Serial;if(a06Count>=128)'),
                          ('r->tag=tag;', 'r->serial=a09Serial;r->tag=tag;')])
        if tag=='A06 CG':
            edits.append(('if(!ok || (ok==C1L_PLAYING)!=row.audible || !(r.frame%64)) A06_PKT("REFRESH"', 'A06_PKT("REFRESH"'))
        text_edit(d/'src'/rel,edits)
    text_edit(d/'src/client/snd_cod1_loaded_owner.inc',[
        ('if(a07Queue.n>=16)','++a09Serial;if(a07Queue.n>=16)'),
        ('t->tag=tag;', 't->serial=a09Serial;t->tag=tag;')])
def compose(root,ev,d):
    assert not d.exists() and not d.is_relative_to(here) and not d.is_relative_to(prior)
    # Execute only the previously verified A08 transformation, with the three
    # source/manifest selectors advanced together. No replay on iteration 0641.
    code=old('compose.py').decode()
    assert code.count('641')==3 and code.count("here/'pins.json'")==1
    code=code.replace('641','644').replace("here/'pins.json'","delta/'pins.json'")
    scope={'__file__':str(prior/'compose.py'),'__name__':'a09_delta','delta':here}
    exec(compile(code,'A08-on-E0646','exec'),scope)
    result=scope['replay'](root,ev,d)
    ref=json.loads(old('PLAN.json'))
    assert result['outputs']==ref['outputs'] and result['units']==ref['units']
    assert all(v==ref['inputs'][k] for k,v in result['inputs'].items() if k!='game')
    def data(name):return json.loads((root/'iteration-0644'/name).read_bytes())
    proof=data('GAME.json')
    assert proof['experiment']=='E0646' and proof['base']=='E0643'
    changes=proof['source']['changes']
    assert sorted(Path(k).name for k in changes)==['g_cod1_actor_goal.inc','g_cod1_actor_scripted_controller.inc']
    assert list(proof['affected'])==['game/g_cod1_entity_host.c.json']
    old_game=json.loads((root/'iteration-0641/game-inputs.json').read_bytes())
    new_game=data('game-inputs.json')
    assert digest(old_game)==ref['inputs']['game']['original']
    assert new_game=={**old_game,**changes}
    numbered(d)
    outputs={k:pin((d/k).read_bytes()) for k in result['outputs']}
    result['numbered']={k:h for k,h in outputs.items() if h!=result['outputs'][k]}
    assert len(result['numbered'])==4
    result.update(outputs=outputs,experiment='A09',basis='E0646',base_delta=changes)
    for target,dirs in [('cgame',['cgame']),('ui',['ui']),('wolf',['client','win32']),('game',['game'])]:
        items=data(target+'-inputs.json')
        items.update({k:v for k,v in outputs.items() if k.split('/')[1] in dirs})
        result['inputs'][target]['expected']=digest(items)
    return result
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    root,ev,d=[Path(p).resolve() for p in sys.argv[1:]]
    plan=compose(root,ev,d)
    from closures import audit
    closure=audit(root,d,plan)
    for k,obj in [('PLAN',plan),('CLOSURE',closure)]:
        path=d/(k+'.json')
        path.write_bytes((json.dumps(obj,indent=2,sort_keys=True)+'\n').encode())
        ref=here/path.name
        if ref.exists():assert obj==json.loads(ref.read_bytes())
        print(k,sha(path.read_bytes()))
