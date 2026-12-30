from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0580')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
for name,folder in [('base',w.parent/'iteration-0579'),('candidate',w)]:
    txt=(folder/'candidate-src/src/server/sv_game.c').read_text('utf-8-sig')
    a=txt.index('static qboolean SV_Cod1KeyBindingQuery(')
    b=txt.index('\n}',a)+2
    body=txt[a:b]
    assert body.count('E0582 SV')==2*(name=='candidate')
    put(name+'.inc',(body+'\n').encode())
