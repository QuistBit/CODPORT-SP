from pathlib import Path
w=Path('build/native-game-runtime/iteration-0435')
g=w/'candidate-src/src/game'
h=g/'gsc_host'
def body(p,start):
    s=p.read_text(encoding="utf-8")
    assert s.count(start)==1,start
    k=s.index(start)
    return s[k:s.index('\n}',k)+2]
e=h/'g_cod1_entity_host.c'
blocks=[body(e,x) for x in ('static void EntityError( char *error,','uint64_t G_Cod1EntityMapEpoch( void )','int G_Cod1EntitySameAllocation( const GscEntityRef *ref )','int G_Cod1EntityCapture( const gentity_t *ent, GscEntityRef *out )')]
blocks.extend(body(g/'g_utils.c',x) for x in ('void G_SetOrigin( gentity_t *ent,','void G_SetAngle( gentity_t *ent,'))
blocks.append(body(h/'g_cod1_actor_registry.inc','static inline int ActorOverlap('))
data=('\n'.join(blocks)+'\n').encode()
if __name__=='verify':assert (w/'support.inc').read_bytes()==data
else:(w/'support.inc').write_bytes(data)


b=Path("docs/optimization/native-game-runtime/evidence/iteration-0428/probe.c").read_text(encoding="utf-8-sig").encode()
if __name__=='verify':assert (w/'baseline.inc').read_bytes()==b
else:(w/'baseline.inc').write_bytes(b)
