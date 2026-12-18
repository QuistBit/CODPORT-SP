from pathlib import Path
import hashlib,json,sys
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).parent
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
def header(s):
    k='void A42Report(void){\n unsigned j,h=2166136261u;'
    return sub(s,k,'static void A43Flush(void);\n'+k+'\n A43Flush();')
def profile(s):
    k='static int GscProfilePhase53(GscSession'
    assert s.count(k)==2
    s=s.replace(k,'#include <stdio.h>\n'+(here/'ledger43.inc').read_text()+k,1)
    k=' elapsed=end-start;'
    return sub(s,k,k+'\n if(c1fp35.enabled&&lane==GSC53_CURRENT)A43Phase(now,generation,ok,elapsed,&p);')
def trigger(s):
    s=sub(s,' return gsc_session_notify_entity_with_payload(',''' uint64_t a43start=c1fp35.enabled?GscProfileClock53():0;
 int a43ok=gsc_session_notify_entity_with_payload(''')
    s=sub(s,'c->capacity)&&woken>=0&&GscTestTriggerCurrent(c);','''c->capacity);
 if(c1fp35.enabled)A43Notify(c->now,c->generation,a43ok,woken,a43start);
 return a43ok&&woken>=0&&GscTestTriggerCurrent(c);''')
    s=sub(s,' return GscProfilePhase53(',''' if(c1fp35.enabled){
  unsigned *p=A43Find(c->now,c->generation);
  if(!p||!a43.early)a43.bad=1;
  else {A43Inc(p+9,1);if(gscTriggerQueue.wave>1)A43Inc(p+10,1);}
 }
 return GscProfilePhase53(''')
    return sub(s,' return C1TQ_Drain(&gscTriggerQueue,generation,&h);',''' if(c1fp35.enabled)A43Start(now,generation,gscTriggerQueue.count);
 int result=C1TQ_Drain(&gscTriggerQueue,generation,&h);
 if(c1fp35.enabled)A43Stop(now,generation,result);
 return result;''')
def stage(w,original,dest):
    old=original/'src/game/gsc_host'
    inputs=[w/'a42/overlay01/src/game/gsc_host/g_cod1_frame_profile35.h',old/'g_cod1_vm_profile53.h',old/'g_cod1_trigger_queue_host.inc']
    pins=['c08f17321a4186859fce29257bbd419cfb5bcf27b4da25b11c48fb67dee492af',
          '7d44a0aa8d266fd9695e765c1efcde610b0e815a839e48cd35c995f8740140c5',
          '584a60ad9e6471e2a471f15777294dfd888e2f936577c7ad5c25d1fa5a4e1de4']
    assert not dest.exists()
    result={}
    for path,fn,pin in zip(inputs,[header,profile,trigger],pins):
        b=path.read_bytes()
        assert hashlib.sha256(b).hexdigest()==pin
        before=path.read_text()
        after=fn(before)
        for tag in ('gsc_session_r237_frame_phase_slice(', 'gsc_session_r237_frame_phase_profile53(',
                    'C1TQ_Drain(', 'gsc_session_notify_entity_with_payload(', 'GscProfilePhase53(',
                    'trap_Cvar_VariableIntegerValue('):
            assert before.count(tag)==after.count(tag)
        data=after.replace('\n','\r\n' if b'\r\n' in b else '\n').encode()
        target=dest/'src/game/gsc_host'/path.name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.open('xb').write(data)
        result[path.name]=dict(old=pin,new=hashlib.sha256(data).hexdigest(),net_lines=after.count('\n')-before.count('\n'))
    print(json.dumps(result))
if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
