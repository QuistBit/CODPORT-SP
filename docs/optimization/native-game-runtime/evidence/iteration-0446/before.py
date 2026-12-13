from pathlib import Path
w=Path('build/native-game-runtime/iteration-0446')
s=w.parent/'iteration-0445/candidate-src/src'
code=(s/'client/cl_input.c').read_bytes()
def piece(data,start,end):
    a=data.index(start)
    return data[a:data.index(end,a)]
def body(data,start):return piece(data,start,b'\n}')+b'\n}'
def emit(name,pieces):
    data=b'\n'.join(pieces)+b'\n'
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
emit('before.inc',[body(code,b'void IN_KeyDown( kbutton_t *b ) {'),body(code,b'void IN_KeyUp( kbutton_t *b ) {'),
    b'\n'.join(x for x in code.splitlines() if x.startswith((b'void IN_UpDown(',b'void IN_UpUp(',b'void IN_DownDown(',b'void IN_DownUp('))),
    b'#include "cl_cod1_stance.h"',body(code,b'void CL_ClearKeys('),
    b'static void registerInput(void){CL_Cod1StanceCommands();',
    b'\n'.join(x for x in code.splitlines() if b'Cmd_AddCommand' in x and any(t in x for t in (b'"+moveup"',b'"-moveup"',b'"+movedown"',b'"-movedown"'))),b'}'])
