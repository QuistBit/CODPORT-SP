"""At the first real partial return substitute an actual GAME setmodel.
The test driver explicitly reselects the current DObj, as a consumer would."""
from pathlib import Path
ev=Path('docs/optimization/native-game-runtime/evidence/iteration-0412')
a=(ev/'clock.py').read_text(encoding="utf-8")
def sub(old,new):
    global a
    assert a.count(old)==1,old
    a=a.replace(old,new)
sub('Path(__file__).with_name("original.py")','(ev/"original.py")')
sub('import zipfile',"""import zipfile
work=Path('build/native-game-runtime/iteration-0415')""")
sub('mode=sys.argv[3]',"mode='uninterrupted'")
sub('initial=record()',"""initial=record()
publish('publish client before playback',[])
assert server_id()==client_id()
swap=None""")
sub("        if mode=='stop' and len(sent)==1:", """        if tick==99:
            assert not attempt and len(sent)==1 and word(strings+8*42)==1
            prev=packed()
            old=server_id()
            setmodel('change model during partial',4)
            assert server_id()!=old and client_id()==old and tree(old)==tree(server_id())==t
            dobj=obj(server_id())
            assert word(dobj+18)==owner_id and packed()==prev and word(strings+8*42)==1
            swap=[old,server_id(),get(obj(old)+12)-t,get(dobj+12)-t,owner_id]
        if mode=='stop' and len(sent)==1:""")
sub("    else:raise AssertionError(tick)", """    else:raise AssertionError(tick)
    if tick==99:
        publish('finish partial frame',[])
        assert server_id()==client_id() and word(strings+8*42)==1""")
sub("(work/f'{mode}.bin').write_bytes(trace)", """assert swap and result['trace_sha256']==json.loads((ev/'iteration-0412/uninterrupted.json').read_bytes())['trace_sha256']
result.update(swap=swap,controlled='Actual replacement at first partial return, driver reselects new server DObj. No registered VM waiter.')""")
sub("(work/f'{mode}.json')","(work/'swap.json')")
exec(a)
