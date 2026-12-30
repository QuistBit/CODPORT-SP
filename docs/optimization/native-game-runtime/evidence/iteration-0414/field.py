from pathlib import Path
w=Path('build/native-game-runtime/iteration-0414')
b=w.parent/'iteration-0413'
for path in ['normal.h','field.c','player_landing_roll','parachute_idleA']:
    (w/path).write_bytes((b/path).read_bytes())
s=(b/'engine.c').read_text()
def sub(a,c):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,c)
sub('else assert(s->owner&&s->server.model&&s->script==ent);',
    '''else assert(!s->owner&&s->server.model&&s->script==ent&&
        s->server.model==cod1DObjInstances[slot]&&!s->server.tree&&s->scriptIndex==ent->s.modelindex);''')
sub('assert(drops==2&&unlinks==2);','assert(drops==2&&unlinks==2&&links==4);')
(w/'field_engine.c').write_bytes(s.encode())
s=(b/'field.cmd').read_text()
sub('0413','0414')
sub(r'%B%\field.json','%B%\\')
sub(r'field.c /link %K%\engine.obj','field.c field_engine.c /link')
(w/'field.cmd').write_bytes(s.encode())
