"""Original Actor suppression-plane owner, expiry and structural link proof."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import UC_X86_REG_FPCW


def main(game, fixture):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail", fixture)
    retail = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(retail)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == retail.GAME_SHA256
    add_plane, expiry, link = 0x2006B250, 0x2006B3E0, 0x20044B90
    clear_progress = 0x2005F2E0
    think, reduce, sentient_think = 0x2004E500, 0x2004E170, 0x20073A80
    state_table=0x20089d90
    state_finish_queue, state_pop_queue, traverse_request = 0x2004dea0,0x2004dc40,0x20052160
    script_select = 0x200570d0
    tail = {0x200516f0:"pose_update", 0x20066830:"post_link_pose", 0x2005ed40:"look_update",
            0x2004e2d0:"finish", 0x2004d4d0:"finish_mode_2"}
    alloc = retail.SHIM + 0x40
    source, source_entity = retail.SENTIENT + 0x3000, retail.OTHER + 0x200
    a, b = retail.OTHER + 0x20, retail.OTHER + 0x40
    tag, attachment = retail.OTHER + 0x100, retail.OTHER + 0x600
    plane_base = retail.ACTORS + 0x10fc
    clock = 0x202db258
    path = retail.ACTORS + 0x374

    class Actor(retail.Fixture):
        def __init__(self):
            super().__init__(raw)
            self.put(clock, 5500)
            self.put(retail.ACTORS + 0x115c, 5000)
            self.put(retail.SENTIENT + 0x54, retail.OTHER + 0x800)
            self.cpu.mem_write(retail.SENTIENT + 0x58, b"\1\1")
            self.put(source, source_entity)
            self.put(self.entity+0x10c, retail.SENTIENT)
            self.reducer_returns=[]
            self.real_traverse=False
            self.state_callbacks={}
            self.traverse_route=[]
            self.put(source + 4, 1)
            self.put(source_entity + 6, 43)
            self.put(0x200e9ac8, alloc)
            self.cpu.mem_write(0x202e05ee, struct.pack("<H", 0x111))
            self.cpu.mem_write(0x202e0634, struct.pack("<H", 0x222))
            self.vector(a, (10, 0, 0))
            self.vector(b, (10, 10, 0))

        def set_row(self, i, tick, owner=0, friendly=0):
            self.put(plane_base + 24*i, tick)
            self.put(plane_base + 24*i + 4, owner)
            self.put(plane_base + 24*i + 20, friendly)

        def rows(self):
            return [struct.unpack("<II3fI", self.cpu.mem_read(plane_base + 24*i, 24)) for i in range(4)]

        def cache(self):
            return [self.get(retail.SENTIENT + 0x54), *self.cpu.mem_read(retail.SENTIENT + 0x58, 2)]

        def string(self, address):
            return bytes(self.cpu.mem_read(address, 80)).split(b"\0", 1)[0].decode("ascii")

        def observe(self, cpu, ip, size, context):
            sp = cpu.reg_read(retail.UC_X86_REG_ESP)
            if ip == reduce:
                assert cpu.reg_read(retail.UC_X86_REG_ESI)==retail.ACTORS
                self.calls.append("state_reducer")
                if not self.real_traverse:
                    assert self.reducer_returns
                    self.stop_after_call(result=self.reducer_returns.pop(0))
            elif self.real_traverse and ip in self.state_callbacks:
                action=self.state_callbacks[ip]
                assert cpu.reg_read(retail.UC_X86_REG_ECX)==retail.ACTORS
                self.calls.append(action)
                if action!="traverse_think":
                    self.stop_after_call(result=0)
            elif self.real_traverse and ip==script_select:
                assert cpu.reg_read(retail.UC_X86_REG_EDI)==retail.ACTORS and self.get(sp+4)==1
                self.calls.append("traverse_select_gsc")
                self.stop_after_call(pop_bytes=4)
            elif self.real_traverse and ip==traverse_request:
                assert cpu.reg_read(retail.UC_X86_REG_EAX)==1
                assert [self.get(sp+i) for i in (4,8,12,16)]==[retail.ACTORS,retail.ACTORS+0x700,0,0]
                self.calls.append("traverse_repath_after_completion")
                self.traverse_route.append(list(struct.unpack("<hh",self.cpu.mem_read(path+0x380,4))))
                self.stop_after_call(pop_bytes=16)
            elif self.real_traverse and ip==state_finish_queue:
                assert self.get(retail.ACTORS+0xa0)==1 and self.get(retail.ACTORS+0x38)==3
                self.calls.append("queue_traverse_pop")
            elif self.real_traverse and ip==state_pop_queue:
                assert self.get(retail.ACTORS+0xa0)==1 and self.get(retail.ACTORS+0x38)==3
                self.calls.append("apply_traverse_pop")
            elif ip == sentient_think:
                assert cpu.reg_read(retail.UC_X86_REG_ESI)==retail.SENTIENT
                self.calls.append("sentient_think")
                self.stop_after_call()
            elif ip == expiry:
                self.calls.append("expire_actor_planes")
            elif ip in tail:
                self.calls.append(tail[ip])
                self.stop_after_call()
            elif ip == retail.TRAP and self.get(sp+4)==0x42:
                assert self.get(sp+8)==self.entity
                self.calls.append("link_after_pose_change")
                self.stop_after_call()
            elif ip == clear_progress:
                assert cpu.reg_read(retail.UC_X86_REG_EDI) == path
                self.calls.append("clear_path_progress")
                self.stop_after_call()
            elif ip == retail.ARG_ENTITY:
                assert [self.get(sp + i) for i in (4,8)] == [43,0]
                self.calls.append("push_source")
                self.stop_after_call()
            elif ip == retail.NOTIFY:
                target,kind,name,argc=[self.get(sp+i) for i in (4,8,12,16)]
                assert target == retail.SLOT and kind == 0
                assert (name,argc) in ((0x111,0),(0x222,1))
                self.calls.append("friend_notify" if name == 0x111 else "opponent_notify")
                self.stop_after_call()
            elif ip == alloc:
                assert [self.get(sp+i) for i in (4,8)] == [0x70,0x10]
                self.calls.append("allocate_tag_link")
                self.stop_after_call(result=attachment)
            else:
                return super().observe(cpu,ip,size,context)

        def run(self,entry,args=(),registers=(),pop=0):
            sp=retail.STACK+0xf000
            for i,arg in enumerate((retail.STOP,*args)):
                self.put(sp+4*i,arg)
            self.cpu.reg_write(retail.UC_X86_REG_ESP,sp)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            for reg,value in registers:
                self.cpu.reg_write(reg,value)
            self.cpu.emu_start(entry,retail.STOP,count=6000)
            assert self.cpu.reg_read(retail.UC_X86_REG_EIP)==retail.STOP
            assert self.cpu.reg_read(retail.UC_X86_REG_ESP)==sp+4+pop
            return self.cpu.reg_read(retail.UC_X86_REG_EAX)

        def publish(self):
            self.run(add_plane,(source,b),((retail.UC_X86_REG_EAX,a),
                     (retail.UC_X86_REG_ESI,retail.ACTORS)),pop=8)

    cases={}
    for name,team,client,prior,origin,expected_slot,expected_normal,marker,calls in (
        ("opposition_selects_oldest_first",1,False,[(1,0,0),(2,0,0),(1,0,0),(4,0,0)],(5,6,7),0,
         (10,0,100),0,["push_source","opponent_notify"]),
        ("matched_sentient_precedes_older_slot",1,False,[(1,0,0),(2,0,0),(3,source,0),(4,0,0)],(20,6,7),2,
         (-10,0,-100),0,["push_source","opponent_notify"]),
        ("opponent_replaces_timestamp_but_preserves_marker",1,False,[(3,0,0),(2,0,1),(3,0,0),(4,0,0)],(5,6,7),1,
         (10,0,100),1,["push_source","opponent_notify"]),
        ("nonclient_same_team_refuses",2,False,[(1,0,0)]*4,(5,6,7),None,None,0,[]),
        ("same_team_client_clears_path_then_notifies",2,True,[(1,0,0)]*4,(5,6,7),0,(10,0,100),1,
         ["clear_path_progress","friend_notify"]),
    ):
        f=Actor()
        f.put(source+4,team)
        f.put(source_entity+0x104,retail.OTHER+0x980 if client else 0)
        f.vector(f.entity+0xe0,origin)
        f.put(path+0x380,0x00030002)
        f.put(retail.ACTORS+0x774,329)
        for i,row in enumerate(prior):
            f.set_row(i,*row)
        before=f.rows()
        f.publish()
        assert f.calls==calls,(name,f.calls)
        assert f.cache()[1:]==([1,1] if expected_slot is None else [0,1])
        lengths=list(struct.unpack("<hh",f.cpu.mem_read(path+0x380,4)))
        if expected_slot is None:
            assert f.rows()==before
        else:
            assert f.rows()[expected_slot]==(5500,source,*expected_normal,marker),(name,f.rows())
            assert all(f.rows()[i]==old for i,old in enumerate(before) if i!=expected_slot)
        assert lengths==([0,0] if client else [2,3])
        assert f.get(retail.ACTORS+0x774)==(0 if client else 329)
        actual_plane=f.rows()[expected_slot][2:5] if expected_slot is not None else None
        raw_plane=(list(struct.unpack("<3I",f.cpu.mem_read(plane_base+24*expected_slot+8,12)))
                   if expected_slot is not None else None)
        cases[name]={"calls":calls,"slot":expected_slot,"plane":actual_plane,"plane_bits":raw_plane,"marker":marker,
                     "cache_flags":f.cache()[1:],"path_lengths":lengths}

    for name,tick,marker,cleared in (
        ("friendly_before_300",5201,1,False),("friendly_at_300",5200,1,True),
        ("opposing_before_default_5000",501,0,False),("opposing_at_default_5000",500,0,True),
        ("old_empty_slot_also_invalidates",0,0,True),
    ):
        f=Actor()
        for i in range(4):
            f.set_row(i,5500,source,0)
        f.set_row(2,tick,source if tick else 0,marker)
        before=f.rows()
        f.run(expiry,registers=((retail.UC_X86_REG_EDX,retail.ACTORS),))
        assert f.rows()[2]==((0,*before[2][1:]) if cleared else before[2])
        assert all(f.rows()[i]==before[i] for i in (0,1,3))
        assert f.cache()==[retail.OTHER+0x800,int(not cleared),1]
        cases[name]={"cleared":cleared,"remaining_slot_fields":list(f.rows()[2][1:]),
                     "cache_flags":f.cache()[1:]}

    for name,parent,expected in (("empty_tag_structural_link", source_entity, 1),
                                 ("self_parent_refused", None, 0)):
        f=Actor()
        parent=parent or f.entity
        result=f.run(link,(parent,),((retail.UC_X86_REG_EAX,tag),(retail.UC_X86_REG_ECX,f.entity)))
        assert result==expected,(name,result)
        assert f.calls==(["allocate_tag_link"] if expected else [])
        assert f.get(f.entity+0x294)==(attachment if expected else 0)
        if expected:
            assert f.get(attachment)==parent and f.get(parent+0x298)==f.entity
        cases[name]={"return":result,"allocated_attachment":bool(expected),"calls":f.calls}

    for name,enabled,returns,origin_changed,angles_changed,expiry_changed in (
        ("disabled_think_sets_next_deadline_only",False,[],False,False,False),
        ("unchanged_think_retains_cache",True,[0],False,False,False),
        ("one_think_resumes_reducer_twice",True,[1,1,0],False,False,False),
        ("origin_delta_invalidates_cache",True,[0],True,False,False),
        ("angle_only_delta_invalidates_same_cache",True,[0],False,True,False),
        ("expiry_can_invalidate_unchanged_pose",True,[0],False,False,True),
        ("mode_two_selects_alternate_tail",True,[2],False,False,False),
    ):
        f=Actor()
        f.put(0x2029492c,int(enabled))
        f.reducer_returns=list(returns)
        f.vector(f.entity+0x20,(4,6,7) if origin_changed else (5,6,7))
        f.vector(f.entity+0xec,(0,90,0) if angles_changed else (0,0,0))
        for i in range(4):
            f.set_row(i,5500,source,0)
        if expiry_changed:
            f.set_row(2,0)
        f.run(think,(f.entity,))
        assert not f.reducer_returns
        calls=[]
        if enabled:
            calls=["expire_actor_planes","sentient_think"]+["state_reducer"]*len(returns)
            if origin_changed or angles_changed:
                calls.extend(["link_after_pose_change","post_link_pose"])
            calls+=["look_update","finish_mode_2" if returns[-1]==2 else "finish"]
        assert f.calls==calls,(name,f.calls,calls)
        assert f.cache()[1:]==[int(not (origin_changed or angles_changed or expiry_changed)),1]
        assert f.get(f.entity+0x1a4)==5550
        cases[name]={"calls":calls,"cache_flags":f.cache()[1:],"deadline":5550}

    f=Actor()
    f.real_traverse=True
    f.state_callbacks={f.get(state_table+11*0x24+0x10):"traverse_think",
                       f.get(state_table+11*0x24+4):"traverse_exit",
                       f.get(state_table+4*0x24+12):"base_resume",
                       f.get(state_table+4*0x24+0x10):"base_think"}
    assert len(f.state_callbacks)==4 and "traverse_think"==f.state_callbacks[0x20065120]
    f.put(0x2029492c,1)
    f.vector(f.entity+0x20,(5,6,7))
    f.put(retail.ACTORS+8,4)
    f.put(retail.ACTORS+12,11)
    f.put(retail.ACTORS+0x20,1)
    f.put(retail.ACTORS+0xA4,4)
    f.put(retail.ACTORS+0xA8,11)
    f.put(retail.ACTORS+0xBC,1)
    f.put(path+0x380,0x00030002)
    for i in range(4):
        f.set_row(i,5500,source,0)
    f.run(think,(f.entity,))
    calls=["expire_actor_planes","sentient_think","state_reducer","traverse_think",
           "traverse_select_gsc","clear_path_progress","traverse_repath_after_completion",
           "queue_traverse_pop","state_reducer","apply_traverse_pop","traverse_exit","base_resume",
           "base_think","look_update","finish"]
    assert f.calls==calls,(f.calls,calls)
    assert f.traverse_route==[[0,0]] and f.get(retail.ACTORS+0x20)==0 and f.get(retail.ACTORS+0xa0)==0
    assert f.get(f.entity+0x1a4)==5550
    cases["actual_traverse_pop_and_immediate_base_resume"]={"calls":calls,"deadline":5550,"state_top":0,
         "state_queue_count":0,"path_lengths_at_replan":f.traverse_route[0]}

    names=[f.string(i) for i in (0x200941d8,0x200940b0)]
    return {"original_game_sha256":retail.GAME_SHA256,
            "script_strings":names,
            "scope":"Actual 6B210/6B250/6B3E0, empty-tag 44B90 and Think 4E500. SCRIPT notify, path progress, attachment allocation, Sentient routine and downstream publication were controlled. In the actual traversal pop case the real 4E170/65120/4DEA0/4DC40 plus state row selection ran, with path replan and individual exit/resume/base leaf handlers controlled.",
            "cases":cases}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("fixture",type=Path)
    print(json.dumps(main(**vars(parser.parse_args())),indent=2))
