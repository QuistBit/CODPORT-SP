from pathlib import Path
w=Path('build/native-game-runtime/iteration-0429')
p=w/'candidate-src/src/game/g_main.c'
s=p.read_text(encoding="utf-8")
def body(start):
    assert s.count(start)==1,start
    k=s.index(start)
    return s[k:s.index('\n}',k)+2]
blocks=[s[s.index('enum { G_FRAME_CLOSED'):s.index('static int g_scriptSliceEntered;')],
    body('static int G_FrameSliceExpired(void){'),body('void G_RunThink( gentity_t *ent ) {'),
    body('static void G_RunFrameEntity(int i, gentity_t *ent) {'),body('static void G_RunFrameOwner(')]
s=s[s.index('static int G_RunFrameSliceImpl(int levelTime,int budgetMs) {'):]
part=s[s.index('    if (g_frameSliceEntity>=0)'):s.index('    if (g_frameSliceStage == G_FRAME_CLOSED')]
part+=s[s.index('    if (g_frameSliceStage == G_FRAME_ENTITIES) {'):s.index('    if (g_frameSliceBudget) return COD1_FRAME_TAIL;')]
blocks.append('static int traverse(int levelTime){\n    c1fp35Token profilePart;gentity_t*ent;int i;\n'+part+'    return 99;\n}')
data=('\n'.join(blocks)+'\n').encode()
if __name__=='verify':assert (w/'frame.inc').read_bytes()==data
else:(w/'frame.inc').write_bytes(data)
