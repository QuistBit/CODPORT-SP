from pathlib import Path
import sys,zipfile,hashlib,json
w=Path('build/native-game-runtime/iteration-0438')
base=w.parent/'iteration-0437/joint'
j=w/'joint'
src=w/'candidate-src/src'
g=src/'game'
h=g/'gsc_host'
def text(p):return p.read_text(encoding="utf-8-sig")
def piece(p,b,e):
    raw=text(p)
    start=raw.index(b)
    return raw[start:raw.index(e,start)].rstrip()
def save(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (j/name).read_bytes()==data
    else:
        (j/name).parent.mkdir(exist_ok=True,parents=True)
        (j/name).write_bytes(data)
for name in ['basic.inc','frame.inc','life.inc','session_fixture.inc','model_fixture.inc','spatial.inc','driver.inc','first.atr','second.atr','extracted.inc','dispatch.inc',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(name,(base/name).read_bytes())
save('compare.inc',text(Path(__file__).parent/'compare.inc').rstrip()+'\n')
for name in ['host.c','engine.c']:
    a=text(base/name).replace('xmodel/parachute_animrig','xmodel/c47').replace('TAG_player','TAG_origin').replace('tag_player','tag_origin').replace('lookup.index==2','lookup.index==0').replace('row->index==2','row->index==0').replace('savedTag.index==2','savedTag.index==0')
    if name=='engine.c':
        a=a.replace('static void linkProbe(sharedEntity_t *ent) {','#include "compare.inc"\nstatic void linkProbe(sharedEntity_t *ent) {')
        mark='assert(execute(GAME_RUN_FRAME,17000,0)==COD1_FRAME_DONE);'
        a=a.replace(mark,mark+'\n    compareMissing(s);')
    save(name,a)
