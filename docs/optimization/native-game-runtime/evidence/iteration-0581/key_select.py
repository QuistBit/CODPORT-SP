from pathlib import Path
w=Path('build/native-game-runtime/iteration-0581')
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
root=w/'candidate-src/src'
txt=(root/'server/sv_game.c').read_text('utf-8-sig')
a=txt.index('static qboolean SV_Cod1BindingOwner(')
b=txt.index('\n}',txt.index('static qboolean SV_Cod1KeyBindingQuery('))+2
put('server.inc',(txt[a:b]+'\n').encode())
txt=(root/'game/g_save.c').read_text('utf-8-sig')
a=txt.rindex('#if defined(COD1_GSC_TEST_WIP)',0,txt.index('} cod1BindingPause;'))
b=txt.index('\n}',txt.index('void G_CheckPendingSaveGame( void ) {'))+2
put('startup.inc',(txt[a:b]+'\n').encode())
