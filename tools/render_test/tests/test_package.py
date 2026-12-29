"""Packaging checks do not start a game or require a retail installation."""
import sys
import unittest
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import package


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.command = (HERE / "RenderTest.cmd").read_text(encoding="ascii")

    def test_isolated_settings(self):
        launch = package.launchers(self.command)
        scene, campaign = (launch[n].decode("ascii") for n in ("RenderTest.cmd", "Pathfinder.cmd"))
        self.assertIn('set "home=%~dp0render-profile"', scene)
        self.assertIn('set "home=%~dp0profile"', campaign)
        self.assertIn("+set r_cod1NativeXModel 3 +spmap render_test\r\n", scene)
        self.assertNotIn("r_cod1NativeXModel", campaign)
        self.assertIn("+spmap pathfinder\r\n", campaign)
        self.assertEqual(launch, package.launchers(scene))
        for cmd in (scene, campaign):
            self.assertEqual(cmd.count("+spmap "), 1)
            self.assertNotIn("ui_e0337ClickPregame", cmd)
            self.assertIn('+set fs_homepath "%home%"', cmd)
            self.assertNotIn("\n", cmd.replace("\r\n", ""))

    def test_launcher_drift(self):
        for command in [self.command.replace("render-profile", "profile"),
                        self.command.replace("r_cod1NativeXModel 3", "r_cod1NativeXModel 1"),
                        self.command + " +god", self.command + " +SPDEVMAP pathfinder",
                        self.command + " +spmap training"]:
            with self.assertRaises(ValueError):
                package.launchers(command)

    def test_actor_files(self):
        sys.path.insert(0, str(HERE.parent))
        try:
            from actor_benchmark import build
        finally:
            sys.path.remove(str(HERE.parent))
        original = {"qagamex86.dll": b"[ActorBench] actions ",
                    "uix86.dll": b"[ActorBench] pregame ", "README.txt": b"render",
                    **package.launchers(self.command)}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            build.install(path / "main")
            data = original.copy()
            package.add_actor_benchmark(data, path)
            self.assertEqual(set(data) - set(original),
                             {"ActorBenchmark.cmd", "main/maps/actor_benchmark.bsp",
                              "main/maps/actor_benchmark.gsc", "PathfinderProfile.cmd",
                              "main/actor_profile.cfg", "main/actor_follow16.cfg",
                              "main/actor_standing5.cfg", "main/actor_standing16.cfg",
                              "main/actor_empty0.cfg", "main/actor_follow5.cfg", "Actor-Frames.html"})
            html = data["Actor-Frames.html"]
            self.assertEqual(html, (HERE.parent/"actor_benchmark/Actor-Frames.html").read_bytes().replace(b"\r\n", b"\n"))
            self.assertEqual(html.count(b"<script>"), 1)
            self.assertIn(b"default-src 'none'", html)
            self.assertIn(b"[ACTOR_FRAME]", html)
            self.assertIn(b"Actor-Frames.html", data["README.txt"])
            for fragment in (b"innerHTML", b"document.write", b"fetch(", b"http://", b"https://", b"eval("):
                self.assertNotIn(fragment, html)
            self.assertIn(b"+spmap actor_benchmark", data["ActorBenchmark.cmd"])
            self.assertEqual(data["main/actor_profile.cfg"].splitlines(),
                             [b"set logfile 1", b"set sv_gscTickProfile 2", b"set com_speeds 4"])
            for case, count in (("empty", 0), ("standing", 5), ("standing", 16), ("follow", 5), ("follow", 16)):
                cfg = data[f"main/actor_{case}{count}.cfg"]
                self.assertEqual(cfg.splitlines(), data["main/actor_profile.cfg"].splitlines() + [
                    b"set ab_batch 0", b"set ab_exit 0", b"set ab_seed 2003",
                    f"set ab_case {case}".encode(), f"set ab_count {count}".encode(),
                    b"set ab_duration 60000", b"spmap actor_benchmark"])
                self.assertNotIn(b"\n", cfg.replace(b"\r\n", b""))
            cmd = data["PathfinderProfile.cmd"]
            self.assertIn(b'set "home=%~dp0profile-pathfinder-timing"', cmd)
            self.assertIn(b'+exec actor_profile.cfg +spmap pathfinder\r\n', cmd)
            self.assertIn(b'if not exist "%~dp0main\\actor_profile.cfg"', cmd)
            self.assertEqual(cmd.count(b"+exec "), 1)
            self.assertEqual(cmd.count(b"+spmap "), 1)
            self.assertNotIn(b"r_cod1NativeXModel", cmd)
            self.assertNotIn(b"render_test", cmd)
            self.assertNotIn(b"+god", cmd)
            self.assertNotIn(b"\n", cmd.replace(b"\r\n", b""))
            for key in ("ActorBenchmark.cmd", "RenderTest.cmd", "Pathfinder.cmd"):
                self.assertNotIn(b"actor_profile", data[key])
                self.assertNotIn(b"sv_gscTickProfile", data[key])
                self.assertNotIn(b"com_speeds", data[key])
                if key in original:
                    self.assertEqual(original[key], data[key])
            self.assertNotIn(b"\n", data["ActorBenchmark.cmd"].replace(b"\r\n", b""))
            with self.assertRaises(ValueError):
                package.add_actor_benchmark({**original, "uix86.dll": b"old"}, path)
            for ext in ("gsc", "bsp"):
                name = path / ("main/maps/actor_benchmark." + ext)
                raw = name.read_bytes()
                name.write_bytes(raw + b"changed")
                with self.assertRaises(ValueError):
                    package.add_actor_benchmark(original.copy(), path)
                name.write_bytes(raw)

    def test_no_private_observer(self):
        modules = dict.fromkeys(package.MODULES, b"[render_test] [OPT_FRAME]")
        package.check_distributable(modules)
        for tag in (b"cg_e0330Route", b"E0330 ROUTE", b"E0595 SCENE", b"WEAPON_TRACE", b"886 kick"):
            with self.assertRaises(ValueError):
                package.check_distributable({**modules, "cgamex86.dll": tag})


if __name__ == "__main__":
    unittest.main()
