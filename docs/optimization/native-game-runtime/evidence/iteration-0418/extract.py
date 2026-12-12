from pathlib import Path
w=Path('build/native-game-runtime/iteration-0418')
def body(file,start,base=w/'candidate-src'):
    raw=(base/'src/game/gsc_host'/('g_cod1_'+file+'.inc')).read_text(encoding='utf-8')
    n=raw.index(start)
    return raw[n:raw.index('\n}',n)+2]
orig=w.parent/'iteration-0417/candidate-src'
a=body('actor_bootstrap_host','int G_Cod1ActorBootstrapRead(')
assert a==body('actor_bootstrap_host','int G_Cod1ActorBootstrapRead(',orig)
pieces=[body('actor_registry','static int ActorRefEqual('),
        body('ai_array_host','static int Cod1AiRefEqual('),
        a,'#define FreshBootstrapTarget Previous',
        body('actor_scripted_prefix','static int FreshBootstrapTarget(',orig),
        '#undef FreshBootstrapTarget',
        body('actor_bootstrap_host','int G_Cod1ActorBootstrapPlacedMatch('),
        body('actor_scripted_prefix','static int FreshBootstrapTarget(')]
(w/'placed_bodies.inc').write_bytes(('\n'.join(pieces)+'\n').encode())
