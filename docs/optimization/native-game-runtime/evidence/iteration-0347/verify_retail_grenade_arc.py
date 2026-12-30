"""Compare the paired port's GAME arc planner with original GAME x86."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
    UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

ENTRY = (0x2005CD80, 0x2005CCA0, 0x2005CCA0)
OPPOSITE_TEAM = 0x20011960
GRENADE_MASK, WORLD_SLOT, NO_SLOT = 0x0280E091, 2046, 2047
UNWRITTEN, ZERO = (-11,-22,-33), (0,0,0)


def load(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor_reference", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def f32(value):
    return struct.unpack("<f",struct.pack("<f",value))[0]


def compare(game, probe, evidence):
    reference = load(evidence / "iteration-0339/verify_retail_actor_grenade_reference.py")
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == reference.GAME_SHA256
    velocity, start, target = (reference.OTHER + offset for offset in (0x500,0x510,0x520))

    class Retail(reference.Fixture):
        def __init__(self):
            super().__init__(raw)
            self.records = []
            self.world_team_reads = 0

        def observe(self, cpu, ip, size, context):
            if ip == OPPOSITE_TEAM:
                self.world_team_reads += 1
                return
            if ip != reference.TRAP:
                return super().observe(cpu,ip,size,context)
            stack = cpu.reg_read(UC_X86_REG_ESP)
            command, output, a, lo, hi, b, skip = [self.get(stack + i) for i in range(4,29,4)]
            assert skip == reference.SLOT
            values = [self.vector(address) for address in (a,b,lo,hi)]
            if command == 0x34:
                assert self.get(stack+32) == NO_SLOT and self.get(stack+36) == GRENADE_MASK
                result = 23 if len(self.records) + 1 == self.block_at else 0
                self.put(output,result)
                self.records.append(("sight",result,*values))
            else:
                assert command == 0x32 and self.get(stack+32) == GRENADE_MASK
                self.cpu.mem_write(output,bytes(48))
                self.cpu.mem_write(output,struct.pack("<f",self.fraction))
                self.cpu.mem_write(output+0x28,struct.pack("<H",self.slot))
                self.records.append(("box",self.slot,*values))
            self.stop_after_call()

        def run(self, mode, a, b, gravity, block_at, fraction, slot, world_team, expiry):
            assert not expiry
            self.records = []
            self.world_team_reads = 0
            self.block_at, self.fraction, self.slot = block_at, fraction, slot
            self.put(0x202DB224,reference.ENTITIES)
            self.put(reference.ENTITIES+0x163B7C,reference.SENTIENT+0x2800 if world_team>=0 else 0)
            if world_team >= 0:
                self.put(reference.SENTIENT+0x2804,world_team)
            self.cpu.mem_write(0x2012F968,struct.pack("<f",gravity))
            for address,v in ((velocity,UNWRITTEN),(start,a),(target,b)):
                self.vector(address,v)
            stack = reference.STACK+0xF000
            self.put(stack,reference.STOP)
            self.put(stack+4,int(mode==2))
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_EAX,velocity)
            self.cpu.reg_write(UC_X86_REG_EBX,reference.ACTORS)
            self.cpu.reg_write(UC_X86_REG_ECX,target)
            self.cpu.reg_write(UC_X86_REG_EDX,start)
            self.cpu.emu_start(ENTRY[mode],reference.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==reference.STOP
            result = self.cpu.reg_read(UC_X86_REG_EAX)
            assert result in (0,1)
            output = self.vector(velocity)
            return result, None if output==UNWRITTEN else output, self.records

    def case(name, mode, a=ZERO, b=(288,0,0), gravity=800, block=0, fraction=1, slot=NO_SLOT,
             team=-1, expiry=0):
        return name, (mode,a,b,gravity,block,fraction,slot,team,expiry)

    cases = (
        case("energy",0),
        case("min_time",1),
        case("max_time",2),
        case("translated_target",0,(-4,-8,6),(287,-2,1.5)),
        case("raised_target",1,(41.5,-100.25,28.125),(195,83,115.75),620),
        case("drop_no_rise",1,(0,0,321),(149,63,0)),
        case("drop_high_arc",2,(0,0,321),(149,63,0)),
        case("zero_rise_vertical",0,(0,0,125),(0,0,0)),
        case("speed_bound_energy",0,ZERO,(450,0,0)),
        case("speed_bound_time",1,ZERO,(450,0,0)),
        case("unreachable_energy",0,ZERO,(451,0,0)),
        case("unreachable_time",2,ZERO,(451,0,0)),
        case("first_sight_block",0,block=1),
        case("second_sight_block",1,block=2),
        case("third_sight_block",2,block=3),
        case("terminal_entity",0,fraction=0.25,slot=41),
        case("terminal_world_no_sentient",0,fraction=0.25,slot=WORLD_SLOT),
        case("terminal_world_friendly",0,fraction=0.25,slot=WORLD_SLOT,team=2),
        case("terminal_world_hostile",0,fraction=0.25,slot=WORLD_SLOT,team=1),
        case("retired_at_first_sight",0,expiry=1),
        case("retired_at_terminal",0,expiry=4),
    )

    lines = [" ".join(str(x) for x in (mode,*a,*b,*rest))
             for _,(mode,a,b,*rest) in cases]
    output = subprocess.run([str(probe.resolve())],input="\n".join(lines)+"\n",
                            capture_output=True,text=True,check=True)
    parsed = []
    calls = []
    for line in output.stdout.splitlines():
        kind, state, *values = line.split()
        if kind == "result":
            velocity_probe = tuple(f32(float(v)) for v in values[:3])
            team_reads, written = map(int,values[3:])
            parsed.append((int(state),velocity_probe,calls,team_reads,written))
            calls = []
        else:
            assert kind in ("sight","box")
            floats = [f32(float(v)) for v in values]
            calls.append((kind,int(state),*(tuple(floats[i:i+3]) for i in range(0,12,3))))
    assert len(parsed)==len(lines) and not calls
    retail = Retail()
    records = {}
    diagnostics = {}
    for (name,args),(status,vel,visits,reads,written) in zip(cases,parsed):
        if args[-1]:
            assert status==-1 and written==-1 and vel==UNWRITTEN and len(visits)==args[-1]
            diagnostics[name] = {"unavailable":True,"terminal_or_sight_requests":len(visits),"output_preserved":True}
            continue
        result, ref_velocity, ref_visits = retail.run(*args)
        assert status==result, (name,status,result,visits,ref_visits)
        assert bool(written)==(ref_velocity is not None), (name,vel,ref_velocity)
        assert not written or vel==ref_velocity, (name,vel,ref_velocity)
        assert visits==ref_visits, (name,visits,ref_visits)
        assert reads==(args[-3]==WORLD_SLOT and args[-4]!=1), (name,reads)
        records[name] = {"accepted":bool(status),"velocity":ref_velocity,"operations":visits,
                         "terminal_world_sentient_reads":reads}
    for name in ("energy","min_time","max_time","terminal_world_hostile","drop_no_rise"):
        assert records[name]["accepted"], name
    assert len(records["drop_no_rise"]["operations"]) == 2
    return {"original_game_sha256":reference.GAME_SHA256, "retail_comparison":records,
            "port_owner_checks":diagnostics, "paired_transport_cases":8, "module_abi_controls":3}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_game",type=Path)
    parser.add_argument("probe",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    print(json.dumps(compare(args.original_game,args.probe,args.evidence_root),indent=2))
