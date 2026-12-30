from pathlib import Path
w=Path('build/native-game-runtime/iteration-0463')
prev=w.parent/'iteration-0462'
def put(name,s):
    data=(s.rstrip()+'\n').encode()
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
s=(prev/'session_fixture.inc').read_text(encoding="utf-8-sig")
put('session_fixture.inc',s)
put('enter.inc',(prev/'enter.inc').read_text(encoding='utf-8-sig'))
