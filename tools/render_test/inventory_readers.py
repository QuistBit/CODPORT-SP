"""Metadata readers for installed CoD1 assets. No extraction, code evaluation or execution."""
import collections
import math
import re
import struct
from pathlib import PurePosixPath


IMAGE_EXT = (".dds", ".tga", ".jpg", ".jpeg")
FOLDERS = {"xmodel": "xmodel", "xanim": "xanim", "xmodelparts": "xmodelparts",
           "xmodelsurfs": "xmodelsurfs", "vehicles": "vehicle", "weapons": "weapon",
           "collmaps": "collision", "sound": "audio", "video": "video", "eagle": "audio",
           "localizedstrings": "strings", "cameras": "camera", "soundaliases": "audio_aliases"}
SUFFIXES = {".shader": "shader_file", ".stype": "stype", ".atr": "animtree",
            ".gsc": "gsc", ".menu": "ui", ".bsp": "bsp", ".sun": "sun", ".efx": "fx"}
PREFIX = {
    "xmodel": ("xmodel/", ""), "xanim": ("xanim/", ""), "vehicle": ("vehicles/", ""),
    "xmodelparts": ("xmodelparts/", ""), "xmodelsurfs": ("xmodelsurfs/", ""),
    "animtree": ("animtrees/", ".atr"), "bsp": ("maps/", ".bsp"), "fx": ("fx/", ".efx"),
    "gsc": ("", ".gsc"), "weapon": ("weapons/", ""), "ui": ("", ".menu"),
    "image": ("", ""), "inline": ("", ""),
}


def file_kind(key):
    if re.search(r"\.bsp#\*\d+$", key):
        return "inline"
    ext = PurePosixPath(key).suffix
    if ext in IMAGE_EXT:
        return "image"
    if key == "fx/iw_impacts.csv":
        return "fx_table"
    if ext == ".dat" and key.startswith("fonts/"):
        return "font"
    if key.startswith(("ui/", "ui_mp/")) and ext in (".h", ".txt"):
        return "ui_config"
    return SUFFIXES.get(ext, FOLDERS.get(key.partition("/")[0], "other"))


def is_mp(key):
    return key.startswith(("maps/mp/", "weapons/mp/", "ui_mp/", "mptype/"))


def clean(value):
    v = value.strip().replace("\\", "/").lower()
    if (len(v) > 255 or not v.isprintable() or any(c in v for c in ':";')
            or any(t in ("", ".", "..") for t in v.split("/"))):
        return ""
    return v


def strip_image(v):
    v = clean(v)
    return v.rsplit(".", 1)[0] if v.endswith(IMAGE_EXT) else v


def stype_path(name, usage=None):
    if "@" not in name:
        return ""
    if not usage:
        if name.startswith("skins/"):
            usage = "model"
        elif name.startswith("textures/"):
            usage = "world"
        else:
            usage = "2d"
    return "shadertypes/%s/%s.stype" % (usage, name.split("/")[-1].split("@")[0])


def reference_path(kind, value, mp=False):
    v = clean(value)
    if not v or kind not in PREFIX:
        return ""
    prefix, ext = PREFIX[kind]
    if prefix and v.startswith(prefix):
        v = v[len(prefix):]
    if kind == "weapon" and not v.startswith(("mp/", "sp/")):
        v = ("mp/" if mp else "sp/") + v
    if kind == "bsp" and v.startswith("mp_"):
        v = "mp/" + v
    if ext and not v.endswith(ext):
        v += ext
    return prefix + v


def use(cat, dest, mode):
    if dest in cat.assets:
        cat.assets[dest].setdefault("uses", set()).add(mode)


def scan_file(cat, key, archive, info):
    record = cat.assets[key]
    kind = record["kind"]
    if kind == "image":
        with archive.open(info) as stream:
            prefix = stream.read(128)
        if key.endswith(".dds") and len(prefix) >= 128 and prefix[:4] == b"DDS ":
            h, w = struct.unpack_from("<II", prefix, 12)
            record["dimensions"] = [w, h]
            record["format"] = prefix[84:88].decode("ascii", "replace").rstrip("\0") or "DDS"
        elif key.endswith(".tga") and len(prefix) >= 18:
            record["dimensions"] = list(struct.unpack_from("<HH", prefix, 12))
            record["format"] = "TGA%d" % prefix[16]
        return
    if kind == "xmodelsurfs":
        with archive.open(info) as stream:
            version, count = struct.unpack("<HH", stream.read(4))
        record.update(version=version, surfaces=count)
        return
    if kind not in ("xanim", "xmodel", "xmodelparts", "bsp", "gsc", "animtree", "shader_file",
                    "stype", "weapon", "vehicle", "ui", "ui_config", "fx", "fx_table", "sun"):
        return
    if info.file_size > (128 if kind == "bsp" else 8) * 1024 * 1024:
        raise ValueError("metadata size limit")
    data = archive.read(info)
    if kind in ("xanim", "xmodel", "xmodelparts"):
        read_v14(cat, key, data)
    elif kind == "bsp":
        read_bsp(cat, key, data)
    else:
        text = data.decode("utf-8-sig", "replace").replace("\r", "")
        if kind in ("weapon", "vehicle"):
            read_definition(cat, key, text)
        else:
            read_text(cat, key, without_comments(text))


def read_bsp(cat, key, data):
    if len(data) < 272 or data[:8] != b"IBSP" + struct.pack("<I", 59):
        raise ValueError("unsupported BSP header")

    def lump(number, stride=1):
        size, start = struct.unpack_from("<II", data, 8 + 8 * number)
        if size and (start < 272 or size % stride or start + size > len(data)):
            raise ValueError("bad BSP lump %d" % number)
        return memoryview(data)[start:start + size]

    materials = lump(0, 72)
    soups = lump(6, 16)
    models = lump(27, 48)
    entity_data = lump(29)
    if not len(models) or not len(entity_data):
        raise ValueError("empty BSP models/entities")
    r = cat.assets[key]
    r.update(version=59, lightmaps=len(lump(1)) // (512 * 512 * 3), pvs_bytes=len(lump(28)),
             material_count=len(materials) // 72, model_count=len(models) // 48)
    # The same material may occupy multiple slots with different flags.
    r["materials"] = [m.split(b"\0", 1)[0].decode("latin1").lower()
                      for (m,) in struct.iter_unpack("<64s8x", materials)]
    for m in set(r["materials"]):
        cat.material(key, "world_material", m, "world")
    for number, (first, count) in enumerate(struct.iter_unpack("<24xII16x", models)):
        if first + count > len(soups) // 16:
            raise ValueError("invalid inline soup range")
        owner = key
        if number:
            owner = key + "#*" + str(number)
            cat.add_definition(owner, key, "inline", owner)
            cat.ref(key, "inline", owner)
        cat.assets[owner]["soups"] = count
        if number and count:
            indices = {struct.unpack_from("<H", soups, i * 16)[0] for i in range(first, first + count)}
            for i in sorted(indices):
                if i < len(r["materials"]):
                    cat.material(owner, "inline_material", r["materials"][i], "world")
                else:
                    cat.issue(owner, "invalid_inline_material", str(i))
    groups = collections.defaultdict(list)
    classes = collections.Counter()
    for i, body in enumerate(re.findall(rb"\{([^{}]*)\}", bytes(entity_data))):
        fields = {}
        for k, v in re.findall(rb'"([^"]+)"\s*"([^"]*)"', body):
            fields.setdefault(k.decode("latin1").lower(), v.decode("latin1"))
        cls = fields.get("classname", "").lower()
        classes[cls] += 1
        model, actor, vehicle, weapon = "", "", "", ""
        name = fields.get("model", "")
        if re.fullmatch(r"\*\d+", name):
            model = key + "#" + name
            cat.ref(key, cls + ".model", model, required=True)
        elif name:
            model = cat.resource(key, cls + ".model", "xmodel", name)
        if cls.startswith("actor_"):
            actor = cat.resource(key, "actor", "gsc", "aitype/" + cls[6:])
        if fields.get("vehicletype"):
            vehicle = cat.resource(key, "vehicle", "vehicle", fields["vehicletype"])
        gun = fields.get("weaponinfo") or (cls[7:] if cls.startswith("weapon_") else "")
        if gun:
            aliases = cat.radiant.get((is_mp(key), cls), ())
            if len(aliases) == 1 and not fields.get("weaponinfo"):
                weapon = next(iter(aliases))
                cat.ref(key, "weapon", weapon)
            else:
                weapon = cat.resource(key, "weapon", "weapon", gun)
        if model:
            use(cat, model, cls)
        for k in ("script_fxid", "script_animation", "script_animname", "animscript"):
            if k in fields:
                kind = "fx" if k == "script_fxid" else "xanim"
                ref = reference_path(kind, fields[k])
                if ref in cat.assets:
                    cat.ref(key, k, ref)
                elif clean(fields[k]):
                    # Mission-local aliases are resolved by scripts, not necessarily filenames.
                    r.setdefault("aliases", {}).setdefault(k, {})[fields[k]] = True
        groups[cls, model, actor, vehicle, weapon].append(i)
    for k, v in r.get("aliases", {}).items():
        r["aliases"][k] = sorted(v)
    r["entity_count"] = sum(classes.values())
    r["entity_classes"] = dict(classes)
    r["entities"] = []
    for group, indices in groups.items():
        fields = dict(zip(("class", "model", "actor", "vehicle", "weapon"), group))
        r["entities"].append(dict({k: v for k, v in fields.items() if v}, indices=indices))
    for role, filename in (("map_script", key[:-4] + ".gsc"), ("sun", "scripts/" + key.split("/")[-1][:-4] + ".sun")):
        if filename in cat.assets:
            cat.ref(key, role, filename)


class Reader:
    def __init__(self, data):
        self.data = data
        self.at = 0

    def take(self, n):
        if n < 0 or self.at + n > len(self.data):
            raise ValueError("metadata out of range")
        self.at += n
        return self.at - n

    def unpack(self, fmt):
        return struct.unpack_from("<" + fmt, self.data, self.take(struct.calcsize("<" + fmt)))

    def count(self):
        return self.unpack("H")[0]

    def name(self):
        end = self.data.find(b"\0", self.at, self.at + 128)
        if end < 0:
            raise ValueError("missing name terminator")
        return self.data[self.take(end + 1 - self.at):end].decode("latin1").lower()


def read_v14(cat, key, data):
    r = Reader(data)
    obj = cat.assets[key]
    obj["version"] = r.count()
    if obj["version"] != 14:
        raise ValueError("unsupported format version")
    if obj["kind"] == "xmodel":
        bounds = r.unpack("6f")
        table = [(r.unpack("f")[0], r.name()) for _ in range(3)]
        if not all(math.isfinite(v) for v in bounds + tuple(d for d, _ in table)):
            raise ValueError("nonfinite metadata")
        r.take(4)
        for _ in range(r.unpack("I")[0]):
            r.take(36 + 48 * r.unpack("I")[0])
        obj["bounds"] = list(bounds)
        obj["lods"] = []
        for i, (distance, name) in enumerate(table):
            if not name:
                continue
            skins = [r.name() for _ in range(r.count())]
            obj["lods"].append({"slot": i, "distance": distance, "name": name, "skins": skins})
            cat.resource(key, f"lod{i}.surfaces", "xmodelsurfs", name)
            # The renderer shares LOD0's bind skeleton across every surface LOD.
            if i == 0:
                cat.resource(key, "lod0.parts", "xmodelparts", name)
            for s in skins:
                if not s.startswith("skins/"):
                    s = "skins/" + s
                cat.material(key, f"lod{i}.skin", s, "model")
        if r.at != len(data) or not obj["lods"]:
            raise ValueError("bad xmodel metadata size")
        return
    if obj["kind"] == "xmodelparts":
        children, roots = r.unpack("HH")
        if not roots or roots + children > 4096:
            raise ValueError("invalid bone count")
        for i in range(children):
            if r.unpack("B")[0] >= roots + i:
                raise ValueError("invalid parent index")
            r.take(18)
        bones = []
        for _ in range(children + roots):
            bones.append(r.name())
            r.take(24)
        obj["bones"] = bones
        obj["roots"] = roots
        if len(data) - r.at not in (0, len(bones)):
            raise ValueError("bad parts metadata size")
        return
    frames, bones, flags, fps = r.unpack("HHBH")
    obj.update(frames=frames, fps=fps, bone_count=bones, loop=bool(flags & 1), delta=bool(flags & 2))
    if not frames or not fps or bones > 4096 or flags & ~3:
        raise ValueError("invalid animation header")
    serialized = frames + (flags & 1)
    if flags & 2:
        for stride in (2, 12):
            n = r.count()
            if n > serialized:
                raise ValueError("invalid root key count")
            if 1 < n < serialized:
                r.take(n * (2 if serialized > 256 else 1))
            r.take(n * stride)
    r.take(2 * ((bones + 7) // 8))
    # Header + bone names only. We do not sample, serialize or execute any tracks.
    obj["bones"] = [r.name() for _ in range(bones)]


def read_definition(cat, key, text):
    fields = text.strip().split("\\")
    if fields[0] not in ("WEAPONFILE", "VEHICLEFILE"):
        raise ValueError("unsupported definition header")
    obj = cat.assets[key]
    for field, value in zip(fields[1::2], fields[2::2]):
        field, value = field.lower(), value.strip()
        if not value or value.lower() in ("none", "null", "0"):
            continue
        if field in ("type", "weaponclass", "weapontype"):
            obj[field] = value
        elif field == "radiantname":
            obj[field] = value.lower()
            cat.radiant[is_mp(key), value.lower()].add(key)
        elif field.endswith("model"):
            model = cat.resource(key, field, "xmodel", value)
            use(cat, model, "weapon")
        elif field.endswith("anim"):
            cat.resource(key, field, "xanim", value)
        elif field.endswith("effect"):
            cat.resource(key, field, "fx", value)
        elif field in ("turretweapon", "altweapon"):
            cat.resource(key, field, "weapon", value)
        elif field in ("hudicon", "ammoicon", "killicon", "modeicon", "reticlecenter", "reticleside",
                       "adsoverlayshader"):
            mat = cat.material(key, field, value, "2d")
            use(cat, mat, "hud")


COMMENT = re.compile(r'"[^"\r\n]*"|//[^\n]*|/\*.*?(?:\*/|\Z)', re.S)
TOKEN = re.compile(r'"([^"\n]*)"|([{}])|([^\s"{}]+)')


def without_comments(s):
    return COMMENT.sub(lambda m: m[0] if m[0].startswith('"') else "\n", s)


def read_shader(cat, key, text):
    # Top-level declarations only. Nested braces are passes or combiner programs.
    depth, label, start = 0, "", 0
    for m in TOKEN.finditer(text):
        if m[2] == "{":
            if depth == 0:
                start = m.end()
            depth += 1
        elif m[2] == "}":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced material closing brace")
            if depth == 0:
                name = strip_image(label)
                if name:
                    ident = "shader:" + name
                    if ident not in cat.assets:
                        obj = cat.add_definition(ident, key, "shader", name)
                        obj["method"] = "script"
                        cat.ref(key, "defines", ident)
                        read_stages(cat, ident, text[start:m.start()])
                    else:
                        cat.assets[ident].setdefault("also_defined", []).append(key)
                label = ""
        elif depth == 0:
            label = m[1] or m[3] or ""
    if depth:
        raise ValueError("unclosed material definition")


def read_stages(cat, key, body):
    low = body.lower()
    flags = re.findall(r"\b(?:blendfunc|alphafunc|alphagen|animmap|tcmod|depthwrite|polygonoffset|"
                       r"nextbundle|cubemap|fogparms|autosprite2?|nomipmaps|nopicmip)\b", low)
    obj = cat.assets[key]
    obj["operations"] = sorted(set(flags))
    obj["uses_texture"] = "$texturename" in low
    obj["blend"] = sorted(set(re.findall(r"\bblendfunc[ \t]+([\w_]+(?:[ \t]+gl_\w+)?)", low)))
    for op, args in re.findall(r"\b(map|clampmap|animmap|oneshotanimmap|cubemap)[ \t]+([^{}\n]+)", low):
        tokens = [x.strip('"') for x in re.findall(r'"[^"]+"|\S+', args)]
        if op.endswith("animmap"):
            tokens = tokens[1:]
        else:
            while tokens and tokens[0] in ("clamp", "clampx", "clampy", "noopt", "nomipmaps", "nopicmip"):
                tokens.pop(0)
            tokens = tokens[:1]
        for name in tokens:
            # FX maps may use /gfx/... for the virtual root inside the PK3.
            if name.startswith("/"):
                name = name[1:]
            if name and name[0] not in "$*" and clean(name):
                cat.image(key, op, name, required=op != "cubemap")


def read_fx(cat, key, text):
    obj = cat.assets[key]
    obj["emitters"] = dict(collections.Counter(re.findall(
        r"\b(particle|emitter|fxrunner|light|tail|orientedparticle|decal|line|cylinder|sound)\s*\{", text)))
    for role, contents in re.findall(r"\b(shaders|models|playfx|emitfx|impactfx|deathfx)\s*\[([^\]]*)\]", text):
        for v in re.findall(r'\S+', contents):
            v = v.strip('"')
            if role == "shaders":
                cat.material(key, role, v)
            elif role == "models":
                cat.resource(key, role, "xmodel", v)
            else:
                cat.resource(key, role, "fx", v)


SCRIPT_CALLS = {
    "precachemodel": "xmodel", "setmodel": "xmodel", "attach": "xmodel", "detach": "xmodel",
    "precacheitem": "weapon", "giveweapon": "weapon", "switchtoweapon": "weapon",
    "precachevehicle": "vehicle", "using_animtree": "animtree", "loadfx": "fx",
    "precacheshader": "shader", "setshader": "shader", "precachestatusicon": "shader",
}
CALL = re.compile(r'\b(' + "|".join(SCRIPT_CALLS) + r')\s*\(\s*("([^"\n]*)")?')
NAMESPACE = re.compile(r"(?<![\w\\/])((?:[a-z0-9_]+[\\/])+[a-z0-9_]+)\s*::")
FIELD = re.compile(r'\.(hatmodel|weapon|secondaryweapon|grenadeweapon)\s*=\s*"([^"\n]+)"')
MOTION = re.compile(r"\b(linkto|unlink|attach|detach|delete|spawn|hide|show|setmodel|moveto|"
                    r"rotateto|rotateyaw|rotatepitch|rotateroll|animscripted|setanim|playfx|"
                    r"playfxontag|setvehgoalpos|setvehgoalentity)\s*\(")


def read_gsc(cat, key, text):
    obj = cat.assets[key]
    # No evaluation. A reference is static evidence, never proof a call was reached.
    bare = re.sub(r'"[^"\n]*"', lambda m: " " * len(m[0]), text)
    obj["mechanisms"] = dict(collections.Counter(MOTION.findall(bare)))
    for ns in NAMESPACE.findall(bare) + re.findall(r"#include\s+([\w/\\]+)", bare):
        cat.resource(key, "script", "gsc", ns)
    computed = collections.Counter()
    for match in CALL.finditer(text):
        role, quoted, value = match.groups()
        if bare[match.start()] == " ":
            continue
        if not quoted or text[match.end():match.end() + 16].lstrip().startswith("+"):
            computed[role] += 1
            continue
        if not value:
            continue
        kind = SCRIPT_CALLS[role]
        if kind == "shader":
            mat = cat.material(key, role, value, "2d")
            use(cat, mat, "hud")
        else:
            if role == "precacheitem" and value.startswith("item_"):
                obj.setdefault("items", []).append(value)
                continue
            target = cat.resource(key, role, kind, value, required=role != "precacheitem")
            if role in ("attach", "detach"):
                use(cat, target, "attached")
            elif role == "setmodel":
                use(cat, target, "character" if key.startswith("character/") else "script_model")
    if computed:
        obj["computed"] = dict(computed)
    for role, value in FIELD.findall(text):
        kind = "xmodel" if role == "hatmodel" else "weapon"
        if value not in ("none", "null"):
            cat.resource(key, role, kind, value, required=False)
    for role, value, tag in re.findall(
            r'\b(attach|detach)\s*\(\s*"([^"\n]+)"\s*,\s*"([\w. -]+)"', text):
        model = reference_path("xmodel", value)
        if model:
            obj.setdefault("attachments", []).append({"role": role, "model": model, "tag": tag})
    tags = sorted(set(re.findall(r'\blinkto\s*\([^,\n]+,\s*"([\w. -]+)"', text)))
    if tags:
        obj["link_tags"] = tags
    for value in re.findall(r"%([a-z_]\w*)", bare):
        path = reference_path("xanim", value)
        if path in cat.assets:
            cat.ref(key, "animation", path)
    # Catch names assigned indirectly to arrays and arguments to script helpers.
    for value in set(re.findall(r'"([^"\n]{1,255})"', text)):
        dest = clean(value)
        if dest and dest in cat.assets and dest.startswith(("xmodel/", "xanim/", "gfx/", "fx/", "weapons/")):
            cat.ref(key, "literal", dest)


def read_text(cat, key, text):
    kind = cat.assets[key]["kind"]
    text = text.lower()
    if kind == "gsc":
        read_gsc(cat, key, text)
    elif kind == "animtree":
        for name in re.findall(r"(?m)^[ \t]*([a-z0-9_]+)\b", text):
            path = reference_path("xanim", name)
            if path in cat.assets:
                cat.ref(key, "clip", path)
    elif kind == "shader_file":
        read_shader(cat, key, text)
    elif kind == "stype":
        read_stages(cat, key, text)
    elif kind == "fx":
        read_fx(cat, key, text)
    elif kind == "fx_table":
        for name in re.findall(r"[^,\s]+\.efx", text):
            cat.resource(key, "impact", "fx", name)
    elif kind in ("ui", "ui_config", "sun"):
        for role, value in re.findall(r'\b(background|asset_shader|cursorshader|shader|sunshader|flareshader)'
                                      r'\s+"?([a-z0-9_./@-]+)', text):
            if "/" in value:
                mat = cat.material(key, role, value, "2d")
                use(cat, mat, "hud")
        for value in re.findall(r'\b((?:ui|ui_mp)/[\w/.-]+\.(?:menu|h))\b', text):
            cat.ref(key, "include", value)


def link_rigs(cat):
    """Suggest possible pairings by bone names only. This does not validate poses."""
    models = collections.defaultdict(set)
    for k, model in cat.assets.items():
        if not model.get("lods") or model["lods"][0]["slot"] != 0:
            continue
        parts = cat.assets.get("xmodelparts/" + model["lods"][0]["name"], {})
        if parts.get("read_error"):
            continue
        for bone in parts.get("bones", ()):
            models[bone].add(k)
    for clip in cat.assets.values():
        if clip["kind"] != "xanim" or not clip.get("bones") or clip.get("read_error"):
            continue
        sets = [models.get(name, set()) for name in set(clip["bones"])]
        matches = set.intersection(*sorted(sets, key=len))
        if matches:
            clip["bone_name_candidates"] = sorted(matches)
