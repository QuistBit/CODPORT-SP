"""Cross the high player-mask bit in 53A46 and keep the independent 0x20 control."""
from inputs import *
def extension():
    origin=(0.,0.,0.)
    for a,b,lo,hi in itertools.product(range(4),range(4),(0,0x20),(0,0x02000000)):
        yield dict(label='player_mask',origin=origin,team=a,category=4,mode=0,timeout=0,interval=96.,move=(0.,0.),
            mask=0x00820011|lo|hi,look=32768.,tail=2047,deadline=0,own=0,
            rows=[other(1,0,b,0,(25.,0.,0.),(400.,0.,0.)),other(2,535,b,1,(20.,0.,0.))])
if __name__=='__main__':
    from reference_filter import n,invoke
    assert n.u(n.image,0x53a4c)==0x02000000
    rows=[invoke(t) for t in extension()]
    save(w/'MASK.json',rows)
    print(len(rows),sum(bool(r['actor_near']) for r in rows),sum(bool(r['other_near']) for r in rows))
