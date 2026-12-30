"""Emit one header overlay only for the pinned ordinary E0662 GAME."""
import hashlib,json,sys
from pathlib import Path
if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()

def stage(root):
    change=(root.parent/'CHANGE.json').read_bytes()
    assert sha(change)=='e33fb8ff56cff3bb8d31032f0bff3f02304466d2e68ace6816d18e436b644db2'
    pins=json.loads((here/'pins.json').read_bytes())
    for name,value in pins.items():
        assert sha((root/name).read_bytes())==value,name
    name='src/game/gsc_host/g_cod1_actor_active_prone.inc'
    assert json.loads(change)['files'][name]['result']['sha256']==pins[name]
    source=(root/name).read_text('ascii')
    s=source
    def add(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    add('} C1ProneMutation;', 'unsigned w[96];} C1ProneMutation;\n'+(here/'observe.inc').read_text('ascii'))
    marker=' memcpy(f,m->q.scalar_bits,12);\n if(m->update)'
    add(marker,' if(m->update){A63Pair(m->w+7,r->notify->ownerIdentity);m->w[13]=r->tick;A63Rows(m->w+35,r,m);}\n'+marker)
    for count,function,slot in ((2,'C1AGT14_SetAnim',32),(3,'C1AAW14_SetWeight',31)):
        start=f'for(i=0;i<{count};i++)'
        old=next(line for line in s.splitlines() if start+'if(!'+function in line)
        assert old.endswith('return 0;')
        new=old.replace(start,start+'{')+f'++m->w[{slot}];'+'}'
        if count==2:
            new+='\n if(m->update)A63Rows(m->w+55,r,m);'
        add(old,new)
    prefix=' if(!frame&&g_debugMove.integer>1)'
    old=next(line for line in s.splitlines() if line.startswith(prefix+'G_Printf("[417 prone]'))
    # Same debug predicate, same single call, unchanged first line.
    call=old[len(prefix):].replace('traces=%d\\n"','traces=%d\\n%s"').replace('queryCount);','queryCount,a63);')
    assert call.endswith('queryCount,a63);') and '\\n%s' in call
    add(old,prefix+'{\n  char a63[776];a63[0]=0;\n'
        '  if(v.q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE)\n'
        '   A63Report(a63,&v,&m->owner.graph,&lease,m->owner.actor.nativeData.actor.proneTick,now);\n  '+call+'\n }')
    for token in ('ActorGenericTransactionCore(','ActorProneWrite(','ActorProneFence(','C1AGT14_SetAnim(',
                  'C1AAW14_SetWeight(','G_Printf(','goto done;','return 0;','return 1;'):
        assert source.count(token)==s.count(token)
    return name,s.replace('\n','\r\n').encode('ascii')

if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    name,data=stage(root)
    if len(sys.argv)>2:
        out=Path(sys.argv[2]).resolve()
        assert root not in out.parents
        out.mkdir()
        (out/name).parent.mkdir(parents=True)
        (out/name).write_bytes(data)
    print(json.dumps({name:sha(data)}))
