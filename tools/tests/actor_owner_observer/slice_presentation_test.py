"""An asynchronous swap may complete inside the next GAME partial of an open 50-ms target."""
from slice_presentation import classify


def check():
    def span(a,b,tag,thread=7):
        return (a,b,tag,tag,thread)
    nticks=640
    spans={k:[] for k in ('main','client_slice','game_open','game_partial','game_finish')}
    swaps=[]
    for i in range(nticks):
        t=i*50;logical=t+50
        for j in range(3):
            host=t+1+16*j
            spans['main'].append(span(host,host+15,3*i+j))
            spans['client_slice'].append(span(host+1,host+9,logical))
            spans['game_partial'].append(span(host+2,host+8,logical))
            swaps.append(host+6)
        spans['game_open'].append(span(t+1,t+2,logical));spans['game_finish'].append(span(t+47,t+48,logical))
    result=classify(spans,swaps,50,50*nticks)
    dist=result['distributions']
    assert result['targets_spanning_at_least_two_swap_returns']==nticks
    assert dist['swap_returns_strictly_between_calls']=={0:2*nticks}
    assert dist['swap_returns_during_next_call']=={1:2*nticks}
    assert dist['swap_returns_start_to_start']=={1:2*nticks}
    assert dist['distinct_physical_host_frames_with_partial']=={3:nticks}
    assert dist['intervening_host_starts']=={1:2*nticks}
    assert dist['completed_swaps_after_open_before_full_tail']=={3:nticks}
    assert dist['draw_opportunities_after_open_before_full_tail']=={2:nticks}
    print('640 targets, 1,920 asynchronous swap returns, 1,280 empty gaps between adjacent partial calls verified')


if __name__=='__main__':
    check()
