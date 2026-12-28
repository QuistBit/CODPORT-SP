"""Synthetic observer boundary tests. No game, mission data or screenshot claims."""
import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
import drop_capture as cap
import compare_drop_views as pair

def example(case="combat"):
    n,name,cls,world,mag,lo,_=cap.CASES[case]
    rows = [
        "[ActorBench] pregame start=1 pause=0 catcher=0",
        "[ActorBench] begin time=1050 seed=2003",
        f"[ActorBench] sample ms=0 live={n} died=0",
        "[464 owned MAIN] tick=1400 owner=203 source=animscripts/death task=245 status=3",
        "[ABDrop] stage=game tick=2450 owner=203 ogen=2 live=0 enabled=1 ent=212 gen=8 wp=15 item=31 "
        f"model=85 marked=1 linked=1 start=2450 name={name} hand=right class={cls} world={world} "
        f"clip=2 reserve={lo-2} xyz=1,2,40",
    ]
    for i,(label,tick) in enumerate((("throw",2450),("ground",4150),("late",5650))):
        move=0 if i else 6
        still=int(i>0)
        base="3,4,1.75" if i else "1,2,40"
        fields=(f"tick={tick} ent=212 item=31 model=85 marked=1 start={tick} move={move} still={still}")
        client=(f"[ABDrop] stage=client {fields} route=weapon-drop handle=58 submitted=1 world={world} "
                f"base={base} xyz={base} fade=0,0")
        rows.extend((
            f"[ABDrop] stage=server {fields} seq={i+1} visible=1 xyz={base}",
            client+f" frame={tick}",
            f"[ABDrop] stage=request label=abdrop_212_{label} frame={tick} ent=212",
        ))
        if i==1:
            rows.append(f"212:ET_ITEM             {cls}")
        rows.extend((
            client+f" frame={tick+10}",
            f"[render_test] stage=renderer ent=212 tick={tick+10} handle=58 material=90 route=surface "
            f"shader=skin/test serial=781 default=0 xyz={base}",
            f"[render_test] stage=capture w=960 h=540 path=screenshots/abdrop_212_{label}.jpg",
        ))
    rows.extend((
        f"[ActorBench] sample ms=8000 live={n-1} died=1",
        "[ActorBench] leader steps=160 inputs=0 moved=0 turns=0 state=abcd",
        f"[ActorBench] witnesses hit={int(case=='damage')}",
        f"[ActorBench] actions fireevents={6 if case=='combat' else 0}",
        "[ActorBench] end time=9050",
    ))
    return "\n".join(rows)+"\n"

class Drops(unittest.TestCase):
    def report(self, text, case="combat"):
        with patch.object(cap, "jpeg", return_value="not-an-image"):
            return cap.summarize(text,case,Path("not-read"),(960,540))

    def test_scoped(self):
        for case in cap.CASES:
            result=self.report(example(case),case)
            self.assertTrue(result["complete"],result["issues"])
            self.assertEqual(len(result["shots"]),3)
            self.assertEqual(result["visual"],"NOT_TESTED")
            self.assertEqual(result["pickup"],"NOT_TESTED")
            self.assertEqual(result["snapshots"],3)

    def test_refusals(self):
        sample=example()
        bad=[
            ("[ActorBench] begin time=1050","[ActorBench] begin time=1051"),
            ("fireevents=6","fireevents=0"), ("inputs=0","inputs=1"),
            ("stage=game","stage=none"), ("owner=203","owner=202"),
            ("live=0 enabled=1","live=1 enabled=0"), ("gen=8","gen=0"),
            ("clip=2 reserve=13","clip=4 reserve=21"),
            ("world=xmodel/weapon_kar98","world=models/example.md3"),
            ("212:ET_ITEM             weapon_kar98k","212:ET_ITEM             other"),
            ("stage=server tick=2450","stage=server tick=2500"),
            ("seq=1 visible=1","seq=1 visible=0"),
            ("stage=client tick=2450 ent=212 item=31 model=85","stage=client tick=2450 ent=212 item=31 model=84"),
            ("stage=client tick=2450","stage=client tick=2500"),
            ("base=1,2,40","base=1,2,42"), ("route=weapon-drop","route=weapon-slot-missing"),
            ("submitted=1","submitted=0"),("serial=781 default=0","serial=781 default=1"),
            ("stage=request label=abdrop_212_ground","stage=skip label=abdrop_212_ground"),
            ("frame=4160","frame=4160\n[R233 DROP] quarantine"),
            ("w=960","w=320"),("abdrop_212_ground.jpg","wrong.jpg"),
            ("fade=0,0 frame=4160","fade=0.2,0 frame=4160"),
        ]
        for old,new in bad:
            with self.subTest(old=old,new=new):
                self.assertIn(old,sample)
                try:
                    self.assertFalse(self.report(sample.replace(old,new,1))["complete"])
                except ValueError:
                    pass
        for dup in ("stage=game","stage=capture","[ActorBench] begin"):
            self.assertFalse(self.report(sample+next(line+"\n" for line in sample.splitlines() if dup in line))["complete"])

    def test_truncated_images(self):
        with tempfile.TemporaryDirectory() as work:
            path=Path(work)/"broken.jpg"
            for data in (b"",b"\xff\xd8\xff\xd9",b"\xff\xd8\xff\xc0\x00\x02\xff\xd9"):
                path.write_bytes(data)
                with self.assertRaises(ValueError):
                    cap.jpeg(path,(960,540))

    def test_camera(self):
        sample=example().replace("route=surface","route=surface lod=0")
        sight=("[ABDrop] stage=view ent=212 tick=4150 frame=4150 target=3,4,1.75 "
               "eye=3,-23.048,59.754 angles=65,90,0 fov=106.260,73.740\n")
        key="[ABDrop] stage=client tick=4150"
        text=sample.replace(key,sight+key,1)
        def report(src,near=1):
            with patch.object(cap, "jpeg", return_value="not-an-image"):
                return cap.summarize(src,"combat",Path("not-read"),(960,540),near)
        self.assertTrue(report(text)["complete"],report(text))
        self.assertFalse(self.report(text)["complete"])
        shifted=text.replace("eye=3,","eye=31,")
        self.assertTrue(report(shifted,2)["complete"])
        self.assertFalse(report(shifted)["complete"])
        self.assertFalse(report(text,2)["complete"])
        self.assertFalse(report(shifted.replace("target=3,","target=31,"),2)["complete"])
        for bad in (text.replace(sight,""), text.replace(sight,sight+sight),
                    text.replace("eye=3","eye=4"),text.replace("65,90,0","60,90,0"),
                    text.replace("frame=4150","frame=4151",1),text.replace("lod=0","lod=-1"),
                    text.replace("target=3,4","target=4,3"),text.replace("view ent=212","view ent=211")):
            self.assertFalse(report(bad)["complete"])

    def test_material_receipt_boundaries(self):
        rows=example().splitlines()
        idx=next(i for i,row in enumerate(rows) if "stage=renderer ent=212 tick=4160" in row)
        self.assertTrue(self.report(example())["shots"][1]["material_same_frame"])
        # A visible material can be reported on a previous render frame,
        # or after a JPEG has been delivered. Neither proves this JPEG.
        once=rows[idx]
        for middle in ([],[once.replace("tick=4160","tick=4150")]):
            record=self.report("\n".join(rows[:idx]+middle+rows[idx+1:]))
            self.assertTrue(record["complete"],record["issues"])
            self.assertFalse(record["shots"][1]["material_same_frame"])
            self.assertEqual(record["visual"],"NOT_TESTED")
        late=rows[:idx]+[rows[idx+1],once]+rows[idx+2:]
        self.assertFalse(self.report("\n".join(late))["shots"][1]["material_same_frame"])
        bad=self.report(example().replace("route=surface","route=lod-culled"))
        self.assertFalse(bad["complete"])
        self.assertIn("no-resting-material",bad["issues"])
        self.assertFalse(any(s["material_same_frame"] for s in bad["shots"]))

    def test_pair_boundaries(self):
        def setup(near):
            rec=dict(near=near,drop=dict(name="kar98k"),rest=(1,2,3),
                     client_routes=["weapon-drop"],npc_fire=6,damage_hit=0,
                     view={},material_receipts=2)
            snapshots={2450:("74","69","1","1","2450","6","0","1,2,40"),
                       4150:("74","69","1","1","0","0","1","1,2,3")}
            return [rec,{},{"bsp":"b","gsc":"g"},("sample",),[118],snapshots]
        def compare(before,after,module="same"):
            def load(folder):
                return dict(software=True,files={"cgamex86.dll":"same" if folder=="a" else module}),["combat"]
            with patch.object(pair,"load",side_effect=load),patch.object(pair,"evidence",side_effect=[before,after]):
                return pair.compare("a","b")
        base=setup(0)
        nearby=setup(2)
        self.assertTrue(compare(base,nearby)["identical_modules"])
        self.assertFalse(compare(base,nearby,"other")["identical_modules"])
        for index,value in ((1,{"cg_fov":"80"}),(2,{"bsp":"changed"}),(3,("event",)),
                            (4,[119]),(5,{4150:nearby[5][4150]})):
            rhs=setup(2)
            rhs[index]=value
            with self.assertRaises(ValueError):
                compare(base,rhs)
        for key in ("drop","rest","client_routes","npc_fire","damage_hit"):
            rhs=setup(2)
            rhs[0][key]=None
            with self.assertRaises(ValueError):
                compare(base,rhs)
        rhs=setup(2)
        rhs[5][4150]=rhs[5][4150][:-1]+("4,5,6",)
        with self.assertRaises(ValueError):
            compare(base,rhs)

    def test_command(self):
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            args=cap.options(["--port",str(root/"port"),"--game",str(root/"game"),
                              "--out",str(root/"out"),"--software","--prepare-only"])
            for case,(count,*_) in cap.CASES.items():
                cmd=cap.command(args,args.out/case,case)
                cfg=dict(zip(cmd[2:-2:3],cmd[3:-2:3]))
                self.assertEqual(cmd[-2:],["+spmap","actor_benchmark"])
                self.assertEqual(cfg["ab_case"],case)
                self.assertEqual(cfg["ab_count"],str(count))
                self.assertEqual(cfg["ab_dropTrace"],"2")
                self.assertNotIn("sv_gscTickProfile",cfg)
                self.assertNotIn("sv_fps",cfg)
                self.assertEqual(cfg["con_notifytime"],"0")
                self.assertEqual(cfg["ab_dropView"],"0")
                for flags,mode in ((["--near"],1),(["--near","1"],1),(["--near","2"],2)):
                    opts=cap.options(["--port",str(root/"port"),"--game",str(root/"game"),
                                      "--out",str(root/"out"),"--software","--prepare-only",*flags])
                    close=cap.command(opts,opts.out/case,case)
                    cfg2=dict(zip(close[2:-2:3],close[3:-2:3]))
                    self.assertEqual(cfg2,dict(cfg,ab_dropView=str(mode)))
                self.assertNotIn("cl_avidemo",cfg)
                self.assertNotIn("sv_rtMap",cfg)
                self.assertNotIn("fixedtime",cfg)
                self.assertNotIn("com_speeds",cfg)
                self.assertNotIn("+exec",cmd)

if __name__=="__main__":
    unittest.main()
