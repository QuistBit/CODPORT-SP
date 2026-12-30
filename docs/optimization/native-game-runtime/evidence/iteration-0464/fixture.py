from pathlib import Path
w=Path('build/native-game-runtime/iteration-0464')
prev=w.parent/'iteration-0463'
def put(name,s):
    data=(s.rstrip()+'\n').encode()
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
s=(prev/'session_fixture.inc').read_text(encoding="utf-8-sig")
s=s.replace('static int map(uint64_t epoch){','static void map_observe(void);\nstatic int map(uint64_t epoch){map_observe();')
put('session_fixture.inc',s)
put('enter.inc',(prev/'enter.inc').read_text(encoding='utf-8-sig'))
