"""Offline USE receipt checks. These fixtures never assert an in-game result."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import drop_capture as cap
from test_drop_capture import example

def scenario(case="combat", explicit_model=False):
    base=example(case).replace("sample ms=8000","sample ms=20000").replace(
        "leader steps=160 inputs=0 moved=0","leader steps=400 inputs=147 moved=150").replace(
        "end time=9050","end time=21050")
    world=cap.CASES[case][3]
    stock=cap.CASES[case][5]-2
    slot="105" if explicit_model else "0"
    model="xmodel/weapon_FG42" if explicit_model else "-"
    source="ent=212 item=31 model=85 marked=1 start=5650 move=0 still=1"
    outgoing=f"ent=220 item=30 model={slot} marked=0 start=0 move=0 still=1"
    loc="3,4,1.75"
    hand=f"[ABDrop] stage=client tick=14500 {source} route=weapon-drop handle=58 submitted=1 world={world} base={loc} xyz={loc} fade=0,0"
    ground=f"[ABDrop] stage=client tick=15700 {outgoing} route=weapon-world handle=70 submitted=1 world={model} base={loc} xyz={loc} fade=0,0"
    angles=" serverAim=64.0,358.5 predictedAim=0,-1.5 cameraAim=1.5,0"
    rows=[
        f"[ABDrop] stage=walk tick=6650 ent=212 gen=8 wp=15 item=31 model=85 old=10 slot=1 oldClip=20 oldReserve=120 target={loc} xyz=-1400,4,24",
        f"[ABDrop] stage=server tick=14500 {source} seq=4 visible=1 xyz={loc}",
        hand+" frame=14510",
        "[ABDrop] stage=cursor tick=14500 frame=14510 ent=212 hint=19 value=31 active=10 wp=15"+angles,
        "[ABDrop] stage=request label=abdrop_212_hint frame=14510 ent=212",
        hand+" frame=14530",
        "[render_test] stage=capture w=960 h=540 path=screenshots/abdrop_212_hint.jpg",
        "[ABDrop] stage=press tick=15000 hint=19 value=31 wp=15 old=10 slot=1 range=65.000 xyz=-26,4,24",
        f"[ABDrop] stage=exchange tick=15000 source=212 wp=15 clip=2 reserve={stock} held=0 ent=220 gen=1 old=10 oldClip=20 oldReserve=120 item=30 model={slot} marked=0 class=weapon_fg42 world=xmodel/weapon_FG42 xyz={loc}",
        f"[ABDrop] stage=event tick=15000 item=31 wp=15 ammoOnly=0 owned=1 clip=2 reserve={stock}",
        "[ABDrop] stage=release tick=15050 requested=15",
        f"[ABDrop] stage=ready tick=15650 weapon=15 slot=1 clip=2 reserve={stock}",
        f"[ABDrop] stage=server tick=15700 {outgoing} seq=6 visible=1 xyz={loc}",
        ground+" frame=15715",
        f"[ABDrop] stage=equipped tick=15700 frame=15715 ent=220 old=10 item=30 model={slot} handle=70 defined=xmodel/weapon_FG42 weapon=15 predicted=15 selected=15 clip=2 reserve={stock}"+angles,
        "[ABDrop] stage=request label=abdrop_220_equip frame=15715 ent=220",
        "220:ET_ITEM             weapon_fg42",
        ground+" frame=15735",
        f"[render_test] stage=renderer ent=220 tick=15735 handle=70 material=104 route=surface lod=0 shader=skins/test serial=781 default=0 xyz={loc}",
        "[render_test] stage=capture w=960 h=540 path=screenshots/abdrop_220_equip.jpg",
        "[ABDrop] stage=summary ready=1 walked=147 edges=1 releases=1 pressed=15000 raised=15650",
    ]
    key="[ActorBench] sample ms=20000"
    return base.replace(key,"\n".join(rows)+"\n"+key)

class UseEvidence(unittest.TestCase):
    def observe(self,text,case="combat"):
        with patch.object(cap,"jpeg",return_value="fixture"):
            return cap.summarize(text,case,Path("not-read"),(960,540),pickup=True)

    def test_receipts(self):
        for case in cap.CASES:
            for explicit in (True,False):
                rec=self.observe(scenario(case,explicit),case)
                self.assertTrue(rec["complete"],rec)
                self.assertTrue(rec["pickup_observed"])
                self.assertEqual(rec["visual"],"NOT_TESTED")
                self.assertEqual(rec["pickup"],"PARTIAL")
                for point in ("cursor","equipped"):
                    self.assertEqual(rec["aim_delta_degrees"][point]["predictedAim"],(-64.,0.))
                    self.assertEqual(rec["aim_delta_degrees"][point]["cameraAim"],(-62.5,1.5))
                self.assertEqual(len(rec["shots"]),5)
                self.assertFalse(rec["shots"][3]["material_same_frame"])
                self.assertTrue(rec["shots"][4]["material_same_frame"])

    def test_failures(self):
        sample=scenario()
        for old,new in (("walk tick=6650","walk tick=1050"),("212 gen=8 wp=15 item=31 model=85 old","212 gen=9 wp=15 item=31 model=85 old"),
                        ("walked=147","walked=0"),("inputs=147","inputs=0"),("range=65","range=73"),
                        ("hint=19 value=31","hint=12 value=31"),("active=10","active=15"),
                        ("serverAim=","wrong="),("cameraAim=1.5,0","cameraAim=nan,0"),
                        ("edges=1","edges=2"),("releases=1","releases=0"),("release tick=15050","release tick=15100"),
                        ("held=0","held=10"),("oldReserve=120","oldReserve=90"),("class=weapon_fg42","class=weapon_wrong"),
                        ("ammoOnly=0","ammoOnly=1"),("owned=1","owned=0"),("predicted=15","predicted=10"),
                        ("weapon=15 slot=1","weapon=15 slot=2"),("requested=15","requested=10"),
                        ("selected=15 clip=2","selected=15 clip=0"),("route=weapon-world","route=weapon-slot-missing"),
                        ("stage=renderer ent=220","stage=renderer ent=219"),("abdrop_220_equip.jpg","wrong.jpg"),
                        ("220:ET_ITEM","221:ET_ITEM"),("stage=event","stage=refused")):
            with self.subTest(old=old):
                self.assertIn(old,sample)
                self.assertFalse(self.observe(sample.replace(old,new,1))["complete"])
        for stage in ("press","event","equipped","cursor","release","exchange","ready"):
            row=next(s for s in sample.splitlines() if f"stage={stage} " in s)
            self.assertFalse(self.observe(sample.replace(row,""))["complete"])
            self.assertFalse(self.observe(sample+row+"\n")["complete"])

    def test_command(self):
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            args=["--port",str(root/"port"),"--game",str(root/"game"),"--out",str(root/"out"),
                  "--software","--prepare-only","--pickup"]
            opt=cap.options(args)
            cmd=cap.command(opt,root/"out/combat-02","combat")
            cfg=dict(zip(cmd[2:-2:3],cmd[3:-2:3]))
            self.assertEqual(cfg["ab_duration"],"20000")
            self.assertEqual(cfg["ab_dropUse"],"1")
            self.assertEqual(cfg["ab_dropTrace"],"2")
            self.assertNotIn("ab_dropView",cfg)
            self.assertNotIn("sv_cheats",cfg)
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                cap.options(args+["--near","2"])

if __name__=="__main__":
    unittest.main()
