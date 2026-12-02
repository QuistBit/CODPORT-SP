"""Constant held Win32 keys scheduled on the host QPC, with both posting boundaries."""
import ctypes, json, math, time
KEYS={'left':('j',0x24),'right':('l',0x26),'forward':('w',0x11)}
def align(emit, speed, yaw, target=-50):
    steps=[]
    for index in range(14):
        val=yaw(); diff=(target-val+180)%360-180
        if abs(diff)<1.0: break
        rate=100 if abs(diff)>12 else 20
        speed(rate)
        key='left' if diff>0 else 'right'
        emit(key,True);time.sleep(min(.75,abs(diff)/rate));emit(key,False);time.sleep(.14)
        steps.append([val,rate,key])
    return {'target':target,'actual':yaw(),'attempts':steps}
def capture(out, emit):
    lib=ctypes.windll.winmm
    edges=[];wins=[]; start=time.perf_counter_ns()+350_000_000
    def wait(ms):
        t=start+ms*1000000
        while True:
            remaining=t-time.perf_counter_ns()
            if remaining<=0:break
            if remaining>1_300_000:time.sleep((remaining-650_000)/1e9)
    def edge(ms,key,down):
        wait(ms);before=time.perf_counter_ns();emit(key,down);after=time.perf_counter_ns()
        edges.append(dict(key=key,down=down,target_ns=start+ms*1000000,before_ns=before,after_ns=after));return after
    def interval(k,a,b):wins.append(dict(scene=k,kind=k,start_ns=a,end_ns=b))
    lib.timeBeginPeriod(1)
    try:
        wait(0);a=time.perf_counter_ns();b=edge(2800,'left',True);interval('still',a,edges[-1]['before_ns'])
        c=edge(6800,'left',False);interval('turn',b,edges[-1]['before_ns'])
        d=edge(7100,'forward',True);e=edge(8200,'left',True);interval('walk',d,edges[-1]['before_ns'])
        f=edge(9950,'left',False);interval('walk_turn',e,edges[-1]['before_ns']);edge(9950,'forward',False);wait(10250)
    finally:lib.timeEndPeriod(1)
    (out/'windows.json').write_text(json.dumps(wins,indent=2))
    (out/'key-edges.json').write_text(json.dumps(edges,indent=2))
