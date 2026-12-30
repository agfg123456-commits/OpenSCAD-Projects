#!/usr/bin/env python3
"""Pack stl/ into pre-coloured, pre-arranged 3MF plates and write print profiles.

Run ./build.sh first. Each plate fits a 256 x 256 mm bed and leaves the front
strip free for the prime tower. Standard library only.
"""
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STL, OUT, PROFILES = HERE / "stl", HERE / "3mf", HERE / "profiles"

# Filament slots 1-4
COLOURS = [("white", "#FFFFFF"), ("green", "#8CD91F"), ("black", "#161616"), ("red", "#CC1A1A")]

# name -> [(part, x, y)]; x, y is where the part's own origin lands on the bed
PLATES = {
    "plate1_test_boards_0-20_frog": [
        ("board1_0-10", 35, 195), ("board2_11-20", 44, 135),
        ("token_frog", 60, 115), ("peg_print_5", 90, 115),
    ],
    "plate2_boards_21-50": [
        ("board3_21-30", 44, 199), ("board4_31-40", 44, 143), ("board5_41-50", 44, 87),
    ],
    "plate3_characters": [
        ("token_car", 90, 140), ("token_bunny", 120, 140),
        ("token_ladybug", 150, 140), ("token_apple", 180, 140),
        ("peg_print_5", 90, 115), ("peg_print_5", 120, 115),
        ("peg_print_5", 150, 115), ("peg_print_5", 180, 115),
    ],
}

PROFILE_BASES = {
    "A1": "0.20mm Standard @BBL A1",
    "P1S_X1": "0.20mm Standard @BBL X1C",
    "P2S": "0.20mm Standard @BBL P2S",
}
PROFILE = {
    "layer_height": "0.2",            # every colour change sits on a 0.2 mm step
    "initial_layer_print_height": "0.2",
    "wall_loops": "3",
    "wall_generator": "arachne",      # cleaner thin strokes on faces and digits
    "sparse_infill_density": "15%",
    "sparse_infill_pattern": "gyroid",
    "enable_support": "0",
    "enable_prime_tower": "1",
    "brim_type": "auto_brim",
}


def read_stl(path):
    """ASCII STL (as OpenSCAD writes it) -> vertices, triangles"""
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
    if not tris:
        raise SystemExit(f"{path}: no triangles (is it an ASCII STL?)")
    return verts, tris


def parts_of(name):
    """-> [(label, slot index, vertices, triangles)]"""
    if name.startswith("peg"):
        return [("white", 0, *read_stl(STL / f"{name}.stl"))]
    found = [(c, i, *read_stl(STL / f"{name}_{c}.stl"))
             for i, (c, _) in enumerate(COLOURS) if (STL / f"{name}_{c}.stl").exists()]
    if not found:
        raise SystemExit(f"no STLs for {name}; run ./build.sh first")
    return found


def write_plate(name, items):
    res, build, cfg, next_id = [], [], [], 2
    for part, x, y in items:
        comps, vols = [], []
        for colour, slot, verts, tris in parts_of(part):
            vs = "".join(f'<vertex x="{a}" y="{b}" z="{c}"/>' for a, b, c in verts)
            ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
            res.append(f'<object id="{next_id}" type="model" name="{part}_{colour}" pid="1" pindex="{slot}">'
                       f"<mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh></object>")
            comps.append(f'<component objectid="{next_id}"/>')
            vols.append(f'<part id="{next_id}" subtype="normal_part">'
                        f'<metadata key="name" value="{colour}"/>'
                        f'<metadata key="extruder" value="{slot + 1}"/></part>')
            next_id += 1
        res.append(f'<object id="{next_id}" type="model" name="{part}"><components>{"".join(comps)}</components></object>')
        build.append(f'<item objectid="{next_id}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>')
        brim = '<metadata key="brim_type" value="outer_only"/><metadata key="brim_width" value="5"/>' \
            if part.startswith("peg") else ""
        cfg.append(f'<object id="{next_id}"><metadata key="name" value="{part}"/>'
                   f'<metadata key="extruder" value="1"/>{brim}{"".join(vols)}</object>')
        next_id += 1

    colours = "".join(f'<m:color color="{c}FF"/>' for _, c in COLOURS)
    head = '<?xml version="1.0" encoding="UTF-8"?>\n'
    files = {
        "[Content_Types].xml": head +
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
            '<Default Extension="config" ContentType="text/xml"/></Types>',
        "_rels/.rels": head +
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        "3D/3dmodel.model": head +
            '<model unit="millimeter" xml:lang="en-US" '
            'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
            'xmlns:m="http://schemas.microsoft.com/3dmanufacturing/material/2015/02">'
            f'<resources><m:colorgroup id="1">{colours}</m:colorgroup>{"".join(res)}</resources>'
            f'<build>{"".join(build)}</build></model>',
        "Metadata/model_settings.config": head + f'<config>{"".join(cfg)}</config>',
    }
    with zipfile.ZipFile(OUT / f"{name}.3mf", "w", zipfile.ZIP_DEFLATED) as z:
        for path, text in files.items():
            z.writestr(path, text)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    PROFILES.mkdir(exist_ok=True)
    for plate, items in PLATES.items():
        write_plate(plate, items)
    for tag, base in PROFILE_BASES.items():
        name = f"Number line 0.20mm - {tag}"
        data = {"type": "process", "name": name, "from": "User", "version": "2.0.0.0",
                "inherits": base, "print_settings_id": name, **PROFILE}
        (PROFILES / f"number_line_{tag}.json").write_text(json.dumps(data, indent=4) + "\n")
