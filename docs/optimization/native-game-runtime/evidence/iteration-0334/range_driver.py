from dataclasses import dataclass
from pathlib import Path
import argparse
import math
import re
import tempfile
import time

ROOT = Path("build/native-campaign-runtime").resolve()
POSE = re.compile(rb"\[E0330 ROUTE\] sample seq=(\d+) time=\d+ snap=(\d+) cmd=\d+ xyz=([-0-9. ]+) eye=([-0-9. ]+) pitch=([-0-9.]+) yaw=([-0-9.]+)")
PLAYER = re.compile(rb"\[E0335 PLAYER\] sample seq=(\d+) snap=(\d+) weapon=(\d+) state=(\d+) clip=(-?\d+) reserve=(-?\d+) hint=(\d+) value=(\d+) events=(\d+) viewheight=(-?\d+)")
STANCE = re.compile(rb"\[E0334 STANCE\] sample seq=(\d+) snap=\d+ mode=(\w+) flags=(\w+) ground=(\d+)")

@dataclass
class Sample:
    seq: int
    tick: int
    x: float
    y: float
    z: float
    pitch: float
    yaw: float
    weapon: int
    state: int
    clip: int
    reserve: int
    hint: int
    hint_value: int
    events: int
    viewheight: int
    stance: str
    flags: int
    ground: int

class Driver:
    def __init__(self, trial):
        path = (ROOT / trial).resolve()
        if path.parent != ROOT or not path.name.startswith("e0330-") or not path.is_dir():
            raise ValueError("An existing supervised Training trial is required")
        profile = path / "profile/main"
        self.log = profile / "console.log"
        self.steps = profile / "e0330route"
        self.steps.mkdir(exist_ok=True)
        self.seq = max((int(file.stem[4:]) for file in self.steps.glob("step*.bin")), default=0)

    def send(self, action, milliseconds=0):
        if action in "PCNT":
            assert milliseconds == 0
        else:
            assert action in "ULRDFBASJVXQMlrud" and 20 <= milliseconds <= 3000 and not milliseconds % 10
        self.seq += 1
        with tempfile.NamedTemporaryFile(dir=self.steps, suffix=".tmp", delete=False) as f:
            f.write(f"{action}{milliseconds // 10:03d}\n".encode("ascii"))
        temporary = Path(f.name)
        try:
            temporary.rename(self.steps / f"step{self.seq:04}.bin")
        finally:
            temporary.unlink(missing_ok=True)

    def tail(self):
        with self.log.open("rb") as stream:
            stream.seek(max(0, self.log.stat().st_size - 400_000))
            return stream.read()

    def sample(self):
        self.send("P")
        deadline = time.monotonic() + 140
        tag = f"sample seq={self.seq} ".encode()
        while time.monotonic() < deadline:
            data = self.tail()
            rows = {kind: next((row for row in reversed(data.splitlines()) if row.startswith(prefix) and tag in row), b"")
                    for kind,prefix in (("p",b"[E0330 ROUTE]"),("w",b"[E0335 PLAYER]"),("s",b"[E0334 STANCE]"))}
            p,w,s = POSE.match(rows["p"]),PLAYER.match(rows["w"]),STANCE.match(rows["s"])
            if p and w and s and p[2] == w[2]:
                x,y,z = map(float,p[3].split())
                observed = Sample(self.seq,int(p[2]),x,y,z,float(p[5]),float(p[6]),*map(int,w.groups()[2:]),
                                  s[2].decode(),int(s[3],16),int(s[4]))
                print(observed,flush=True)
                return observed
            if b"[GSC R77] frame failed:" in data[-30000:]:
                raise RuntimeError("GAME reported a frame failure before the expected snapshot")
            time.sleep(.2)
        raise TimeoutError(f"Missing ordinary input snapshot {self.seq}")

    def pulse(self, action, milliseconds=0):
        self.send(action,milliseconds)
        return self.sample()

    def turn(self, yaw, pitch, *, tolerance=1.6, sample=None):
        pose = sample or self.sample()
        for _ in range(18):
            delta_yaw = (yaw - pose.yaw + 180) % 360 - 180
            delta_pitch = pitch - pose.pitch
            if abs(delta_yaw) <= tolerance and abs(delta_pitch) <= tolerance:
                return pose
            if abs(delta_yaw) > tolerance:
                delta, positive, negative = delta_yaw, "L","R"
            else:
                delta, positive, negative = delta_pitch, "D","U"
            action = positive if delta > 0 else negative
            if abs(delta) < 14:
                action = action.lower()
                rate = .014
            else:
                rate = .14
            msec = min(1360,max(20,10*round(abs(delta)/rate/10)))
            pose = self.pulse(action,msec)
        raise RuntimeError(f"Could not aim at yaw={yaw:.2f} pitch={pitch:.2f}")

    def aim(self,x,y,z,tolerance=.28):
        pose = self.sample()
        dx,dy,dz = x-pose.x,y-pose.y,z-(pose.z+pose.viewheight)
        yaw = math.degrees(math.atan2(dy,dx))
        pitch = -math.degrees(math.atan2(dz,math.hypot(dx,dy)))
        return self.turn(yaw,pitch,tolerance=tolerance,sample=pose)

    def walk(self,x,y,tolerance=22):
        pose = self.sample()
        stalled = 0
        for _ in range(28):
            dx,dy = x-pose.x,y-pose.y
            distance = math.hypot(dx,dy)
            if distance <= tolerance:
                return pose
            yaw = math.degrees(math.atan2(dy,dx))
            aligned = self.turn(yaw,0,tolerance=3.0,sample=pose)
            delay = 34 if aligned.stance == "stand" else 14 if aligned.stance=="crouch" else 2
            units_per_ms = {"stand":.188,"crouch":.112,"prone":.029}[aligned.stance]
            pulse = min(2900,max(90,10*round((distance-delay)/units_per_ms/10)))
            moved = self.pulse("F",pulse)
            if math.hypot(moved.x-pose.x,moved.y-pose.y) < 3 and distance > tolerance:
                stalled+=1
                if stalled>=2:
                    raise RuntimeError(f"Movement stopped toward {(x,y)} at {(moved.x,moved.y)}")
            else:
                stalled=0
            pose=moved
        raise RuntimeError(f"Route did not converge to {(x,y)}")

    def verify_objective(self,index,expected,pose):
        keyword=f"[E0330 OBJ] seq={pose.seq} index={index} state={expected} ".encode()
        if keyword not in self.tail():
            raise RuntimeError(f"Objective {index} did not reach state {expected}")

def route(driver, after_pipes=False):
    first=driver.sample()
    driver.verify_objective(3,3,first)
    if after_pipes:
        assert first.y < -3760 and first.stance == "crouch"
    else:
        driver.walk(4623,-3450,10)
        assert driver.pulse("C").stance=="crouch"
        driver.walk(4623,-3787,13)
    driver.walk(4600,-3948,15)
    assert driver.pulse("T").stance=="stand"
    driver.walk(4577,-4091,12)
    driver.turn(-90,0)
    assert driver.pulse("J",710).y < -4120
    driver.walk(4582,-4272,13)
    driver.turn(-90,0)
    assert driver.pulse("J",710).y < -4295
    driver.walk(4587,-4466,13)
    driver.turn(-90,0)
    assert driver.pulse("J",740).y < -4505
    driver.walk(4600,-4683,16)
    assert driver.pulse("N").stance=="prone"
    driver.walk(4600,-5055,12)
    driver.walk(4654,-5419,13)
    assert driver.pulse("T").stance=="stand"
    pose=driver.aim(4654,-5522,88,tolerance=1.2)
    assert pose.y > -5500
    first=driver.pulse("F",1950)
    assert first.flags&4 or first.z>85
    driver.pulse("F",1100)
    driver.walk(4660,-5748,12)
    driver.walk(4738,-5755,15)
    driver.walk(4772,-5885)
    return carbine_table(driver)

def carbine_table(driver):
    driver.verify_objective(4,3,driver.sample())
    driver.walk(4833,-6008,12)
    driver.walk(4833,-6064,12)
    driver.walk(4880,-6064,13)
    driver.walk(4984,-6064,17)
    driver.walk(4984,-6220,16)
    driver.walk(5215,-6220,19)
    driver.walk(5330,-6058,15)
    driver.walk(5299,-6030,13)
    return driver.aim(5263,-6027,-25)

def main():
    parser=argparse.ArgumentParser(description="Ordinary client controls and snapshots from a supervised Training session.")
    parser.add_argument("trial")
    command=parser.add_subparsers(dest="command",required=True)
    route_command=command.add_parser("route")
    route_command.add_argument("--use",action="store_true")
    route_command.add_argument("--after-pipes",action="store_true")
    route_command.add_argument("--after-course",action="store_true")
    command.add_parser("sample")
    pulse=command.add_parser("pulse")
    pulse.add_argument("action")
    pulse.add_argument("milliseconds",type=int,nargs="?",default=0)
    walk=command.add_parser("walk")
    walk.add_argument("x",type=float)
    walk.add_argument("y",type=float)
    walk.add_argument("--tolerance",type=float,default=22)
    aim=command.add_parser("aim")
    for axis in "xyz": aim.add_argument(axis,type=float)
    aim.add_argument("--tolerance",type=float,default=.28)
    direct=command.add_parser("turn")
    direct.add_argument("yaw",type=float)
    direct.add_argument("pitch",type=float)
    direct.add_argument("--tolerance",type=float,default=1.6)
    args=parser.parse_args()
    d=Driver(args.trial)
    if args.command=="sample":
        d.sample()
    elif args.command=="pulse":
        d.pulse(args.action,args.milliseconds)
    elif args.command=="walk":
        d.walk(args.x,args.y,args.tolerance)
    elif args.command=="aim":
        d.aim(args.x,args.y,args.z,args.tolerance)
    elif args.command=="turn":
        d.turn(args.yaw,args.pitch,tolerance=args.tolerance)
    else:
        pose=carbine_table(d) if args.after_course else route(d,args.after_pipes)
        if args.use:
            if pose.hint not in (26,27):
                raise RuntimeError(f"No server weapon pickup hint at the table: {pose.hint}")
            d.pulse("V",160)

if __name__=="__main__":
    main()
