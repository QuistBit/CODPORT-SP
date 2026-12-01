"""Exercise ownership, native attribution, and corrupt input refusal without a game install."""
import io
from analyze import summarize

header="window,tick,root_calls,root_qpc,hz,qpc_boundaries,calibration_ticks_per_4096,errors,in_actor_stage,scope,native_id,script,descriptor,body,calls,self_qpc,inclusive_qpc\n"
root="42,150,2,100,10000,8,20,0,"
rows=["0,game_other,0,-,-1,-,0,40,0","1,game_other,0,-,-1,-,1,10,60",
      "1,native_body,1,gettagorigin,123,tag,1,20,50","1,dobj_tags,1,gettagorigin,123,tag,1,30,30"]
def run(r):
    return summarize(io.StringIO(header+''.join(root+s+'\n' for s in r)),{'whole':[150,150]})['intervals']['whole']
def main():
    d=run(rows);assert d['game_active_ms']['mean']==10 and d['actor_stage_ms']['mean']==6
    assert d['native'][0]['body_self_ms_per_tick']==2 and d['native'][0]['attributed_ms_per_tick']==5
    split=rows[:2]+[rows[2].replace('1,20,50','1,10,40'),
                    rows[3],'1,native_body,2,GetTagOrigin,123,tag,1,10,10']
    grouped=run(split)
    assert len(grouped['native'])==2
    for field in ('native_by_implementation','native_by_normalized_command'):
        assert len(grouped[field])==1
        node=grouped[field][0]
        assert node['attributed_ms_per_tick']==5 and node['body_self_ms_per_tick']==2 and node['calls']==2
    guarded=rows[:2]+[rows[2].replace('20,50','12,50'),rows[3].replace('30,30','20,20'),
                       '1,controller_guard_main,1,gettagorigin,123,tag,1,8,18',
                       '1,controller_runtime_storage,1,gettagorigin,123,tag,1,10,10']
    g=run(guarded)['controller_storage_guard']['main']
    assert g['calls']==1 and g['self_ms']['mean']==.8
    assert g['inclusive_ms']['mean']==1.8 and g['marked_children_ms']['mean']==1
    for corrupt in (rows+rows[:1],rows[:-1],rows[:1]+[rows[1].replace('10,60','10,58')]+rows[2:]):
        try:run(corrupt)
        except (AssertionError,ValueError):pass
        else:raise AssertionError('corrupt partition was accepted')
    print('one clock, two logical entries, native/MAIN owner, three corruption cases passed')
if __name__=='__main__':main()
