"""Synthetic unit checks for normalized trace comparison only."""
from copy import deepcopy
from check import compare
import unittest


def sample(request,status,force,side):
    base=20 if side=='reference' else 50
    key=[base,9,4,3,1]
    old=[base,2,6]
    new=[base+1,3,7]
    def event(op,**kw):
        return dict(owner=key.copy(),op=op,**kw)
    rows=[event('keep',main=old)] if request==4 and not force else [
        event('notify',main=old,event='killanimscript',argc=0,old_after='ready' if status=='wait_kill' else 'dead'),
        event('unref',main=old,before=1,after=0),event('clear',main=old),
        event('enter',source=request),event('store',main=new),event('step',main=new),
        event('publish',main=new,source=request)]
    return dict(pair='unit',side=side,owner=key,old_source=4,old=old,record=0,status=status,
                request=request,force=force,events=rows)


class Diff(unittest.TestCase):
    def test_orders(self):
        for req,force in [(4,0),(4,1),(1,0),(2,0)]:
            for status in ('wait_kill','dead','dead_endon'):
                with self.subTest(req=req,force=force,status=status):
                    compare(sample(req,status,force,'reference'),sample(req,status,force,'candidate'))

    def test_corruption(self):
        ref=sample(2,'wait_kill',0,'reference')
        port=sample(2,'wait_kill',0,'candidate')
        for i in range(7):
            trial=deepcopy(port)
            trial['events'].pop(i)
            with self.assertRaises(AssertionError):
                compare(ref,trial)
        for i in range(6):
            trial=deepcopy(port)
            rows=trial['events']
            rows[i],rows[i+1]=rows[i+1],rows[i]
            with self.assertRaises(AssertionError):
                compare(ref,trial)
        for i,key,v in [(0,'old_after','dead'),(0,'argc',1),(1,'after',1),(2,'owner',[1]*5),
                        (3,'source',1),(4,'main',port['old']),(5,'main',port['old']),(6,'source',1)]:
            trial=deepcopy(port)
            trial['events'][i][key]=v
            with self.assertRaises(AssertionError):
                compare(ref,trial)

    def test_dead_no_wake(self):
        ref=sample(1,'dead',0,'reference')
        port=sample(1,'dead',0,'candidate')
        port['events'][0]['old_after']='ready'
        with self.assertRaises(AssertionError):
            compare(ref,port)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    unittest.main()
