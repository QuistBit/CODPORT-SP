"""Synthetic mode and endpoint checks for the production CGAME FX parser."""
import argparse
from run_render_material_inventory import parse_fx


def check(asan):
    data = {}
    modes = {}
    expected = {}

    def add(kind, field, value, accept, mode=6):
        name = f"mode {mode} {kind} {field} {value}"
        media = ("playFx [ test/child ]" if kind == "FxRunner"
                 else "shaders [ gfx/test ]")
        data[name] = f"{kind}\n{{\n{field} {value}\n{media}\n}}\n".encode("ascii")
        modes[name] = mode
        expected[name] = accept

    for kind, field, limit in (("OrientedParticle", "life", 180000),
                               ("Decal", "life", 300000),
                               ("FxRunner", "delay", 210000)):
        for value in (str(limit), f"{limit} 60000", f"60000 {limit}", f"{limit:.1e}"):
            add(kind, field, value, True)
        for value in (str(limit + 1), f"{limit + 1} 1", f"1 {limit + 1}", "-1", "nan"):
            add(kind, field, value, False)
        other = "delay" if field == "life" else "life"
        add(kind, other, "60000", True)
        add(kind, other, "60001", False)
        add(kind, "life", "0", False)
        add(kind, "delay", "0", True)
        add(kind, "count", "129", False)
        for mode in (0, 1, 2, 3, 4, 5, 7):
            add(kind, field, str(limit), False, mode)
    for field in ("life", "delay"):
        add("Particle", field, "60000", True)
        add("Particle", field, "60001", False)
    add("OrientedParticle", "life", "1.8e+005", True)
    add("FxRunner", "delay", "1.5e+005 2.1e+005", True)
    rows = parse_fx(data, asan, modes)
    errors = []
    for name, row in rows.items():
        if ("refused" not in row) != expected[name]:
            errors.append(f"{name}: {row.get('refused', 'unexpected success')}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"PASS {len(rows)} CGAME FX range and mode checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    check(parser.parse_args().asan)
