#!/usr/bin/env python3
"""Export the Number Hop STLs and pack them into pre-coloured 3MF plates.

  ./build.py                     boards 0-50, end cap, characters, press-fit gauge
  ./build.py --start 51 --end 100    only the boards that extend the line later

Needs OpenSCAD and the Nunito Bold font. Plates suit a 256 x 256 mm bed, with
the front strip left free for the prime tower.
"""
import argparse
import os
import subprocess
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
STL, OUT = HERE / "stl", HERE / "3mf"
COLOURS = [("white", "#FFFFFF"), ("green", "#8CD91F"), ("black", "#161616"), ("red", "#CC1A1A")]
WHITE, GREEN, BLACK, RED = range(4)

# character -> filament of each region (others in the .scad need more colours)
CHARACTERS = {
    "frog":    dict(base=GREEN, cream=WHITE, dark=BLACK, light=WHITE),
    "car":     dict(base=RED, cream=WHITE, yellow=WHITE, dark=BLACK, light=WHITE),
    "rabbit":  dict(base=WHITE, cream=WHITE, pink=RED, dark=BLACK, light=WHITE),
    "ladybug": dict(base=RED, dark=BLACK, light=WHITE),
    "apple":   dict(base=RED, cream=WHITE, dark=BLACK, light=GREEN),
}
# Same figures with a one-colour body; only the first FACE_H mm (the face, which
# prints on the bed) is coloured, so filament changes stop after three layers
FACE_H, BODY = 0.6, WHITE
FACE_ONLY = {**CHARACTERS, "rocket": dict(base=WHITE, cream=BLACK, pink=RED, yellow=RED, dark=BLACK, light=BLACK)}
MORE_FACE_ONLY = {
    "penguin":    dict(base=BLACK, cream=WHITE, pink=RED, dark=BLACK, light=WHITE),
    "panda":      dict(base=WHITE, pink=RED, dark=BLACK, light=WHITE),
    "turtle":     dict(base=GREEN, cream=WHITE, pink=RED, dark=BLACK),
    "dinosaur":   dict(base=GREEN, cream=WHITE, pink=RED, dark=BLACK),
    "strawberry": dict(base=RED, cream=WHITE, dark=BLACK, light=GREEN),
    "watermelon": dict(base=GREEN, cream=WHITE, pink=RED, dark=BLACK),
    "mushroom":   dict(base=WHITE, pink=RED, dark=BLACK, light=WHITE),
    "football":   dict(base=WHITE, dark=BLACK),
}


def scad(source, out, **defs):
    args = [f"-D{k}={str(v).lower() if isinstance(v, bool) else repr(v) if not isinstance(v, str) else chr(34) + v + chr(34)}"
            for k, v in defs.items()]
    r = subprocess.run(["openscad", "-o", str(out), *args, str(HERE / source)], capture_output=True, text=True)
    if r.returncode or "WARNING" in r.stderr:
        raise SystemExit(f"{out.name}: {r.stderr}")


def read_stl(path):
    index, verts, tris, cur = {}, [], [], []
    for line in path.read_text().splitlines():
        w = line.split()
        if w and w[0] == "vertex":
            v = tuple(w[1:4])
            if v not in index:
                index[v] = len(verts)
                verts.append(v)
            cur.append(index[v])
            if len(cur) == 3:
                if len(set(cur)) == 3:
                    tris.append(tuple(cur))
                cur = []
    return verts, tris


def write_plate(name, items):
    """items: [(object name, x, y, [(part name, filament, stl path)], {slicer setting: value})]"""
    res, build, cfg, nid = [], [], [], 2
    for obj, x, y, parts, settings in items:
        comps = vols = ""
        for label, slot, path in parts:
            verts, tris = read_stl(path)
            vs = "".join(f'<vertex x="{a}" y="{b}" z="{c}"/>' for a, b, c in verts)
            ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
            res.append(f'<object id="{nid}" type="model" name="{obj}_{label}" pid="1" pindex="{slot}">'
                       f"<mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh></object>")
            comps += f'<component objectid="{nid}"/>'
            vols += (f'<part id="{nid}" subtype="normal_part"><metadata key="name" value="{label}"/>'
                     f'<metadata key="extruder" value="{slot + 1}"/></part>')
            nid += 1
        res.append(f'<object id="{nid}" type="model" name="{obj}"><components>{comps}</components></object>')
        build.append(f'<item objectid="{nid}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>')
        extra = "".join(f'<metadata key="{k}" value="{v}"/>' for k, v in settings.items())
        cfg.append(f'<object id="{nid}"><metadata key="name" value="{obj}"/>'
                   f'<metadata key="extruder" value="1"/>{extra}{vols}</object>')
        nid += 1
    head = '<?xml version="1.0" encoding="UTF-8"?>\n'
    ns = "http://schemas.openxmlformats.org/package/2006/"
    ms = "http://schemas.microsoft.com/3dmanufacturing/"
    colours = "".join(f'<m:color color="{c}FF"/>' for _, c in COLOURS)
    with zipfile.ZipFile(OUT / f"{name}.3mf", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", f'{head}<Types xmlns="{ns}content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                   '<Default Extension="config" ContentType="text/xml"/></Types>')
        z.writestr("_rels/.rels", f'{head}<Relationships xmlns="{ns}relationships"><Relationship '
                   f'Target="/3D/3dmodel.model" Id="rel0" Type="{ms}2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", f'{head}<model unit="millimeter" xml:lang="en-US" xmlns="{ms}core/2015/02" '
                   f'xmlns:m="{ms}material/2015/02"><resources><m:colorgroup id="1">{colours}</m:colorgroup>'
                   f'{"".join(res)}</resources><build>{"".join(build)}</build></model>')
        z.writestr("Metadata/model_settings.config", f'{head}<config>{"".join(cfg)}</config>')


def boards(start, end):
    out = []
    for s in [0] + list(range(11, 101, 10)):
        e = 10 if s == 0 else s + 9
        if s >= start and e <= end:
            out.append((f"{s}-{e}", dict(start_value=s, count=e - s + 1, join_left=s > 0, join_right=True)))
    return out


def plan(start, end):
    """-> ({plate: items}, [scad jobs])"""
    jobs, bottoms, tops, plates = [], [], [], {}

    def part(source, name, **defs):
        path = STL / f"{name}.stl"
        jobs.append((source, path, defs))
        return path

    for tag, d in boards(start, end):
        bottoms.append((f"bottom_{tag}", [
            (c, slot, part("Regua_T.scad", f"bottom_{tag}_{c}", part=f"bottom{c}", **d))
            for c, slot in (("white", WHITE), ("green", GREEN))]))
        tops.append((f"top_{tag}", [
            (c, slot, part("Regua_T.scad", f"top_{tag}_{c}", part="top" + ("lime" if c == "green" else c), **d))
            for c, slot in (("white", WHITE), ("green", GREEN), ("black", BLACK), ("red", RED))]))
    for kind, objs in (("bottoms", bottoms), ("tops_fit4.9", tops)):
        for i in range(0, len(objs), 3):
            group = objs[i:i + 3]
            tag = group[0][0].split("_")[1].split("-")[0] + "-" + group[-1][0].split("-")[-1]
            plates[f"{kind}_{tag}"] = [(n, 34, 186 - 69 * k, p, {}) for k, (n, p) in enumerate(group)]
    if start == 0:
        cap = part("Regua_T.scad", "end_cap", part="cap")
        # joins the last, two-board plate of bottoms
        plates[[k for k in plates if k.startswith("bottoms")][-1]].append(("end_cap", 60, 48, [("white", WHITE, cap)], {}))
        plates["characters"] = [
            (c, 60 + 45 * (k % 3), 170 - 45 * (k // 3),
             [(r, slot, part("Personagens_T.scad", f"{c}_{r}", character=c, part=r)) for r, slot in regions.items()],
             {"wall_loops": 6})   # makes the pegs solid
            for k, (c, regions) in enumerate(CHARACTERS.items())]
        for plate, figures in (("characters_face_only", FACE_ONLY), ("characters_more_face_only", MORE_FACE_ONLY)):
            plates[plate] = [
                (c, 60 + 45 * (k % 3), 170 - 45 * (k // 3),
                 [("body", BODY, part("Personagens_T.scad", f"faceonly-{c}_body", character=c, part="body", detail_h=FACE_H))] +
                 [("face" if r == "base" else r, slot,
                   part("Personagens_T.scad", f"faceonly-{c}_{r}", character=c, part="face" if r == "base" else r, detail_h=FACE_H))
                  for r, slot in regions.items()],
                 {"wall_loops": 6})
                for k, (c, regions) in enumerate(figures.items())]
        plates["press_fit_gauge"] = [
            ("gauge_holes", 104, 150, [("white", WHITE, part("Regua_T.scad", "gauge_holes", part="gauge_holes"))], {}),
            ("gauge_pin", 128, 122, [("white", WHITE, part("Regua_T.scad", "gauge_pin", part="gauge_pin"))], {})]
    return plates, jobs


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=50)
    a = ap.parse_args()
    if "Nunito" not in subprocess.run(["fc-list"], capture_output=True, text=True).stdout:
        raise SystemExit("Install the Nunito Bold font first, or the numbers will use another font")
    STL.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    plates, jobs = plan(a.start, a.end)
    if not plates:
        raise SystemExit("no boards in that range")
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        list(ex.map(lambda j: scad(j[0], j[1], **j[2]), jobs))
    for name, items in plates.items():
        write_plate(name, items)
        print(name, [i[0] for i in items])
