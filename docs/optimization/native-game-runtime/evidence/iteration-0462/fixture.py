from pathlib import Path
w=Path('build/native-game-runtime/iteration-0462')
prev=w.parent/'iteration-0460'
def put(name,s):
    data=(s.rstrip()+'\n').encode()
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
s=(prev/'session_fixture.inc').read_text(encoding="utf-8-sig")
s=s.replace('static char source[1024]','static char source[4096]')
s=s.replace('void G_Printf(const char*fmt,...){(void)fmt;}','')
put('session_fixture.inc',s)
s=(w/'candidate-src/src/game/gsc_host/g_cod1_gsc_test.c').read_text(encoding="utf-8-sig")
a=s.index('static int GscTestEnter( void ) {')
put('enter.inc',s[a:s.index('static void GscTestCheckCompleted',a)])
